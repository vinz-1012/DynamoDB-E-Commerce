"""Order service implementing AP-02, AP-03, AP-04, AP-07, AP-10, and atomic Order writes."""

import uuid
from decimal import Decimal
from typing import Any

from boto3.dynamodb.conditions import Attr, Key
from boto3.dynamodb.types import TypeSerializer

from utils.constants import (
    ENTITY_ORDER,
    ENTITY_ORDER_ITEM,
    GSI1_NAME,
    GSI2_NAME,
    ORDER_STATUSES,
    PREFIX_ITEM,
    PREFIX_ORD,
    SK_METADATA,
    SK_PROFILE,
    TABLE_NAME,
    ConflictError,
    NotFoundError,
    ValidationError,
    clean_item,
    customer_pk,
    dynamodb_client as default_client,
    order_gsi_sk,
    order_item_sk,
    order_pk,
    product_pk,
    status_gsi2pk,
    table as default_table,
    utc_now_iso,
)
from utils.decimal_encoder import to_decimal
from utils.request import pick_field, require_non_empty_str, run_paginated_query

MAX_ORDER_LINE_ITEMS = 40

_serializer = TypeSerializer()


def _serialize_map(data: dict[str, Any]) -> dict[str, Any]:
    return {k: _serializer.serialize(v) for k, v in data.items()}


def _validate_status(status: str) -> str:
    normalized = status.strip().upper()
    if normalized not in ORDER_STATUSES:
        allowed = ", ".join(ORDER_STATUSES)
        raise ValidationError(f"Invalid 'order_status'. Allowed values: {allowed}.")
    return normalized


def _normalize_order_items(raw_items: Any) -> list[tuple[str, int]]:
    if not isinstance(raw_items, list) or not raw_items:
        raise ValidationError("'items' must be a non-empty list of {product_id, quantity}.")

    merged: dict[str, int] = {}
    for idx, entry in enumerate(raw_items):
        if not isinstance(entry, dict):
            raise ValidationError(f"'items[{idx}]' must be an object.")
        pid = require_non_empty_str(entry, "product_id", "ProductID", field_label=f"items[{idx}].product_id")
        raw_qty = pick_field(entry, "quantity", "Quantity")
        if isinstance(raw_qty, bool) or raw_qty is None:
            raise ValidationError(f"'items[{idx}].quantity' must be a positive integer.")
        try:
            qty = int(raw_qty)
        except (TypeError, ValueError) as exc:
            raise ValidationError(f"'items[{idx}].quantity' must be a positive integer.") from exc
        if qty <= 0:
            raise ValidationError(f"'items[{idx}].quantity' must be > 0.")
        merged[pid] = merged.get(pid, 0) + qty

    if len(merged) > MAX_ORDER_LINE_ITEMS:
        raise ValidationError(f"An order can contain at most {MAX_ORDER_LINE_ITEMS} distinct products.")
    return list(merged.items())


