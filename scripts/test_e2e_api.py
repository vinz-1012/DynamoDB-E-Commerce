"""End-to-End Integration Test against the live API Gateway HTTP API."""

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from typing import Any

DEFAULT_API_URL = "https://qny9v9r1vj.execute-api.us-east-1.amazonaws.com"


def _request(url: str, method: str = "GET", payload: dict[str, Any] | None = None) -> tuple[int, dict[str, Any], float]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return resp.status, body, (time.perf_counter() - start) * 1000
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8")
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            body = {"raw": raw}
        return err.code, body, (time.perf_counter() - start) * 1000


def run_e2e(base_url: str) -> bool:
    """Verify all 10 Access Patterns and validation error cases via HTTP API."""
    base = base_url.rstrip("/")
    cases: list[tuple[str, str, str, dict[str, Any] | None, int]] = [
        ("AP-01 Get Customer C0001", "GET", "/customers/C0001", None, 200),
        ("AP-02 Get Customer C0001 Orders", "GET", "/customers/C0001/orders?limit=5", None, 200),
        ("AP-03+04 Get Order O00001 + Items", "GET", "/orders/O00001", None, 200),
        ("AP-04 Get Order O00001 Items only", "GET", "/orders/O00001/items", None, 200),
        ("AP-05 Get Product P0001", "GET", "/products/P0001", None, 200),
        ("AP-06 Get Products by CAT01", "GET", "/products?category_id=CAT01&limit=5", None, 200),
        ("AP-07 Get PENDING Orders", "GET", "/orders?status=PENDING&limit=5", None, 200),
        ("AP-08 Find Customer by Email", "GET", "/customers?email=customer0001@example.com", None, 200),
        ("AP-09 Get Latest Products", "GET", "/products?limit=5", None, 200),
        (
            "AP-10 Get COMPLETED Orders Oct 2026",
            "GET",
            "/orders?status=COMPLETED&start_date=2026-10-01T00:00:00Z&end_date=2026-10-31T23:59:59Z&limit=5",
            None,
            200,
        ),
        ("ERR-404 Missing Customer", "GET", "/customers/C999999", None, 404),
        (
            "ERR-400 Invalid Order Quantity",
            "POST",
            "/orders",
            {"customer_id": "C0001", "shipping_address": "HCM", "items": [{"product_id": "P0001", "quantity": -1}]},
            400,
        ),
    ]

    passed = 0
    for name, method, path, payload, expected in cases:
        status, _, ms = _request(f"{base}{path}", method=method, payload=payload)
        ok = status == expected
        if ok:
            passed += 1
        tag = "PASS" if ok else "FAIL"
        print(f"[{tag}] {name}: HTTP {status} (expected {expected}) [{ms:.1f} ms]")

    print(f"E2E Summary: {passed}/{len(cases)} checks passed.")
    return passed == len(cases)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run E2E tests against HTTP API Gateway.")
    parser.add_argument("--api-url", default=DEFAULT_API_URL)
    args = parser.parse_args()
    return 0 if run_e2e(args.api_url) else 1


if __name__ == "__main__":
    sys.exit(main())
