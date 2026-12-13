"""Verify all 10 E-Commerce Access Patterns (AP-01..AP-10) using GetItem and Query only."""

import argparse
import sys
import time
from typing import Any, Callable
import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from schema_config import DEFAULT_REGION, GSI1_NAME, GSI2_NAME, TABLE_NAME


def _run_check(ap_id: str, description: str, fn: Callable[[], list[dict[str, Any]]]) -> bool:
    """Execute one access pattern check, measure latency, and verify non-empty output."""
    start = time.perf_counter()
    items = fn()
    elapsed_ms = (time.perf_counter() - start) * 1000
    passed = len(items) > 0
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {ap_id} - {description}: {len(items)} item(s) ({elapsed_ms:.1f} ms)")
    return passed


def verify_all_patterns(table_name: str, region: str) -> bool:
    """Run AP-01 through AP-10 against seeded EcommerceSingleTable data."""
    dynamodb = boto3.resource("dynamodb", region_name=region)
    table = dynamodb.Table(table_name)

    def get_one(pk: str, sk: str) -> list[dict[str, Any]]:
        resp = table.get_item(Key={"PK": pk, "SK": sk})
        item = resp.get("Item")
        return [item] if item else []

    checks: list[tuple[str, str, Callable[[], list[dict[str, Any]]]]] = [
        (
            "AP-01",
            "Get Customer by CustomerID (C0001)",
            lambda: get_one("CUST#C0001", "PROFILE"),
        ),
        (
            "AP-02",
            "Get Orders of Customer (C0001) via GSI1",
            lambda: table.query(
                IndexName=GSI1_NAME,
                KeyConditionExpression=Key("GSI1PK").eq("CUST#C0001") & Key("GSI1SK").begins_with("ORD#"),
            ).get("Items", []),
        ),
        (
            "AP-03",
            "Get Order detail by OrderID (O00001)",
            lambda: get_one("ORD#O00001", "METADATA"),
        ),
        (
            "AP-04",
            "Get OrderItems of Order (O00001)",
            lambda: table.query(
                KeyConditionExpression=Key("PK").eq("ORD#O00001") & Key("SK").begins_with("ITEM#"),
            ).get("Items", []),
        ),
        (
            "AP-05",
            "Get Product by ProductID (P0001)",
            lambda: get_one("PROD#P0001", "METADATA"),
        ),
        (
            "AP-06",
            "Get Products by Category (CAT01) via GSI1",
            lambda: table.query(
                IndexName=GSI1_NAME,
                KeyConditionExpression=Key("GSI1PK").eq("CAT#CAT01") & Key("GSI1SK").begins_with("PROD#"),
                Limit=20,
            ).get("Items", []),
        ),
        (
            "AP-07",
            "Get Orders by Status (PENDING) via GSI2",
            lambda: table.query(
                IndexName=GSI2_NAME,
                KeyConditionExpression=Key("GSI2PK").eq("STATUS#PENDING") & Key("GSI2SK").begins_with("ORD#"),
                Limit=20,
            ).get("Items", []),
        ),
        (
            "AP-08",
            "Find Customer by Email (customer0001@example.com) via GSI1",
            lambda: table.query(
                IndexName=GSI1_NAME,
                KeyConditionExpression=Key("GSI1PK").eq("EMAIL#customer0001@example.com") & Key("GSI1SK").begins_with("CUST#"),
            ).get("Items", []),
        ),
        (
            "AP-09",
            "Get Latest 20 Products via GSI2 (ScanIndexForward=False)",
            lambda: table.query(
                IndexName=GSI2_NAME,
                KeyConditionExpression=Key("GSI2PK").eq("ENTITY#PRODUCT"),
                ScanIndexForward=False,
                Limit=20,
            ).get("Items", []),
        ),
        (
            "AP-10",
            "Get COMPLETED Orders in Oct 2026 via GSI2 (BETWEEN)",
            lambda: table.query(
                IndexName=GSI2_NAME,
                KeyConditionExpression=(
                    Key("GSI2PK").eq("STATUS#COMPLETED")
                    & Key("GSI2SK").between("ORD#2026-10-01T00:00:00Z", "ORD#2026-10-31T23:59:59Z~")
                ),
                Limit=20,
            ).get("Items", []),
        ),
    ]

    print(f"Running 10 Access Pattern checks on '{table_name}' ({region})...")
    results = [_run_check(ap_id, desc, fn) for ap_id, desc, fn in checks]
    passed_count = sum(results)
    print(f"Summary: {passed_count}/{len(results)} patterns passed.")
    return all(results)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify AP-01..AP-10 on DynamoDB.")
    parser.add_argument("--table-name", default=TABLE_NAME)
    parser.add_argument("--region", default=DEFAULT_REGION)
    args = parser.parse_args()

    try:
        ok = verify_all_patterns(args.table_name, args.region)
    except ClientError as exc:
        print(f"AWS Error: {exc.response['Error']['Code']} - {exc.response['Error']['Message']}")
        return 1
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