def create_order(
    payload: dict[str, Any],
    table: Any = default_table,
    client: Any = default_client,
    table_name: str = TABLE_NAME,
) -> dict[str, Any]:
    """Create an Order + OrderItems atomically using DynamoDB TransactWriteItems."""
    customer_id = require_non_empty_str(payload, "customer_id", "CustomerID", field_label="customer_id")
    line_items = _normalize_order_items(pick_field(payload, "items", "Items"))

    raw_oid = pick_field(payload, "order_id", "OrderID")
    if raw_oid is not None:
        if not isinstance(raw_oid, str) or not raw_oid.strip():
            raise ValidationError("'order_id' must be a non-empty string.")
        order_id = raw_oid.strip()
    else:
        order_id = f"O{uuid.uuid4().hex[:10].upper()}"

    # 1. Verify Customer exists (AP-01) and obtain default shipping address.
    cust_resp = table.get_item(Key={"PK": customer_pk(customer_id), "SK": SK_PROFILE})
    customer = cust_resp.get("Item")
    if not customer:
        raise NotFoundError(f"Customer '{customer_id}' not found.")

    raw_shipping = pick_field(payload, "shipping_address", "ShippingAddress")
    if isinstance(raw_shipping, str) and raw_shipping.strip():
        shipping_address = raw_shipping.strip()
    else:
        shipping_address = str(customer.get("Address", "")).strip()
        if not shipping_address:
            raise ValidationError("'shipping_address' is required.")

    # 2. Fetch each Product (AP-05) for authoritative Price, ProductName, and stock check.
    total_amount = Decimal("0")
    order_subitems: list[dict[str, Any]] = []
    stock_updates: list[dict[str, Any]] = []

    for pid, qty in line_items:
        prod_resp = table.get_item(Key={"PK": product_pk(pid), "SK": SK_METADATA})
        product = prod_resp.get("Item")
        if not product:
            raise NotFoundError(f"Product '{pid}' not found.")

        available_stock = int(product.get("StockQuantity", 0))
        if available_stock < qty:
            raise ConflictError(
                f"Insufficient stock for product '{pid}': requested {qty}, available {available_stock}."
            )

        unit_price = to_decimal(product["Price"], "Price")
        subtotal = unit_price * qty
        total_amount += subtotal

        order_subitems.append(
            {
                "PK": order_pk(order_id),
                "SK": order_item_sk(pid),
                "EntityType": ENTITY_ORDER_ITEM,
                "OrderID": order_id,
                "ProductID": pid,
                "ProductName": str(product["ProductName"]),
                "Quantity": qty,
                "UnitPrice": unit_price,
                "Subtotal": subtotal,
            }
        )
        stock_updates.append(
            {
                "Update": {
                    "TableName": table_name,
                    "Key": _serialize_map({"PK": product_pk(pid), "SK": SK_METADATA}),
                    "UpdateExpression": "SET StockQuantity = StockQuantity - :qty",
                    "ConditionExpression": "attribute_exists(PK) AND StockQuantity >= :qty",
                    "ExpressionAttributeValues": {":qty": _serializer.serialize(qty)},
                }
            }
        )

    created_at = utc_now_iso()
    initial_status = "PENDING"
    order_meta = {
        "PK": order_pk(order_id),
        "SK": SK_METADATA,
        "EntityType": ENTITY_ORDER,
        "OrderID": order_id,
        "CustomerID": customer_id,
        "OrderStatus": initial_status,
        "TotalAmount": total_amount,
        "ShippingAddress": shipping_address,
        "CreatedAt": created_at,
        "UpdatedAt": created_at,
        "GSI1PK": customer_pk(customer_id),
        "GSI1SK": order_gsi_sk(created_at, order_id),
        "GSI2PK": status_gsi2pk(initial_status),
        "GSI2SK": order_gsi_sk(created_at, order_id),
    }

    transact_items: list[dict[str, Any]] = [
        {
            "ConditionCheck": {
                "TableName": table_name,
                "Key": _serialize_map({"PK": customer_pk(customer_id), "SK": SK_PROFILE}),
                "ConditionExpression": "attribute_exists(PK)",
            }
        },
        {
            "Put": {
                "TableName": table_name,
                "Item": _serialize_map(order_meta),
                "ConditionExpression": "attribute_not_exists(PK)",
            }
        },
    ]
    transact_items.extend(stock_updates)
    for subitem in order_subitems:
        transact_items.append(
            {
                "Put": {
                    "TableName": table_name,
                    "Item": _serialize_map(subitem),
                    "ConditionExpression": "attribute_not_exists(PK) AND attribute_not_exists(SK)",
                }
            }
        )

    client.transact_write_items(TransactItems=transact_items)

    result = clean_item(order_meta)
    result["items"] = [clean_item(sub) for sub in order_subitems]
    return result


def get_order_detail(order_id: str, table: Any = default_table) -> dict[str, Any]:
    """AP-03 + AP-04: Retrieve Order METADATA and all OrderItems in a single Base Table Query."""
    if not order_id or not order_id.strip():
        raise ValidationError("'order_id' is required.")
    oid = order_id.strip()

    items: list[dict[str, Any]] = []
    last_key: dict[str, Any] | None = None
    while True:
        query_kwargs: dict[str, Any] = {
            "KeyConditionExpression": Key("PK").eq(order_pk(oid)),
        }
        if last_key:
            query_kwargs["ExclusiveStartKey"] = last_key
        response = table.query(**query_kwargs)
        items.extend(response.get("Items", []))
        last_key = response.get("LastEvaluatedKey")
        if not last_key:
            break

    order_meta: dict[str, Any] | None = None
    order_items: list[dict[str, Any]] = []
    for item in items:
        sk = item.get("SK", "")
        if sk == SK_METADATA:
            order_meta = clean_item(item)
        elif sk.startswith(PREFIX_ITEM):
            order_items.append(clean_item(item))

    if not order_meta:
        raise NotFoundError(f"Order '{oid}' not found.")

    order_meta["items"] = order_items
    return order_meta


