"""Product service implementing AP-05, AP-06, AP-09, and Product writes."""

import uuid
from decimal import Decimal
from typing import Any

from boto3.dynamodb.conditions import Attr, Key

from utils.constants import (
    CATEGORIES,
    ENTITY_PRODUCT,
    GSI1_NAME,
    GSI2_NAME,
    GSI2PK_PRODUCT_ALL,
    PREFIX_PROD,
    SK_METADATA,
    NotFoundError,
    ValidationError,
    category_gsi1pk,
    clean_item,
    product_cat_gsi1sk,
    product_latest_gsi2sk,
    product_pk,
    table as default_table,
    utc_now_iso,
)
from utils.decimal_encoder import to_decimal
from utils.request import pick_field, require_non_empty_str, run_paginated_query


def _validate_stock(value: Any) -> int:
    if isinstance(value, bool) or value is None:
        raise ValidationError("'stock_quantity' must be a non-negative integer.")
    try:
        stock = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError("'stock_quantity' must be a non-negative integer.") from exc
    if stock < 0:
        raise ValidationError("'stock_quantity' must be >= 0.")
    return stock


def _validate_price(value: Any) -> Decimal:
    try:
        price = to_decimal(value, "price")
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc
    if price <= 0:
        raise ValidationError("'price' must be greater than 0.")
    return price


def create_product(payload: dict[str, Any], table: Any = default_table) -> dict[str, Any]:
    """Create a new Product item with GSI1 (Category) and GSI2 (Latest) keys."""
    product_name = require_non_empty_str(payload, "product_name", "ProductName", field_label="product_name")
    category_id = require_non_empty_str(payload, "category_id", "CategoryID", field_label="category_id").upper()

    raw_cat_name = pick_field(payload, "category_name", "CategoryName")
    if isinstance(raw_cat_name, str) and raw_cat_name.strip():
        category_name = raw_cat_name.strip()
    elif category_id in CATEGORIES:
        category_name = CATEGORIES[category_id]
    else:
        raise ValidationError("'category_name' is required for custom category_id.")

    raw_desc = pick_field(payload, "description", "Description")
    description = raw_desc.strip() if isinstance(raw_desc, str) else ""

    price = _validate_price(pick_field(payload, "price", "Price"))
    stock_quantity = _validate_stock(pick_field(payload, "stock_quantity", "StockQuantity"))

    raw_pid = pick_field(payload, "product_id", "ProductID")
    if raw_pid is not None:
        if not isinstance(raw_pid, str) or not raw_pid.strip():
            raise ValidationError("'product_id' must be a non-empty string.")
        product_id = raw_pid.strip()
    else:
        product_id = f"P{uuid.uuid4().hex[:8].upper()}"

    created_at = utc_now_iso()
    item = {
        "PK": product_pk(product_id),
        "SK": SK_METADATA,
        "EntityType": ENTITY_PRODUCT,
        "ProductID": product_id,
        "CategoryID": category_id,
        "CategoryName": category_name,
        "ProductName": product_name,
        "Description": description,
        "Price": price,
        "StockQuantity": stock_quantity,
        "CreatedAt": created_at,
        "GSI1PK": category_gsi1pk(category_id),
        "GSI1SK": product_cat_gsi1sk(created_at, product_id),
        "GSI2PK": GSI2PK_PRODUCT_ALL,
        "GSI2SK": product_latest_gsi2sk(created_at, product_id),
    }

    table.put_item(
        Item=item,
        ConditionExpression=Attr("PK").not_exists(),
    )
    return clean_item(item)


def get_product_by_id(product_id: str, table: Any = default_table) -> dict[str, Any]:
    """AP-05: Get Product detail by ProductID using GetItem."""
    if not product_id or not product_id.strip():
        raise ValidationError("'product_id' is required.")
    pid = product_id.strip()

    response = table.get_item(
        Key={"PK": product_pk(pid), "SK": SK_METADATA},
    )
    item = response.get("Item")
    if not item:
        raise NotFoundError(f"Product '{pid}' not found.")
    return clean_item(item)


