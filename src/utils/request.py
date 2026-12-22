"""API Gateway event parsing, query pagination, and input validation helpers."""

import base64
import json
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from utils.constants import ValidationError, clean_item
from utils.decimal_encoder import DecimalEncoder

ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{2,32}$")
EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
PHONE_PATTERN = re.compile(r"^\+?[0-9]{9,15}$")
ISO_DATE_PATTERN = re.compile(
    r"^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?)?$"
)


@dataclass(frozen=True)
class ParsedRequest:
    """Normalized HTTP request extracted from API Gateway v1/v2 or direct test event."""

    method: str
    path: str
    path_params: dict[str, str]
    query_params: dict[str, str]
    body: dict[str, Any]


def _extract_method(event: dict[str, Any]) -> str:
    request_ctx = event.get("requestContext") or {}
    http_ctx = request_ctx.get("http") or {}
    method = http_ctx.get("method") or event.get("httpMethod") or ""
    return str(method).upper()


def _extract_path(event: dict[str, Any]) -> str:
    request_ctx = event.get("requestContext") or {}
    http_ctx = request_ctx.get("http") or {}
    path = (
        event.get("rawPath")
        or http_ctx.get("path")
        or event.get("path")
        or "/"
    )
    stage = request_ctx.get("stage")
    if stage and stage != "$default" and path.startswith(f"/{stage}/"):
        path = path[len(stage) + 1 :]
    normalized = path.rstrip("/") or "/"
    return normalized


def parse_json_body(event: dict[str, Any]) -> dict[str, Any]:
    """Parse JSON body from API Gateway event (handles raw string, dict, or base64)."""
    raw_body = event.get("body")
    if raw_body is None or raw_body == "":
        return {}
    if isinstance(raw_body, dict):
        return raw_body
    if not isinstance(raw_body, str):
        raise ValidationError("Request body must be a JSON object.")

    if event.get("isBase64Encoded"):
        try:
            raw_body = base64.b64decode(raw_body).decode("utf-8")
        except Exception as exc:
            raise ValidationError("Invalid base64-encoded request body.") from exc

    try:
        parsed = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise ValidationError("Request body is not valid JSON.") from exc

    if not isinstance(parsed, dict):
        raise ValidationError("Request body must be a JSON object.")
    return parsed


def parse_event(event: dict[str, Any]) -> ParsedRequest:
    """Parse an API Gateway HTTP API (v2) or REST API (v1) event into ParsedRequest."""
    if not isinstance(event, dict):
        raise ValidationError("Invalid Lambda event payload.")

    method = _extract_method(event)
    path = _extract_path(event)
    raw_path_params = event.get("pathParameters") or {}
    raw_query_params = event.get("queryStringParameters") or {}

    path_params = {str(k): str(v) for k, v in raw_path_params.items() if v is not None}
    query_params = {str(k): str(v) for k, v in raw_query_params.items() if v is not None}
    body = parse_json_body(event) if method in ("POST", "PUT", "PATCH") else {}

    return ParsedRequest(
        method=method,
        path=path,
        path_params=path_params,
        query_params=query_params,
        body=body,
    )


def parse_limit(query_params: dict[str, str], default: int = 20, max_limit: int = 100) -> int:
    """Parse and validate pagination limit query parameter."""
    raw = query_params.get("limit")
    if raw is None or raw == "":
        return default
    try:
        limit = int(raw)
    except ValueError as exc:
        raise ValidationError("'limit' must be an integer.") from exc
    if limit < 1 or limit > max_limit:
        raise ValidationError(f"'limit' must be between 1 and {max_limit}.")
    return limit


