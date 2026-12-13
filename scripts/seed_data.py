"""Seed >= 10,000 items into DynamoDB EcommerceSingleTable using boto3 batch_writer."""

import argparse
import sys
import time
import boto3
from botocore.exceptions import ClientError

from generate_data import generate_ecommerce_items
from schema_config import DEFAULT_REGION, TABLE_NAME


def seed_dynamodb(
    table_name: str,
    region: str,
    num_customers: int,
    num_products: int,
    num_orders: int,
) -> None:
    """Generate items and load them in batches using DynamoDB table.batch_writer()."""
    items, counts = generate_ecommerce_items(num_customers, num_products, num_orders)
    if counts["Total"] < 10_000:
        raise ValueError(f"Expected >= 10,000 items, got {counts['Total']}.")

    print(f"Generated {counts['Total']} items: {counts}")
    print(f"Loading into DynamoDB table '{table_name}' ({region}) via batch_writer...")

    dynamodb = boto3.resource("dynamodb", region_name=region)
    table = dynamodb.Table(table_name)

    start_ts = time.perf_counter()
    written = 0
    with table.batch_writer(overwrite_by_pkeys=["PK", "SK"]) as batch:
        for item in items:
            batch.put_item(Item=item)
            written += 1
            if written % 2000 == 0 or written == len(items):
                elapsed = time.perf_counter() - start_ts
                print(f"  Progress: {written}/{len(items)} items ({elapsed:.1f}s)")

    total_time = time.perf_counter() - start_ts
    print(f"Completed seeding {written} items in {total_time:.2f}s.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Batch-write >= 10,000 items to DynamoDB.")
    parser.add_argument("--table-name", default=TABLE_NAME)
    parser.add_argument("--region", default=DEFAULT_REGION)
    parser.add_argument("--customers", type=int, default=500)
    parser.add_argument("--products", type=int, default=500)
    parser.add_argument("--orders", type=int, default=2500)
    args = parser.parse_args()

    try:
        seed_dynamodb(args.table_name, args.region, args.customers, args.products, args.orders)
    except ClientError as exc:
        print(f"AWS Error: {exc.response['Error']['Code']} - {exc.response['Error']['Message']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
