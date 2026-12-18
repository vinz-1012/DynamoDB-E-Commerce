"""AWS Lambda handler for Customer endpoints (AP-01, AP-02, AP-08, Customer writes)."""

import os
import sys
from typing import Any

_SRC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from services.customer_service import (  # noqa: E402
    create_customer,
    get_customer_by_email,
    get_customer_by_id,
    get_customer_orders,
    update_customer,
)
from utils.constants import ValidationError, table as default_table  # noqa: E402
from utils.request import parse_event, parse_limit  # noqa: E402
from utils.response import created_response, error_response, handle_exception, success_response  # noqa: E402


def _extract_customer_id(path: str, path_params: dict[str, str]) -> tuple[str | None, bool]:
    """Return (customer_id, is_orders_subroute) from pathParameters or raw path."""
    segments = [seg for seg in path.strip("/").split("/") if seg]
    cid = (
        path_params.get("customer_id")
        or path_params.get("customerId")
        or path_params.get("id")
    )
    if len(segments) >= 3 and segments[0] == "customers" and segments[2] == "orders":
        return cid or segments[1], True
    if len(segments) == 2 and segments[0] == "customers":
        return cid or segments[1], False
    if cid:
        is_orders = len(segments) >= 1 and segments[-1] == "orders"
        return cid, is_orders
    return None, False


def lambda_handler(
    event: dict[str, Any],
    context: Any = None,
    table: Any = default_table,
) -> dict[str, Any]:
    """Lambda entrypoint for /customers routes."""
    try:
        req = parse_event(event)
        if req.method == "OPTIONS":
            return success_response({})

        customer_id, is_orders_subroute = _extract_customer_id(req.path, req.path_params)

        if req.method == "POST" and req.path == "/customers":
            created = create_customer(req.body, table=table)
            return created_response(created)

        if req.method == "GET":
            if is_orders_subroute and customer_id:
                limit = parse_limit(req.query_params)
                next_token = req.query_params.get("next_token")
                result = get_customer_orders(
                    customer_id=customer_id,
                    limit=limit,
                    next_token=next_token,
                    table=table,
                )
                return success_response(result)

            if customer_id:
                customer = get_customer_by_id(customer_id, table=table)
                return success_response(customer)

            if req.path == "/customers":
                email = req.query_params.get("email")
                if not email:
                    raise ValidationError(
                        "Provide 'email' query parameter or '/customers/{customer_id}' path parameter."
                    )
                customer = get_customer_by_email(email, table=table)
                return success_response(customer)

        if req.method in ("PUT", "PATCH") and customer_id and not is_orders_subroute:
            updated = update_customer(customer_id, req.body, table=table)
            return success_response(updated)

        return error_response(404, f"Route not found: {req.method} {req.path}")
    except Exception as exc:
        return handle_exception(exc)

