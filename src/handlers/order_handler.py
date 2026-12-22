"""AWS Lambda handler for Order endpoints (AP-02, AP-03, AP-04, AP-07, AP-10, Order writes)."""

import os
import sys
import time
from typing import Any

_SRC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from services.order_service import (  # noqa: E402
    create_order,
    get_order_detail,
    get_order_items,
    get_orders_by_customer,
    get_orders_by_status,
    get_orders_by_status_and_date,
    update_order_status,
)
from utils.constants import (  # noqa: E402
    TABLE_NAME,
    ValidationError,
    dynamodb_client as default_client,
    table as default_table,
)
from utils.logger import get_request_id, log_request_outcome  # noqa: E402
from utils.request import parse_event, parse_limit  # noqa: E402
from utils.response import created_response, error_response, handle_exception, success_response  # noqa: E402

SERVICE_NAME = "ecommerce-order-api"


def _extract_order_route(path: str, path_params: dict[str, str]) -> tuple[str | None, str | None]:
    """Return (order_id, subresource) where subresource is None, 'items', or 'status'."""
    segments = [seg for seg in path.strip("/").split("/") if seg]
    oid = (
        path_params.get("order_id")
        or path_params.get("orderId")
        or path_params.get("id")
    )
    if len(segments) >= 3 and segments[0] == "orders" and segments[2] in ("items", "status"):
        return oid or segments[1], segments[2]
    if len(segments) == 2 and segments[0] == "orders":
        return oid or segments[1], None
    if oid:
        sub = segments[-1] if segments and segments[-1] in ("items", "status") else None
        return oid, sub
    return None, None


def lambda_handler(
    event: dict[str, Any],
    context: Any = None,
    table: Any = default_table,
    client: Any = default_client,
    table_name: str = TABLE_NAME,
) -> dict[str, Any]:
    """Lambda entrypoint for /orders routes."""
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

        order_id, subresource = _extract_order_route(req.path, req.path_params)

        if req.method == "POST" and req.path == "/orders":
            created = create_order(
                req.body,
                table=table,
                client=client,
                table_name=table_name,
            )
            response = created_response(created)
            return response

        if req.method == "GET":
            if order_id and subresource == "items":
                result = get_order_items(order_id, table=table)
                response = success_response(result)
                return response

            if order_id and subresource is None:
                result = get_order_detail(order_id, table=table)
                response = success_response(result)
                return response

            if req.path == "/orders":
                limit = parse_limit(req.query_params)
                next_token = req.query_params.get("next_token")
                status = req.query_params.get("status") or req.query_params.get("order_status")
                start_date = req.query_params.get("start_date") or req.query_params.get("startDate")
                end_date = req.query_params.get("end_date") or req.query_params.get("endDate")
                customer_id = req.query_params.get("customer_id") or req.query_params.get("customerId")

                if status:
                    if start_date and end_date:
                        result = get_orders_by_status_and_date(
                            order_status=status,
                            start_date=start_date,
                            end_date=end_date,
                            limit=limit,
                            next_token=next_token,
                            table=table,
                        )
                    elif start_date or end_date:
                        raise ValidationError(
                            "Both 'start_date' and 'end_date' are required when filtering by date range."
                        )
                    else:
                        result = get_orders_by_status(
                            order_status=status,
                            limit=limit,
                            next_token=next_token,
                            table=table,
                        )
                    response = success_response(result)
                    return response

                if customer_id:
                    result = get_orders_by_customer(
                        customer_id=customer_id,
                        limit=limit,
                        next_token=next_token,
                        table=table,
                    )
                    response = success_response(result)
                    return response

                raise ValidationError(
                    "Provide 'status' (with optional 'start_date'/'end_date') or 'customer_id' query parameter."
                )

        if req.method in ("PUT", "PATCH") and order_id and subresource in (None, "status"):
            updated = update_order_status(order_id, req.body, table=table)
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

