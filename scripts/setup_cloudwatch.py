"""Configure CloudWatch Log Retention, Dashboard, and Alarms for the 3 Lambda functions."""

import argparse
import json
import sys
import boto3
from botocore.exceptions import ClientError

from schema_config import DEFAULT_REGION, TABLE_NAME

LAMBDA_FUNCTIONS: tuple[str, ...] = (
    "ecommerce-customer-api",
    "ecommerce-product-api",
    "ecommerce-order-api",
)


def configure_log_retention(logs_client: boto3.client, retention_days: int) -> None:
    """Ensure Log Groups exist and set retention policy to control storage cost."""
    for fn_name in LAMBDA_FUNCTIONS:
        log_group = f"/aws/lambda/{fn_name}"
        try:
            logs_client.create_log_group(logGroupName=log_group)
            print(f"Created log group: {log_group}")
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "ResourceAlreadyExistsException":
                raise
        logs_client.put_retention_policy(logGroupName=log_group, retentionInDays=retention_days)
        print(f"Set retention={retention_days} days on {log_group}")


def create_alarms(cw_client: boto3.client) -> None:
    """Create Errors (>= 1) and Duration (> 3000ms) alarms for all 3 Lambda functions."""
    for fn_name in LAMBDA_FUNCTIONS:
        cw_client.put_metric_alarm(
            AlarmName=f"{fn_name}-errors",
            AlarmDescription=f"Trigger when {fn_name} records >= 1 error in 5 minutes",
            Namespace="AWS/Lambda",
            MetricName="Errors",
            Dimensions=[{"Name": "FunctionName", "Value": fn_name}],
            Statistic="Sum",
            Period=300,
            EvaluationPeriods=1,
            Threshold=1.0,
            ComparisonOperator="GreaterThanOrEqualToThreshold",
            TreatMissingData="notBreaching",
        )
        cw_client.put_metric_alarm(
            AlarmName=f"{fn_name}-high-duration",
            AlarmDescription=f"Trigger when {fn_name} average duration exceeds 3000ms",
            Namespace="AWS/Lambda",
            MetricName="Duration",
            Dimensions=[{"Name": "FunctionName", "Value": fn_name}],
            Statistic="Average",
            Period=300,
            EvaluationPeriods=1,
            Threshold=3000.0,
            ComparisonOperator="GreaterThanThreshold",
            TreatMissingData="notBreaching",
        )
        print(f"Configured Error & Duration alarms for {fn_name}")


def create_dashboard(cw_client: boto3.client, region: str, table_name: str) -> None:
    """Create unified CloudWatch Dashboard for Lambda and DynamoDB metrics."""
    body = {
        "widgets": [
            {
                "type": "metric",
                "x": 0,
                "y": 0,
                "width": 12,
                "height": 6,
                "properties": {
                    "title": "Lambda Invocations & Errors",
                    "region": region,
                    "stat": "Sum",
                    "period": 300,
                    "metrics": [
                        ["AWS/Lambda", "Invocations", "FunctionName", "ecommerce-customer-api"],
                        [".", "Errors", ".", "."],
                        [".", "Invocations", ".", "ecommerce-product-api"],
                        [".", "Errors", ".", "."],
                        [".", "Invocations", ".", "ecommerce-order-api"],
                        [".", "Errors", ".", "."],
                    ],
                },
            },
            {
                "type": "metric",
                "x": 12,
                "y": 0,
                "width": 12,
                "height": 6,
                "properties": {
                    "title": "Lambda Average Duration (ms)",
                    "region": region,
                    "stat": "Average",
                    "period": 300,
                    "metrics": [
                        ["AWS/Lambda", "Duration", "FunctionName", "ecommerce-customer-api"],
                        [".", ".", ".", "ecommerce-product-api"],
                        [".", ".", ".", "ecommerce-order-api"],
                    ],
                },
            },
            {
                "type": "metric",
                "x": 0,
                "y": 6,
                "width": 24,
                "height": 6,
                "properties": {
                    "title": f"DynamoDB Consumed Capacity ({table_name})",
                    "region": region,
                    "stat": "Sum",
                    "period": 300,
                    "metrics": [
                        ["AWS/DynamoDB", "ConsumedReadCapacityUnits", "TableName", table_name],
                        [".", "ConsumedWriteCapacityUnits", ".", "."],
                    ],
                },
            },
        ]
    }
    cw_client.put_dashboard(
        DashboardName="Ecommerce-Serverless-Monitor",
        DashboardBody=json.dumps(body),
    )
    print("Created/Updated CloudWatch Dashboard: Ecommerce-Serverless-Monitor")


def main() -> int:
    parser = argparse.ArgumentParser(description="Setup CloudWatch Logs, Alarms, and Dashboard.")
    parser.add_argument("--region", default=DEFAULT_REGION)
    parser.add_argument("--table-name", default=TABLE_NAME)
    parser.add_argument("--retention-days", type=int, default=7)
    args = parser.parse_args()

    try:
        logs_client = boto3.client("logs", region_name=args.region)
        cw_client = boto3.client("cloudwatch", region_name=args.region)
        configure_log_retention(logs_client, args.retention_days)
        create_alarms(cw_client)
        create_dashboard(cw_client, args.region, args.table_name)
    except ClientError as exc:
        print(f"AWS Error: {exc.response['Error']['Code']} - {exc.response['Error']['Message']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
