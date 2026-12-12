"""
AETHER admin-side end-to-end order/refund journey test.

Inputs required: admin email + password only.
Reads approval_id/refund_id created by test_customer_order_journey.py.

The admin decision and refund execution change database state. The script asks
for confirmation before approving and executing. Refund execution uses the
project's configured mock gateway as implemented in the backend.
"""

import getpass
import json
import os
from pathlib import Path

import requests

BASE_URL = os.getenv("AETHER_API_URL", "http://127.0.0.1:8000/api/v1")
TIMEOUT = 20
STATE_FILE = Path(__file__).resolve().parent / ".aether_journey_state.json"
session = requests.Session()
results = []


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


def login(email, password):
    try:
        response = session.post(
            f"{BASE_URL}/auth/login",
            json={"email": email, "password": password},
            timeout=TIMEOUT,
        )
        if response.status_code != 200:
            record("Admin login", False, f"HTTP {response.status_code}: {response.text[:300]}")
            return None
        token = extract(response.json(), "access_token")
        record("Admin login and access token", bool(token))
        return token
    except requests.RequestException as exc:
        record("Admin login", False, str(exc))
        return None


def api(token, method, path, expected, name, body=None):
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


def main():
    header("AETHER — ADMIN ORDER/REFUND JOURNEY")
    print(f"API: {BASE_URL}")

    if not STATE_FILE.exists():
        print(f"[STOP] Workflow state file not found: {STATE_FILE}")
        print("Run test_customer_order_journey.py first and complete refund preparation.")
        return

    state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    if state.get("base_url") != BASE_URL:
        print("[STOP] Saved workflow was created against a different API base URL.")
        return

    approval_id = state.get("approval_id")
    refund_id = state.get("refund_id")
    order_number = state.get("order_number")
    customer_email = state.get("customer_email")

    if not approval_id or not refund_id:
        print("[STOP] Saved workflow does not contain approval_id and refund_id.")
        print(json.dumps(state, indent=2))
        return

    email = input("Admin email: ").strip()
    password = getpass.getpass("Admin password: ")
    if not email or not password:
        print("Admin email and password are required.")
        return

    token = login(email, password)
    if not token:
        return

    header("1. ADMIN CROSS-CUSTOMER ACCESS")
    if customer_email:
        api(token, "GET", f"/customers/{customer_email}", 200, "Admin reads customer profile")
        api(token, "GET", f"/customers/{customer_email}/tickets", 200, "Admin reads customer tickets")
    if order_number:
        api(token, "GET", f"/orders/{order_number}", 200, "Admin reads customer's order")

    header("2. APPROVAL WORKFLOW")
    print(f"Approval ID: {approval_id}")
    print(f"Refund ID:   {refund_id}")
    decision = input("Decision [approve/reject] (default approve): ").strip().lower() or "approve"
    if decision not in {"approve", "reject"}:
        print("[STOP] Decision must be approve or reject.")
        return

    if input(f"Submit admin decision '{decision}'? (y/N): ").strip().lower() != "y":
        print("[SKIP] Approval decision cancelled.")
        return

    approval = api(
        token,
        "POST",
        f"/approvals/{approval_id}/decision",
        200,
        f"Admin submits {decision} decision",
        {
            "decision": decision,
            "decision_reason": "AETHER automated admin journey test",
        },
    )
    if not approval or approval.status_code != 200:
        print("[STOP] Approval decision failed. Refund execution skipped.")
        return

    if decision == "reject":
        print("[INFO] Refund was rejected. Execution is correctly skipped.")
        header("ADMIN JOURNEY SUMMARY")
        passed = sum(1 for _, ok in results if ok)
        print(f"Total: {len(results)} | Passed: {passed} | Failed: {len(results) - passed}")
        return

    header("3. REFUND EXECUTION")
    if input("Execute the approved refund using the configured gateway? (y/N): ").strip().lower() != "y":
        print("[SKIP] Refund execution cancelled; refund remains approved.")
    else:
        execution = api(
            token,
            "POST",
            f"/refunds/{refund_id}/execute",
            200,
            "Admin executes approved refund",
        )
        if execution and execution.status_code == 200:
            status = extract(execution.json(), "status")
            record(
                "Refund execution reports succeeded",
                status == "succeeded",
                f"reported status: {status}",
            )
        else:
            print("[INFO] Execution did not return HTTP 200. If the service reports an uncertain/processing state, reconciliation may be needed.")

    header("4. RECONCILIATION")
    print(
        "Reconciliation is only valid when the refund remains in 'processing'. "
        "A successfully executed refund must not be reconciled again."
    )
    reconcile = input("Attempt reconciliation for this refund? (y/N): ").strip().lower() == "y"
    if reconcile:
        outcome = input("Verified gateway outcome [succeeded/failed]: ").strip().lower()
        if outcome not in {"succeeded", "failed"}:
            print("[SKIP] Invalid outcome; reconciliation not submitted.")
        else:
            body = {
                "outcome": outcome,
                "reason": "AETHER automated reconciliation test after gateway verification",
            }
            if outcome == "succeeded":
                body["transaction_id"] = input("Verified gateway transaction ID: ").strip()
                if not body["transaction_id"]:
                    print("[SKIP] Transaction ID is required for succeeded outcome.")
                    body = None
            if body:
                api(
                    token,
                    "POST",
                    f"/refunds/{refund_id}/reconcile",
                    200,
                    f"Admin reconciles refund as {outcome}",
                    body,
                )
    else:
        print("[SKIP] Reconciliation not requested.")

    header("ADMIN JOURNEY SUMMARY")
    passed = sum(1 for _, ok in results if ok)
    failed = len(results) - passed
    print(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
    for name, ok in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    print("\nNote: This script does not query an approvals-list endpoint; it uses the IDs saved by the customer journey.")


if __name__ == "__main__":
    main()
