
import os
import sys
import uuid
import getpass
import requests

BASE_URL = os.getenv(
    "AETHER_API_URL",
    "http://127.0.0.1:8000/api/v1",
)

TIMEOUT = 20

session = requests.Session()
results = []


def print_header(title):
    print("\n" + "=" * 65)
    print(f" {title}")
    print("=" * 65)


def extract_value(data, key):
    """Find a key recursively inside the API response."""
    if isinstance(data, dict):
        if key in data:
            return data[key]

        for value in data.values():
            found = extract_value(value, key)
            if found is not None:
                return found

    elif isinstance(data, list):
        for item in data:
            found = extract_value(item, key)
            if found is not None:
                return found

    return None


def test_result(name, response, expected_status):
    passed = response.status_code == expected_status

    results.append({
        "name": name,
        "passed": passed,
        "actual": response.status_code,
        "expected": expected_status,
    })

    symbol = "PASS" if passed else "FAIL"

    print(
        f"[{symbol}] {name} "
        f"(Expected: {expected_status}, "
        f"Received: {response.status_code})"
    )

    if not passed:
        try:
            print("       Response:", response.json())
        except ValueError:
            print("       Response:", response.text[:500])

    return passed


def login(email, password, label):
    print(f"\nLogging in: {label} ({email})")

    try:
        response = session.post(
            f"{BASE_URL}/auth/login",
            json={
                "email": email,
                "password": password,
            },
            timeout=TIMEOUT,
        )

        if response.status_code != 200:
            test_result(f"{label} login", response, 200)
            return None

        body = response.json()
        token = extract_value(body, "access_token")

        if not token:
            print("[FAIL] Login succeeded but access_token was not found.")
            print(body)
            results.append({
                "name": f"{label} login token",
                "passed": False,
            })
            return None

        session.headers.update({
            "Authorization": f"Bearer {token}"
        })

        test_result(f"{label} login", response, 200)

        return token

    except requests.RequestException as exc:
        print(f"[ERROR] Login request failed: {exc}")
        return None


def api_request(method, path, token, json=None):
    headers = {
        "Authorization": f"Bearer {token}"
    }

    return session.request(
        method=method,
        url=f"{BASE_URL}{path}",
        headers=headers,
        json=json,
        timeout=TIMEOUT,
    )


def run_test(name, method, path, token, expected_status, json=None):
    try:
        response = api_request(
            method,
            path,
            token,
            json=json,
        )

        test_result(name, response, expected_status)
        return response

    except requests.RequestException as exc:
        print(f"[ERROR] {name}: {exc}")

        results.append({
            "name": name,
            "passed": False,
        })

        return None


