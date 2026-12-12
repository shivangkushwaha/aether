"""
AETHER customer-side end-to-end order/refund journey.

Inputs: customer email + password only.
Creates five isolated demo orders for the authenticated customer, one for each
supported order status, then exercises customer ownership, return eligibility,
return creation, and refund preparation.

The five fixture orders are:
pending, processing, shipped, delivered, cancelled.

The delivered fixture is created recently with a successful payment, making it
eligible for a return (unless the business rules change). Existing business
orders are never modified or deleted.
"""

import asyncio
import getpass
import json
import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import requests
from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import Customer, Product, Order, OrderItem, Payment, Shipment

BASE_URL = os.getenv("AETHER_API_URL", "http://127.0.0.1:8000/api/v1")
TIMEOUT = 20
STATE_FILE = Path(__file__).resolve().parent / ".aether_journey_state.json"
session = requests.Session()
results = []

ORDER_STATUSES = {
    "pending": ("pending", "processing"),
    "processing": ("successful", "processing"),
    "shipped": ("successful", "in_transit"),
    "delivered": ("successful", "delivered"),
    "cancelled": ("failed", "processing"),
}


def header(title):
    print("\n" + "=" * 72)
    print(f" {title}")
    print("=" * 72)


def record(name, passed, detail=""):
    results.append((name, bool(passed)))
    print(f"[{'PASS' if passed else 'FAIL'}] {name}")
    if detail:
        print(f"       {detail}")


def extract(data, key):
    if isinstance(data, dict):
        if key in data:
            return data[key]
        for value in data.values():
            found = extract(value, key)
            if found is not None:
                return found
    elif isinstance(data, list):
        for item in data:
            found = extract(item, key)
            if found is not None:
                return found
    return None


def find_eligibility_flag(data):
    keys = {"eligible", "is_eligible", "can_return", "return_eligible"}
    if isinstance(data, dict):
        for key, value in data.items():
            if key.lower() in keys and isinstance(value, bool):
                return value
        for value in data.values():
            found = find_eligibility_flag(value)
            if found is not None:
                return found
    elif isinstance(data, list):
        for item in data:
            found = find_eligibility_flag(item)
            if found is not None:
                return found
    return None


def request(method, path, token, expected, name, body=None):
    try:
        response = session.request(
            method,
            f"{BASE_URL}{path}",
            headers={"Authorization": f"Bearer {token}"},
            json=body,
            timeout=TIMEOUT,
        )
        ok = response.status_code == expected
        detail = f"expected HTTP {expected}, received {response.status_code}"
        if not ok:
            try:
                detail += f" | {response.json()}"
            except ValueError:
                detail += f" | {response.text[:300]}"
        record(name, ok, detail)
        return response
    except requests.RequestException as exc:
        record(name, False, str(exc))
        return None


def login(email, password):
    try:
        response = session.post(
            f"{BASE_URL}/auth/login",
            json={"email": email, "password": password},
            timeout=TIMEOUT,
        )
        if response.status_code != 200:
            record("Customer login", False, f"HTTP {response.status_code}: {response.text[:300]}")
            return None
        token = extract(response.json(), "access_token")
        record("Customer login and access token", bool(token))
        return token
    except requests.RequestException as exc:
        record("Customer login", False, str(exc))
        return None


async def ensure_customer_test_orders(customer_email):
    """
    Create a fresh, isolated set of five test orders for this customer.
    This is test-fixture setup, not a public customer API operation.
    """
    async with AsyncSessionLocal() as db:
        customer = await db.scalar(
            select(Customer).where(Customer.email == customer_email)
        )
        if customer is None:
            raise RuntimeError(
                f"No Customer row found for authenticated email {customer_email!r}"
            )

        product = await db.scalar(
            select(Product)
            .where(Product.is_active.is_(True))
            .order_by(Product.sku)
            .limit(1)
        )
        if product is None:
            raise RuntimeError("No active product found; seed products before running this test.")

        run_tag = uuid.uuid4().hex[:8].upper()
        now = datetime.now(timezone.utc)
        test_orders = {}

        for status, (payment_status, shipment_status) in ORDER_STATUSES.items():
            order_id = uuid.uuid4()
            order_number = f"AETH-TST-{customer.id.hex[:6].upper()}-{run_tag}-{status.upper()}"
            amount = Decimal(product.price).quantize(Decimal("0.01"))

            order = Order(
                id=order_id,
                order_number=order_number,
                customer_id=customer.id,
                status=status,
                total_amount=amount,
                created_at=now,
            )
            item = OrderItem(
                id=uuid.uuid4(),
                order_id=order_id,
                product_id=product.id,
                quantity=1,
                unit_price=amount,
            )
            payment = Payment(
                id=uuid.uuid4(),
                order_id=order_id,
                amount=amount,
                currency="INR",
                payment_method="UPI",
                status=payment_status,
                provider_reference=f"PAY-TST-{uuid.uuid4().hex[:18].upper()}",
            )
            shipment = Shipment(
                id=uuid.uuid4(),
                order_id=order_id,
                carrier="AETHER Test Logistics",
                tracking_number=f"TRK-TST-{uuid.uuid4().hex[:16].upper()}",
                status=shipment_status,
                estimated_delivery=now,
                delivered_at=now if status == "delivered" else None,
            )

            db.add_all([order, item, payment, shipment])
            test_orders[status] = order_number

        await db.commit()
        return test_orders


