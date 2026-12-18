"""AWS Lambda handler for Product endpoints (AP-05, AP-06, AP-09, Product writes)."""

import os
import sys
from typing import Any

_SRC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from services.product_service import (  # noqa: E402
    create_product,
    get_latest_products,
    get_product_by_id,
    get_products_by_category,
    update_product,
)
from utils.constants import table as default_table  # noqa: E402
from utils.request import parse_event, parse_limit  # noqa: E402
from utils.response import created_response, error_response, handle_exception, success_response  # noqa: E402


def _extract_product_id(path: str, path_params: dict[str, str]) -> str | None:
    pid = (
        path_params.get("product_id")
        or path_params.get("productId")
        or path_params.get("id")
    )
    if pid:
        return pid
    segments = [seg for seg in path.strip("/").split("/") if seg]
    if len(segments) == 2 and segments[0] == "products":
        return segments[1]
    return None


def lambda_handler(
    event: dict[str, Any],
    context: Any = None,
    table: Any = default_table,
) -> dict[str, Any]:
    """Lambda entrypoint for /products routes."""
    try:
        req = parse_event(event)
        if req.method == "OPTIONS":
            return success_response({})

        product_id = _extract_product_id(req.path, req.path_params)

        if req.method == "POST" and req.path == "/products":
            created = create_product(req.body, table=table)
            return created_response(created)

        if req.method == "GET":
            if product_id:
                product = get_product_by_id(product_id, table=table)
                return success_response(product)

            if req.path == "/products":
                limit = parse_limit(req.query_params)
                next_token = req.query_params.get("next_token")
                category_id = (
                    req.query_params.get("category_id")
                    or req.query_params.get("categoryId")
                )
                if category_id:
                    result = get_products_by_category(
                        category_id=category_id,
                        limit=limit,
                        next_token=next_token,
                        table=table,
                    )
                else:
                    result = get_latest_products(
                        limit=limit,
                        next_token=next_token,
                        table=table,
                    )
                return success_response(result)

        if req.method in ("PUT", "PATCH") and product_id:
            updated = update_product(product_id, req.body, table=table)
            return success_response(updated)

        return error_response(404, f"Route not found: {req.method} {req.path}")
    except Exception as exc:
        return handle_exception(exc)

