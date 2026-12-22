"""AWS Lambda handler for Customer endpoints (AP-01, AP-02, AP-08, Customer writes)."""

import os
import sys
import time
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
from utils.logger import get_request_id, log_request_outcome  # noqa: E402
from utils.request import parse_event, parse_limit  # noqa: E402
from utils.response import created_response, error_response, handle_exception, success_response  # noqa: E402

SERVICE_NAME = "ecommerce-customer-api"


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
    start_ts = time.perf_counter()
    request_id = get_request_id(event, context)
    response: dict[str, Any] = {}
    error_type: str | None = None
    error_message: str | None = None
    try:
        req = parse_event(event)
        if req.method == "OPTIONS":
            response = success_response({})
            return response

        customer_id, is_orders_subroute = _extract_customer_id(req.path, req.path_params)

        if req.method == "POST" and req.path == "/customers":
            created = create_customer(req.body, table=table)
            response = created_response(created)
            return response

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
                response = success_response(result)
                return response

            if customer_id:
                customer = get_customer_by_id(customer_id, table=table)
                response = success_response(customer)
                return response

            if req.path == "/customers":
                email = req.query_params.get("email")
                if not email:
                    raise ValidationError(
                        "Provide 'email' query parameter or '/customers/{customer_id}' path parameter."
                    )
                customer = get_customer_by_email(email, table=table)
                response = success_response(customer)
                return response

        if req.method in ("PUT", "PATCH") and customer_id and not is_orders_subroute:
            updated = update_customer(customer_id, req.body, table=table)
            response = success_response(updated)
            return response

        response = error_response(404, f"Route not found: {req.method} {req.path}")
        return response
    except Exception as exc:
        error_type = type(exc).__name__
        error_message = str(exc) if hasattr(exc, "status_code") else "Internal error"
        response = handle_exception(exc, service=SERVICE_NAME, request_id=request_id)
        return response
    finally:
        duration_ms = (time.perf_counter() - start_ts) * 1000
        log_request_outcome(
            service=SERVICE_NAME,
            event=event,
            context=context,
            status_code=int(response.get("statusCode", 500)),
            duration_ms=duration_ms,
            error_type=error_type,
            error_message=error_message,
        )

