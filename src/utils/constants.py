"""Shared schema constants, key builders, exceptions, and boto3 DynamoDB setup."""

import os
from datetime import datetime, timezone
from typing import Any

import boto3

TABLE_NAME: str = os.environ.get("TABLE_NAME", "EcommerceSingleTable")
GSI1_NAME: str = "GSI1"
GSI2_NAME: str = "GSI2"

ENTITY_CUSTOMER: str = "Customer"
ENTITY_PRODUCT: str = "Product"
ENTITY_ORDER: str = "Order"
ENTITY_ORDER_ITEM: str = "OrderItem"

PREFIX_CUST: str = "CUST#"
PREFIX_ORD: str = "ORD#"
PREFIX_ITEM: str = "ITEM#"
PREFIX_PROD: str = "PROD#"
PREFIX_EMAIL: str = "EMAIL#"
PREFIX_CAT: str = "CAT#"
PREFIX_STATUS: str = "STATUS#"
GSI2PK_PRODUCT_ALL: str = "ENTITY#PRODUCT"

SK_PROFILE: str = "PROFILE"
SK_METADATA: str = "METADATA"

ORDER_STATUSES: tuple[str, ...] = (
    "PENDING",
    "PROCESSING",
    "SHIPPED",
    "COMPLETED",
    "CANCELLED",
)

CATEGORIES: dict[str, str] = {
    "CAT01": "Laptop & PC",
    "CAT02": "Ban phim & Chuot",
    "CAT03": "Man hinh",
    "CAT04": "Tai nghe & Loa",
    "CAT05": "Luu tru SSD/USB",
    "CAT06": "Thiet bi mang",
    "CAT07": "Phu kien dien thoai",
    "CAT08": "May in & Van phong",
    "CAT09": "Linh kien may tinh",
    "CAT10": "Thiet bi thong minh",
}

# Initialize AWS SDK resource/client outside lambda_handler for warm-start reuse.
AWS_REGION: str = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or "us-east-1"
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(TABLE_NAME)
dynamodb_client = boto3.client("dynamodb", region_name=AWS_REGION)


class ApiError(Exception):
    """Base application error mapped to an HTTP status code."""

    status_code: int = 500

    def __init__(self, message: str, details: Any = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class ValidationError(ApiError):
    """Raised when input parameters or request payload are invalid (HTTP 400)."""

    status_code = 400


class NotFoundError(ApiError):
    """Raised when a requested entity does not exist (HTTP 404)."""

    status_code = 404


class ConflictError(ApiError):
    """Raised on duplicate keys or failed DynamoDB conditional checks (HTTP 409)."""

    status_code = 409


def utc_now_iso() -> str:
    """Return current UTC timestamp formatted as YYYY-MM-DDTHH:MM:SSZ."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def customer_pk(customer_id: str) -> str:
    return f"{PREFIX_CUST}{customer_id}"


def product_pk(product_id: str) -> str:
    return f"{PREFIX_PROD}{product_id}"


def order_pk(order_id: str) -> str:
    return f"{PREFIX_ORD}{order_id}"


def order_item_sk(product_id: str) -> str:
    return f"{PREFIX_ITEM}{product_id}"


def email_gsi1pk(email: str) -> str:
    return f"{PREFIX_EMAIL}{email.strip().lower()}"


def category_gsi1pk(category_id: str) -> str:
    return f"{PREFIX_CAT}{category_id}"


def product_cat_gsi1sk(created_at: str, product_id: str) -> str:
    return f"{PREFIX_PROD}{created_at}#{product_id}"


def product_latest_gsi2sk(created_at: str, product_id: str) -> str:
    return f"{created_at}#{product_id}"


def order_gsi_sk(created_at: str, order_id: str) -> str:
    return f"{PREFIX_ORD}{created_at}#{order_id}"


def status_gsi2pk(order_status: str) -> str:
    return f"{PREFIX_STATUS}{order_status}"


INTERNAL_KEYS: tuple[str, ...] = ("PK", "SK", "GSI1PK", "GSI1SK", "GSI2PK", "GSI2SK")


def clean_item(item: dict[str, Any]) -> dict[str, Any]:
    """Strip internal Single-Table keys before returning an item in API responses."""
    return {k: v for k, v in item.items() if k not in INTERNAL_KEYS}
