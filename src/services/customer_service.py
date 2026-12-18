"""Customer service implementing AP-01, AP-02, AP-08, and Customer writes."""

import uuid
from typing import Any

from boto3.dynamodb.conditions import Attr, Key

from utils.constants import (
    ENTITY_CUSTOMER,
    GSI1_NAME,
    SK_PROFILE,
    ConflictError,
    NotFoundError,
    ValidationError,
    clean_item,
    customer_pk,
    email_gsi1pk,
    table as default_table,
    utc_now_iso,
)
from utils.request import pick_field, require_non_empty_str


def _validate_email(email: str) -> str:
    normalized = email.strip().lower()
    if "@" not in normalized or "." not in normalized.split("@", 1)[-1]:
        raise ValidationError("'email' must be a valid email address.")
    return normalized


def create_customer(payload: dict[str, Any], table: Any = default_table) -> dict[str, Any]:
    """Create a new Customer item after checking email uniqueness on GSI1 (AP-08)."""
    full_name = require_non_empty_str(payload, "full_name", "FullName", field_label="full_name")
    raw_email = require_non_empty_str(payload, "email", "Email", field_label="email")
    email = _validate_email(raw_email)
    phone = require_non_empty_str(payload, "phone", "Phone", field_label="phone")
    address = require_non_empty_str(payload, "address", "Address", field_label="address")

    raw_cid = pick_field(payload, "customer_id", "CustomerID")
    if raw_cid is not None:
        if not isinstance(raw_cid, str) or not raw_cid.strip():
            raise ValidationError("'customer_id' must be a non-empty string.")
        customer_id = raw_cid.strip()
    else:
        customer_id = f"C{uuid.uuid4().hex[:8].upper()}"

    # Ensure email uniqueness via GSI1 (AP-08) without scanning.
    existing_email = table.query(
        IndexName=GSI1_NAME,
        KeyConditionExpression=(
            Key("GSI1PK").eq(email_gsi1pk(email)) & Key("GSI1SK").begins_with("CUST#")
        ),
        Limit=1,
    )
    if existing_email.get("Items"):
        raise ConflictError(f"Customer with email '{email}' already exists.")

    created_at = utc_now_iso()
    item = {
        "PK": customer_pk(customer_id),
        "SK": SK_PROFILE,
        "EntityType": ENTITY_CUSTOMER,
        "CustomerID": customer_id,
        "FullName": full_name,
        "Email": email,
        "Phone": phone,
        "Address": address,
        "CreatedAt": created_at,
        "GSI1PK": email_gsi1pk(email),
        "GSI1SK": customer_pk(customer_id),
    }

    table.put_item(
        Item=item,
        ConditionExpression=Attr("PK").not_exists(),
    )
    return clean_item(item)


def get_customer_by_id(customer_id: str, table: Any = default_table) -> dict[str, Any]:
    """AP-01: Get Customer profile by CustomerID using GetItem."""
    if not customer_id or not customer_id.strip():
        raise ValidationError("'customer_id' is required.")
    cid = customer_id.strip()

    response = table.get_item(
        Key={"PK": customer_pk(cid), "SK": SK_PROFILE},
    )
    item = response.get("Item")
    if not item:
        raise NotFoundError(f"Customer '{cid}' not found.")
    return clean_item(item)


def get_customer_by_email(email: str, table: Any = default_table) -> dict[str, Any]:
    """AP-08: Find Customer by Email via GSI1 Query."""
    if not email or not email.strip():
        raise ValidationError("'email' query parameter is required.")
    normalized = _validate_email(email)

    response = table.query(
        IndexName=GSI1_NAME,
        KeyConditionExpression=(
            Key("GSI1PK").eq(email_gsi1pk(normalized)) & Key("GSI1SK").begins_with("CUST#")
        ),
        Limit=1,
    )
    items = response.get("Items", [])
    if not items:
        raise NotFoundError(f"Customer with email '{normalized}' not found.")
    return clean_item(items[0])


def get_customer_orders(
    customer_id: str,
    limit: int = 20,
    next_token: str | None = None,
    table: Any = default_table,
) -> dict[str, Any]:
    """AP-02: Get Orders of a Customer via GSI1 Query with pagination."""
    from services.order_service import get_orders_by_customer

    return get_orders_by_customer(
        customer_id=customer_id,
        limit=limit,
        next_token=next_token,
        table=table,
    )


def update_customer(
    customer_id: str,
    payload: dict[str, Any],
    table: Any = default_table,
) -> dict[str, Any]:
    """Update Customer profile fields using UpdateItem."""
    if not customer_id or not customer_id.strip():
        raise ValidationError("'customer_id' is required.")
    cid = customer_id.strip()

    current = get_customer_by_id(cid, table=table)

    set_parts: list[str] = []
    expr_values: dict[str, Any] = {}

    full_name = pick_field(payload, "full_name", "FullName")
    if full_name is not None:
        if not isinstance(full_name, str) or not full_name.strip():
            raise ValidationError("'full_name' must be a non-empty string.")
        set_parts.append("FullName = :full_name")
        expr_values[":full_name"] = full_name.strip()

    phone = pick_field(payload, "phone", "Phone")
    if phone is not None:
        if not isinstance(phone, str) or not phone.strip():
            raise ValidationError("'phone' must be a non-empty string.")
        set_parts.append("Phone = :phone")
        expr_values[":phone"] = phone.strip()

    address = pick_field(payload, "address", "Address")
    if address is not None:
        if not isinstance(address, str) or not address.strip():
            raise ValidationError("'address' must be a non-empty string.")
        set_parts.append("Address = :address")
        expr_values[":address"] = address.strip()

    raw_email = pick_field(payload, "email", "Email")
    if raw_email is not None:
        if not isinstance(raw_email, str) or not raw_email.strip():
            raise ValidationError("'email' must be a non-empty string.")
        new_email = _validate_email(raw_email)
        if new_email != current["Email"]:
            existing_email = table.query(
                IndexName=GSI1_NAME,
                KeyConditionExpression=(
                    Key("GSI1PK").eq(email_gsi1pk(new_email)) & Key("GSI1SK").begins_with("CUST#")
                ),
                Limit=1,
            )
            if existing_email.get("Items"):
                raise ConflictError(f"Customer with email '{new_email}' already exists.")
            set_parts.append("Email = :email")
            set_parts.append("GSI1PK = :gsi1pk")
            expr_values[":email"] = new_email
            expr_values[":gsi1pk"] = email_gsi1pk(new_email)

    if not set_parts:
        raise ValidationError("At least one updatable field (full_name, email, phone, address) is required.")

    response = table.update_item(
        Key={"PK": customer_pk(cid), "SK": SK_PROFILE},
        UpdateExpression="SET " + ", ".join(set_parts),
        ConditionExpression=Attr("PK").exists(),
        ExpressionAttributeValues=expr_values,
        ReturnValues="ALL_NEW",
    )
    return clean_item(response["Attributes"])