def main():
    print_header("AETHER API WORKFLOW TEST RUNNER")

    print(f"API Base URL: {BASE_URL}")

    # --------------------------------------------------
    # Input
    # --------------------------------------------------

    print_header("TEST CONFIGURATION")

    admin_email = input(
        "Admin email [admin@aether.demo]: "
    ).strip() or "admin@aether.demo"

    admin_password = getpass.getpass(
        "Admin password: "
    )

    customer_email = input(
        "Customer email [customer01@aether.demo]: "
    ).strip() or "customer01@aether.demo"

    customer_password = getpass.getpass(
        "Customer password: "
    )

    own_order = input(
        "Enter this customer's order number: "
    ).strip()

    other_customer_email = input(
        "Enter another customer's email: "
    ).strip()

    other_order = input(
        "Enter another customer's order number: "
    ).strip()

    if not own_order or not other_customer_email or not other_order:
        print("Order numbers and other customer email are required.")
        sys.exit(1)

    create_return = input(
        "Create a real return request during this test? (y/N): "
    ).strip().lower() == "y"

    # --------------------------------------------------
    # Admin login
    # --------------------------------------------------

    print_header("1. ADMIN AUTHENTICATION")

    admin_token = login(
        admin_email,
        admin_password,
        "Admin",
    )

    if not admin_token:
        print("Admin login failed. Stopping admin/customer workflow.")
        sys.exit(1)

    # --------------------------------------------------
    # Admin API tests
    # --------------------------------------------------

    print_header("2. ADMIN API TESTS")

    run_test(
        "Admin RBAC test",
        "GET",
        "/auth/rbac-test",
        admin_token,
        200,
    )

    run_test(
        "Admin reads any order",
        "GET",
        f"/orders/{other_order}",
        admin_token,
        200,
    )

    run_test(
        "Admin reads customer profile",
        "GET",
        f"/customers/{other_customer_email}",
        admin_token,
        200,
    )

    run_test(
        "Admin reads customer tickets",
        "GET",
        f"/customers/{other_customer_email}/tickets",
        admin_token,
        200,
    )

    # --------------------------------------------------
    # Customer login
    # --------------------------------------------------

    print_header("3. CUSTOMER AUTHENTICATION")

    customer_token = login(
        customer_email,
        customer_password,
        "Customer",
    )

    if not customer_token:
        print("Customer login failed. Stopping customer tests.")
        sys.exit(1)

    # --------------------------------------------------
    # Customer API tests
    # --------------------------------------------------

    print_header("4. CUSTOMER API TESTS")

    run_test(
        "Customer RBAC test denied",
        "GET",
        "/auth/rbac-test",
        customer_token,
        403,
    )

    run_test(
        "Customer reads own order",
        "GET",
        f"/orders/{own_order}",
        customer_token,
        200,
    )

    run_test(
        "Customer reads another customer's order denied",
        "GET",
        f"/orders/{other_order}",
        customer_token,
        403,
    )

    run_test(
        "Customer reads own profile",
        "GET",
        f"/customers/{customer_email}",
        customer_token,
        200,
    )

    run_test(
        "Customer reads another profile denied",
        "GET",
        f"/customers/{other_customer_email}",
        customer_token,
        403,
    )

    run_test(
        "Customer reads own tickets",
        "GET",
        f"/customers/{customer_email}/tickets",
        customer_token,
        200,
    )

    # --------------------------------------------------
    # Return tests
    # --------------------------------------------------

    print_header("5. RETURN WORKFLOW TESTS")

    eligibility_response = run_test(
        "Customer checks own order return eligibility",
        "GET",
        f"/returns/eligibility/{own_order}",
        customer_token,
        200,
    )

    if create_return and eligibility_response:
        if eligibility_response.status_code == 200:
            run_test(
                "Customer submits return request",
                "POST",
                f"/returns/{own_order}",
                customer_token,
                200,
                json={
                    "reason": "API workflow test - return request"
                },
            )
        else:
            print(
                "[SKIP] Return creation skipped because "
                "eligibility check failed."
            )
    else:
        print("[SKIP] Return creation not requested.")

    # --------------------------------------------------
    # Approval authorization tests
    # --------------------------------------------------

    print_header("6. APPROVAL AUTHORIZATION TESTS")

    fake_approval_id = str(uuid.uuid4())

    run_test(
        "Customer cannot decide an approval",
        "POST",
        f"/approvals/{fake_approval_id}/decision",
        customer_token,
        403,
        json={
            "decision": "approve",
            "decision_reason": "Authorization test",
        },
    )

    # Admin has permission. A fake ID should reach the service
    # and return APPROVAL_NOT_FOUND (404).
    run_test(
        "Admin approval permission check",
        "POST",
        f"/approvals/{fake_approval_id}/decision",
        admin_token,
        404,
        json={
            "decision": "approve",
            "decision_reason": "Authorization test",
        },
    )

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------

    print_header("FINAL TEST SUMMARY")

    passed = sum(1 for item in results if item["passed"])
    failed = len(results) - passed

    print(f"Total tests : {len(results)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    print("\nIndividual results:")

    for item in results:
        symbol = "PASS" if item["passed"] else "FAIL"
        print(f"[{symbol}] {item['name']}")

    print("\n" + "=" * 65)

    if failed == 0:
        print("ALL TESTS PASSED")
    else:
        print("SOME TESTS FAILED - REVIEW THE OUTPUT")

    print("=" * 65)


if __name__ == "__main__":
    main()
