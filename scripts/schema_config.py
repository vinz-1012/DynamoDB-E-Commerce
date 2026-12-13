"""Shared schema and AWS configuration constants for the E-Commerce Single-Table."""

import os

TABLE_NAME: str = os.environ.get("TABLE_NAME", "EcommerceSingleTable")
DEFAULT_REGION: str = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")

PROJECT_TAG: str = "DynamoDB-Ecommerce"
DEFAULT_OWNER: str = os.environ.get("OWNER_TAG", "Member1")

GSI1_NAME: str = "GSI1"
GSI2_NAME: str = "GSI2"

ORDER_STATUSES: tuple[str, ...] = ("PENDING", "PROCESSING", "SHIPPED", "COMPLETED", "CANCELLED")

CATEGORIES: tuple[tuple[str, str], ...] = (
    ("CAT01", "Laptop & PC"),
    ("CAT02", "Ban phim & Chuot"),
    ("CAT03", "Man hinh"),
    ("CAT04", "Tai nghe & Loa"),
    ("CAT05", "Luu tru SSD/USB"),
    ("CAT06", "Thiet bi mang"),
    ("CAT07", "Phu kien dien thoai"),
    ("CAT08", "May in & Van phong"),
    ("CAT09", "Linh kien may tinh"),
    ("CAT10", "Thiet bi thong minh"),
)