def get_products_by_category(
    category_id: str,
    limit: int = 20,
    next_token: str | None = None,
    table: Any = default_table,
) -> dict[str, Any]:
    """AP-06: Get Products by CategoryID via GSI1 Query (newest first)."""
    if not category_id or not category_id.strip():
        raise ValidationError("'category_id' is required.")
    cid = category_id.strip().upper()

    items, token = run_paginated_query(
        table=table,
        index_name=GSI1_NAME,
        key_condition=(
            Key("GSI1PK").eq(category_gsi1pk(cid)) & Key("GSI1SK").begins_with(PREFIX_PROD)
        ),
        limit=limit,
        next_token=next_token,
    )
    return {
        "category_id": cid,
        "count": len(items),
        "items": items,
        "next_token": token,
    }


def get_latest_products(
    limit: int = 20,
    next_token: str | None = None,
    table: Any = default_table,
) -> dict[str, Any]:
    """AP-09: Get latest Products via GSI2 Query (GSI2PK = ENTITY#PRODUCT, ScanIndexForward=False)."""
    items, token = run_paginated_query(
        table=table,
        index_name=GSI2_NAME,
        key_condition=Key("GSI2PK").eq(GSI2PK_PRODUCT_ALL),
        limit=limit,
        next_token=next_token,
    )
    return {
        "count": len(items),
        "items": items,
        "next_token": token,
    }


def update_product(
    product_id: str,
    payload: dict[str, Any],
    table: Any = default_table,
) -> dict[str, Any]:
    """Update Product attributes using UpdateItem."""
    if not product_id or not product_id.strip():
        raise ValidationError("'product_id' is required.")
    pid = product_id.strip()

    current = get_product_by_id(pid, table=table)

    set_parts: list[str] = []
    expr_values: dict[str, Any] = {}

    product_name = pick_field(payload, "product_name", "ProductName")
    if product_name is not None:
        if not isinstance(product_name, str) or not product_name.strip():
            raise ValidationError("'product_name' must be a non-empty string.")
        set_parts.append("ProductName = :product_name")
        expr_values[":product_name"] = product_name.strip()

    description = pick_field(payload, "description", "Description")
    if description is not None:
        if not isinstance(description, str):
            raise ValidationError("'description' must be a string.")
        set_parts.append("Description = :description")
        expr_values[":description"] = description.strip()

    price = pick_field(payload, "price", "Price")
    if price is not None:
        set_parts.append("Price = :price")
        expr_values[":price"] = _validate_price(price)

    stock = pick_field(payload, "stock_quantity", "StockQuantity")
    if stock is not None:
        set_parts.append("StockQuantity = :stock")
        expr_values[":stock"] = _validate_stock(stock)

    category_id = pick_field(payload, "category_id", "CategoryID")
    category_name = pick_field(payload, "category_name", "CategoryName")
    if category_id is not None:
        if not isinstance(category_id, str) or not category_id.strip():
            raise ValidationError("'category_id' must be a non-empty string.")
        cid = category_id.strip().upper()
        resolved_cat_name = (
            category_name.strip()
            if isinstance(category_name, str) and category_name.strip()
            else CATEGORIES.get(cid)
        )
        if not resolved_cat_name:
            raise ValidationError("'category_name' is required for custom category_id.")
        set_parts.extend(["CategoryID = :cat_id", "CategoryName = :cat_name", "GSI1PK = :gsi1pk", "GSI1SK = :gsi1sk"])
        expr_values[":cat_id"] = cid
        expr_values[":cat_name"] = resolved_cat_name
        expr_values[":gsi1pk"] = category_gsi1pk(cid)
        expr_values[":gsi1sk"] = product_cat_gsi1sk(current["CreatedAt"], pid)
    elif category_name is not None:
        if not isinstance(category_name, str) or not category_name.strip():
            raise ValidationError("'category_name' must be a non-empty string.")
        set_parts.append("CategoryName = :cat_name")
        expr_values[":cat_name"] = category_name.strip()

    if not set_parts:
        raise ValidationError("At least one updatable field is required.")

    response = table.update_item(
        Key={"PK": product_pk(pid), "SK": SK_METADATA},
        UpdateExpression="SET " + ", ".join(set_parts),
        ConditionExpression=Attr("PK").exists(),
        ExpressionAttributeValues=expr_values,
        ReturnValues="ALL_NEW",
    )
    return clean_item(response["Attributes"])
