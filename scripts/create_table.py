"""Create the EcommerceSingleTable DynamoDB table with GSI1 and GSI2 on AWS."""

import argparse
import sys
import boto3
from botocore.exceptions import ClientError

from schema_config import (
    DEFAULT_OWNER,
    DEFAULT_REGION,
    GSI1_NAME,
    GSI2_NAME,
    PROJECT_TAG,
    TABLE_NAME,
)


def create_single_table(table_name: str, region: str, owner: str) -> None:
    """Create the DynamoDB Single-Table with GSI1/GSI2 and required tags."""
    client = boto3.client("dynamodb", region_name=region)

    try:
        existing = client.describe_table(TableName=table_name)
        status = existing["Table"]["TableStatus"]
        print(f"Table '{table_name}' already exists in {region} (status: {status}).")
        return
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ResourceNotFoundException":
            raise

    print(f"Creating table '{table_name}' in region '{region}'...")
    response = client.create_table(
        TableName=table_name,
        BillingMode="PAY_PER_REQUEST",
        AttributeDefinitions=[
            {"AttributeName": "PK", "AttributeType": "S"},
            {"AttributeName": "SK", "AttributeType": "S"},
            {"AttributeName": "GSI1PK", "AttributeType": "S"},
            {"AttributeName": "GSI1SK", "AttributeType": "S"},
            {"AttributeName": "GSI2PK", "AttributeType": "S"},
            {"AttributeName": "GSI2SK", "AttributeType": "S"},
        ],
        KeySchema=[
            {"AttributeName": "PK", "KeyType": "HASH"},
            {"AttributeName": "SK", "KeyType": "RANGE"},
        ],
        GlobalSecondaryIndexes=[
            {
                "IndexName": GSI1_NAME,
                "KeySchema": [
                    {"AttributeName": "GSI1PK", "KeyType": "HASH"},
                    {"AttributeName": "GSI1SK", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": GSI2_NAME,
                "KeySchema": [
                    {"AttributeName": "GSI2PK", "KeyType": "HASH"},
                    {"AttributeName": "GSI2SK", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        Tags=[
            {"Key": "Project", "Value": PROJECT_TAG},
            {"Key": "Owner", "Value": owner},
            {"Key": "Environment", "Value": "Dev"},
        ],
    )

    waiter = client.get_waiter("table_exists")
    print("Waiting for table to become ACTIVE...")
    waiter.wait(TableName=table_name)
    arn = response["TableDescription"]["TableArn"]
    print(f"Table '{table_name}' is ACTIVE. ARN: {arn}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create EcommerceSingleTable in DynamoDB.")
    parser.add_argument("--table-name", default=TABLE_NAME, help="DynamoDB table name.")
    parser.add_argument("--region", default=DEFAULT_REGION, help="AWS region (us-east-1 or us-west-2).")
    parser.add_argument("--owner", default=DEFAULT_OWNER, help="Owner tag value (e.g. MSSV).")
    args = parser.parse_args()

    try:
        create_single_table(args.table_name, args.region, args.owner)
    except ClientError as exc:
        print(f"AWS Error: {exc.response['Error']['Code']} - {exc.response['Error']['Message']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