def verify_test_orders(token, test_orders):
    header("2. VERIFY ALL FIVE ORDER STATUSES")
    for expected_status, order_number in test_orders.items():
        response = request(
            "GET",
            f"/orders/{order_number}",
            token,
            200,
            f"Customer can read {expected_status} test order",
        )
        if response is None or response.status_code != 200:
            continue

        actual_status = extract(response.json(), "status")
        record(
            f"Order status is {expected_status}",
            isinstance(actual_status, str) and actual_status.lower() == expected_status,
            f"{order_number}: API status={actual_status!r}",
        )


def main():
    header("AETHER — CUSTOMER ORDER JOURNEY")
    print(f"API: {BASE_URL}")
    email = input("Customer email: ").strip()
    password = getpass.getpass("Customer password: ")
    if not email or not password:
        print("Customer email and password are required.")
        return

    token = login(email, password)
    if not token:
        return

    header("1. CUSTOMER PROFILE AND TICKETS")
    request("GET", f"/customers/{email}", token, 200, "Customer reads own profile")
    request("GET", f"/customers/{email}/tickets", token, 200, "Customer reads own tickets")

    try:
        test_orders = asyncio.run(ensure_customer_test_orders(email))
        record(
            "Create five isolated customer test orders",
            len(test_orders) == 5,
            ", ".join(f"{status}={number}" for status, number in test_orders.items()),
        )
    except Exception as exc:
        record("Create five isolated customer test orders", False, str(exc))
        print("[STOP] Could not prepare test fixtures; no API journey was attempted.")
        return

    verify_test_orders(token, test_orders)

    header("3. CUSTOMER OWNERSHIP RESTRICTIONS")
    delivered_order = test_orders["delivered"]
    cross_customer_checked = False
    for number in range(1, 101):
        candidate = f"AETH-2026-{number:04d}"
        try:
            response = session.get(
                f"{BASE_URL}/orders/{candidate}",
                headers={"Authorization": f"Bearer {token}"},
                timeout=TIMEOUT,
            )
        except requests.RequestException as exc:
            print(f"[ERROR] Cross-customer check stopped: {exc}")
            break
        if response.status_code == 403:
            record("Customer is denied another customer's order", True, candidate)
            cross_customer_checked = True
            break
    if not cross_customer_checked:
        print("[SKIP] No seeded order belonging to another customer was found for this check.")

    header("4. RETURN ELIGIBILITY — DELIVERED TEST ORDER")
    eligibility = request(
        "GET",
        f"/returns/eligibility/{delivered_order}",
        token,
        200,
        "Customer checks delivered order return eligibility",
    )
    if not eligibility or eligibility.status_code != 200:
        print("[STOP] Eligibility check failed; return/refund preparation skipped.")
        return

    eligible = find_eligibility_flag(eligibility.json())
    record(
        "Fresh delivered test order is return-eligible",
        eligible is True,
        f"{delivered_order}: eligible={eligible}",
    )
    if eligible is not True:
        print("[STOP] API rules report this order as ineligible; inspect reasons before proceeding.")
        print(json.dumps(eligibility.json(), indent=2))
        return

    header("5. RETURN REQUEST — STATE-CHANGING")
    print("This creates a return request for the newly created delivered test order.")
    if input("Continue and create return request? (y/N): ").strip().lower() != "y":
        print("[SKIP] Return creation cancelled.")
        return

    return_response = request(
        "POST",
        f"/returns/{delivered_order}",
        token,
        200,
        "Customer submits return request",
        {"reason": "AETHER automated customer journey test"},
    )
    if not return_response or return_response.status_code != 200:
        print("[STOP] Return request was not created; refund preparation skipped.")
        return

    header("6. REFUND PREPARATION — STATE-CHANGING")
    print("Refund preparation creates a pending human approval; it does not execute payment.")
    if input("Continue and prepare refund? (y/N): ").strip().lower() != "y":
        print("[SKIP] Refund preparation cancelled.")
        return

    refund_response = request(
        "POST",
        f"/refunds/prepare/{delivered_order}",
        token,
        200,
        "Customer prepares refund for own order",
    )
    if not refund_response or refund_response.status_code != 200:
        print("[STOP] Refund preparation failed. Review the API response.")
        return

    payload = refund_response.json()
    state = {
        "base_url": BASE_URL,
        "customer_email": email,
        "order_number": delivered_order,
        "test_orders": test_orders,
        "return_id": extract(return_response.json(), "id"),
        "refund_id": extract(payload, "refund_id"),
        "approval_id": extract(payload, "approval_id"),
        "agent_run_id": extract(payload, "agent_run_id"),
    }
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(f"\n[INFO] Workflow IDs saved to: {STATE_FILE}")
    print(json.dumps(state, indent=2))

    header("7. CUSTOMER PRIVILEGE RESTRICTIONS")
    fake_uuid = "00000000-0000-4000-8000-000000000001"
    request(
        "POST",
        f"/approvals/{fake_uuid}/decision",
        token,
        403,
        "Customer cannot approve/reject refunds",
        {"decision": "approve", "decision_reason": "Customer authorization test"},
    )
    if state["refund_id"]:
        request(
            "POST",
            f"/refunds/{state['refund_id']}/execute",
            token,
            403,
            "Customer cannot execute refunds",
        )
        request(
            "POST",
            f"/refunds/{state['refund_id']}/reconcile",
            token,
            403,
            "Customer cannot reconcile refunds",
            {"outcome": "failed", "reason": "Customer authorization test"},
        )

    header("CUSTOMER JOURNEY SUMMARY")
    passed = sum(1 for _, ok in results if ok)
    failed = len(results) - passed
    print(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
    for name, ok in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    print("\nRun test_admin_order_journey.py next to continue the approval/execution workflow.")


if __name__ == "__main__":
    main()