def encode_next_token(last_evaluated_key: dict[str, Any] | None) -> str | None:
    """Encode DynamoDB LastEvaluatedKey into a URL-safe base64 pagination cursor."""
    if not last_evaluated_key:
        return None
    raw = json.dumps(last_evaluated_key, cls=DecimalEncoder, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii")


def decode_next_token(token: str | None) -> dict[str, Any] | None:
    """Decode pagination cursor back into DynamoDB ExclusiveStartKey."""
    if not token:
        return None
    try:
        decoded = base64.urlsafe_b64decode(token.encode("ascii")).decode("utf-8")
        key = json.loads(decoded)
    except Exception as exc:
        raise ValidationError("Invalid 'next_token' pagination cursor.") from exc
    if not isinstance(key, dict) or "PK" not in key or "SK" not in key:
        raise ValidationError("Invalid 'next_token' pagination cursor.")
    return key


def pick_field(data: dict[str, Any], *keys: str) -> Any:
    """Return the first non-None value matching any of the candidate key names."""
    for key in keys:
        if key in data and data[key] is not None:
            return data[key]
    return None


def require_non_empty_str(data: dict[str, Any], *keys: str, field_label: str) -> str:
    """Extract and validate a required non-empty string field."""
    val = pick_field(data, *keys)
    if not isinstance(val, str) or not val.strip():
        raise ValidationError(f"'{field_label}' is required and must be a non-empty string.")
    return val.strip()


def validate_id(value: Any, field_name: str = "id") -> str:
    """Validate entity ID format (2-32 alphanumeric, '_' or '-' chars; blocks '#')."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"'{field_name}' is required and must be a non-empty string.")
    cleaned = value.strip()
    if not ID_PATTERN.match(cleaned):
        raise ValidationError(
            f"'{field_name}' must be 2-32 characters of letters, digits, '_' or '-'."
        )
    return cleaned


def validate_email(value: Any) -> str:
    """Validate and normalize email address using a strict regex."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("'email' is required and must be a valid email address.")
    normalized = value.strip().lower()
    if len(normalized) > 254 or ".." in normalized or not EMAIL_PATTERN.match(normalized):
        raise ValidationError("'email' must be a valid email address.")
    return normalized


def validate_phone(value: Any) -> str:
    """Validate phone number (9-15 digits with optional leading '+')."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("'phone' is required and must be a non-empty string.")
    compact = re.sub(r"[\s-]+", "", value.strip())
    if not PHONE_PATTERN.match(compact):
        raise ValidationError("'phone' must contain 9-15 digits (optional leading '+').")
    return compact


def validate_iso_date(value: Any, field_name: str) -> str:
    """Validate ISO-8601 date or UTC timestamp string for range queries."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"'{field_name}' must be a non-empty ISO-8601 date or timestamp.")
    cleaned = value.strip()
    if not ISO_DATE_PATTERN.match(cleaned):
        raise ValidationError(
            f"'{field_name}' must be formatted as YYYY-MM-DD or YYYY-MM-DDTHH:MM:SSZ."
        )
    iso_candidate = cleaned[:-1] + "+00:00" if cleaned.endswith("Z") else cleaned
    try:
        datetime.fromisoformat(iso_candidate)
    except ValueError as exc:
        raise ValidationError(f"'{field_name}' is not a valid calendar date/time.") from exc
    return cleaned


def run_paginated_query(
    table: Any,
    index_name: str,
    key_condition: Any,
    limit: int = 20,
    next_token: str | None = None,
    scan_index_forward: bool = False,
) -> tuple[list[dict[str, Any]], str | None]:
    """Execute a paginated DynamoDB GSI query and return cleaned items plus next_token."""
    query_kwargs: dict[str, Any] = {
        "IndexName": index_name,
        "KeyConditionExpression": key_condition,
        "ScanIndexForward": scan_index_forward,
        "Limit": limit,
    }
    start_key = decode_next_token(next_token)
    if start_key:
        query_kwargs["ExclusiveStartKey"] = start_key

    response = table.query(**query_kwargs)
    items = [clean_item(item) for item in response.get("Items", [])]
    return items, encode_next_token(response.get("LastEvaluatedKey"))