def get_order_items(order_id: str, table: Any = default_table) -> dict[str, Any]:
    """AP-04: Retrieve only OrderItems for an OrderID via Base Table Query."""
    if not order_id or not order_id.strip():
        raise ValidationError("'order_id' is required.")
    oid = order_id.strip()

    response = table.query(
        KeyConditionExpression=(
            Key("PK").eq(order_pk(oid)) & Key("SK").begins_with(PREFIX_ITEM)
        ),
    )
    items = [clean_item(item) for item in response.get("Items", [])]
    if not items:
        # Check if order exists to distinguish empty items vs missing order.
        meta = table.get_item(Key={"PK": order_pk(oid), "SK": SK_METADATA}).get("Item")
        if not meta:
            raise NotFoundError(f"Order '{oid}' not found.")

    return {
        "order_id": oid,
        "count": len(items),
        "items": items,
    }


def get_orders_by_customer(
    customer_id: str,
    limit: int = 20,
    next_token: str | None = None,
    table: Any = default_table,
) -> dict[str, Any]:
    """AP-02: Query Orders by CustomerID via GSI1."""
    if not customer_id or not customer_id.strip():
        raise ValidationError("'customer_id' is required.")
    cid = customer_id.strip()

    items, token = run_paginated_query(
        table=table,
        index_name=GSI1_NAME,
        key_condition=(
            Key("GSI1PK").eq(customer_pk(cid)) & Key("GSI1SK").begins_with(PREFIX_ORD)
        ),
        limit=limit,
        next_token=next_token,
    )
    return {
        "customer_id": cid,
        "count": len(items),
        "items": items,
        "next_token": token,
    }


def get_orders_by_status(
    order_status: str,
    limit: int = 20,
    next_token: str | None = None,
    table: Any = default_table,
) -> dict[str, Any]:
    """AP-07: Query Orders by OrderStatus via GSI2."""
    status = _validate_status(order_status)

    items, token = run_paginated_query(
        table=table,
        index_name=GSI2_NAME,
        key_condition=(
            Key("GSI2PK").eq(status_gsi2pk(status)) & Key("GSI2SK").begins_with(PREFIX_ORD)
        ),
        limit=limit,
        next_token=next_token,
    )
    return {
        "order_status": status,
        "count": len(items),
        "items": items,
        "next_token": token,
    }


def get_orders_by_status_and_date(
    order_status: str,
    start_date: str,
    end_date: str,
    limit: int = 20,
    next_token: str | None = None,
    table: Any = default_table,
) -> dict[str, Any]:
    """AP-10: Query Orders by OrderStatus and CreatedAt range via GSI2 BETWEEN."""
    status = _validate_status(order_status)
    start = start_date.strip()
    end = end_date.strip()
    if not start or not end:
        raise ValidationError("'start_date' and 'end_date' must be non-empty ISO timestamps or dates.")
    if start > end:
        raise ValidationError("'start_date' must be less than or equal to 'end_date'.")

    items, token = run_paginated_query(
        table=table,
        index_name=GSI2_NAME,
        key_condition=(
            Key("GSI2PK").eq(status_gsi2pk(status))
            & Key("GSI2SK").between(f"{PREFIX_ORD}{start}", f"{PREFIX_ORD}{end}~")
        ),
        limit=limit,
        next_token=next_token,
    )
    return {
        "order_status": status,
        "start_date": start,
        "end_date": end,
        "count": len(items),
        "items": items,
        "next_token": token,
    }


def update_order_status(
    order_id: str,
    payload: dict[str, Any],
    table: Any = default_table,
) -> dict[str, Any]:
    """Update OrderStatus and keep GSI2PK synchronized using UpdateItem."""
    if not order_id or not order_id.strip():
        raise ValidationError("'order_id' is required.")
    oid = order_id.strip()

    raw_status = require_non_empty_str(payload, "order_status", "OrderStatus", field_label="order_status")
    new_status = _validate_status(raw_status)

    existing = table.get_item(Key={"PK": order_pk(oid), "SK": SK_METADATA}).get("Item")
    if not existing:
        raise NotFoundError(f"Order '{oid}' not found.")

    updated_at = utc_now_iso()
    response = table.update_item(
        Key={"PK": order_pk(oid), "SK": SK_METADATA},
        UpdateExpression="SET OrderStatus = :status, UpdatedAt = :updated_at, GSI2PK = :gsi2pk",
        ConditionExpression=Attr("PK").exists(),
        ExpressionAttributeValues={
            ":status": new_status,
            ":updated_at": updated_at,
            ":gsi2pk": status_gsi2pk(new_status),
        },
        ReturnValues="ALL_NEW",
    )
    return clean_item(response["Attributes"])
