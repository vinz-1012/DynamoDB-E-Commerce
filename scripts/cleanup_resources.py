"""Safely clean up E-Commerce AWS resources after Demo Video and final screenshots."""

import argparse
import sys
import boto3
from botocore.exceptions import ClientError

from schema_config import DEFAULT_REGION, TABLE_NAME

LAMBDA_FUNCTIONS = ("ecommerce-customer-api", "ecommerce-product-api", "ecommerce-order-api")
ALARM_NAMES = (
    "ecommerce-customer-api-errors",
    "ecommerce-customer-api-high-duration",
    "ecommerce-product-api-errors",
    "ecommerce-product-api-high-duration",
    "ecommerce-order-api-errors",
    "ecommerce-order-api-high-duration",
)
DASHBOARD_NAME = "Ecommerce-Serverless-Monitor"
API_NAME = "ecommerce-api"


def cleanup_resources(region: str, table_name: str, s3_bucket: str | None, dry_run: bool) -> None:
    """List or delete DynamoDB table, Lambdas, HTTP API, CloudWatch resources, and optional S3 bucket."""
    mode = "DRY-RUN" if dry_run else "DELETE"
    print(f"=== Resource Cleanup ({mode}) in {region} ===")

    # 1. API Gateway HTTP API
    apigw = boto3.client("apigatewayv2", region_name=region)
    apis = apigw.get_apis().get("Items", [])
    for api in apis:
        if api.get("Name") == API_NAME:
            print(f"[{mode}] API Gateway HTTP API: {api['ApiId']} ({API_NAME})")
            if not dry_run:
                apigw.delete_api(ApiId=api["ApiId"])

    # 2. Lambda Functions
    lam = boto3.client("lambda", region_name=region)
    for fn in LAMBDA_FUNCTIONS:
        try:
            lam.get_function(FunctionName=fn)
            print(f"[{mode}] Lambda Function: {fn}")
            if not dry_run:
                lam.delete_function(FunctionName=fn)
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "ResourceNotFoundException":
                raise

    # 3. DynamoDB Table
    ddb = boto3.client("dynamodb", region_name=region)
    try:
        ddb.describe_table(TableName=table_name)
        print(f"[{mode}] DynamoDB Table: {table_name}")
        if not dry_run:
            ddb.delete_table(TableName=table_name)
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ResourceNotFoundException":
            raise

    # 4. CloudWatch Alarms, Dashboard, and Log Groups
    cw = boto3.client("cloudwatch", region_name=region)
    print(f"[{mode}] CloudWatch Alarms: {', '.join(ALARM_NAMES)}")
    print(f"[{mode}] CloudWatch Dashboard: {DASHBOARD_NAME}")
    if not dry_run:
        cw.delete_alarms(AlarmNames=list(ALARM_NAMES))
        try:
            cw.delete_dashboards(DashboardNames=[DASHBOARD_NAME])
        except ClientError:
            pass

    logs = boto3.client("logs", region_name=region)
    for fn in LAMBDA_FUNCTIONS:
        lg = f"/aws/lambda/{fn}"
        try:
            logs.delete_log_group(logGroupName=lg) if not dry_run else None
            print(f"[{mode}] CloudWatch Log Group: {lg}")
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "ResourceNotFoundException":
                raise

    # 5. Optional S3 Bucket
    if s3_bucket:
        s3 = boto3.resource("s3", region_name=region)
        bucket = s3.Bucket(s3_bucket)
        print(f"[{mode}] S3 Bucket (empty + delete): {s3_bucket}")
        if not dry_run:
            bucket.objects.all().delete()
            bucket.delete()

    if dry_run:
        print("\nDry-run complete. Pass --confirm ONLY AFTER recording your Demo Video.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean up AWS resources for E-Commerce project.")
    parser.add_argument("--region", default=DEFAULT_REGION)
    parser.add_argument("--table-name", default=TABLE_NAME)
    parser.add_argument("--s3-bucket", default=None, help="Optional S3 bucket name to empty and delete.")
    parser.add_argument("--confirm", action="store_true", help="Actually delete resources (default is dry-run).")
    args = parser.parse_args()

    try:
        cleanup_resources(args.region, args.table_name, args.s3_bucket, dry_run=not args.confirm)
    except ClientError as exc:
        print(f"AWS Error: {exc.response['Error']['Code']} - {exc.response['Error']['Message']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
