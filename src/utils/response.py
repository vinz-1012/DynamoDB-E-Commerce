"""API Gateway HTTP response builders and DynamoDB error mapping."""

import json
import logging
from typing import Any

from botocore.exceptions import ClientError

from utils.constants import ApiError
from utils.decimal_encoder import DecimalEncoder

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

DEFAULT_HEADERS: dict[str, str] = {
    "Content-Type": "application/json; charset=utf-8",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,Authorization",
    "Access-Control-Allow-Methods": "GET,POST,PUT,PATCH,OPTIONS",
}


def build_response(
    status_code: int,
    body: dict[str, Any] | list[Any],
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Build an API Gateway Lambda Proxy JSON response using DecimalEncoder."""
    merged_headers = dict(DEFAULT_HEADERS)
    if headers:
        merged_headers.update(headers)
    return {
        "statusCode": status_code,
        "headers": merged_headers,
        "body": json.dumps(body, cls=DecimalEncoder, ensure_ascii=False),
    }


def success_response(data: Any, status_code: int = 200) -> dict[str, Any]:
    """Return a 200 OK JSON response."""
    return build_response(status_code, {"success": True, "data": data})


def created_response(data: Any) -> dict[str, Any]:
    """Return a 201 Created JSON response."""
    return build_response(201, {"success": True, "data": data})


def error_response(
    status_code: int,
    message: str,
    details: Any = None,
) -> dict[str, Any]:
    """Return a standardized error JSON response."""
    payload: dict[str, Any] = {
        "success": False,
        "error": {
            "message": message,
        },
    }
    if details is not None:
        payload["error"]["details"] = details
    return build_response(status_code, payload)


def handle_exception(exc: Exception) -> dict[str, Any]:
    """Map application and AWS ClientError exceptions to HTTP responses."""
    if isinstance(exc, ApiError):
        return error_response(exc.status_code, exc.message, exc.details)

    if isinstance(exc, ClientError):
        err = exc.response.get("Error", {})
        code = err.get("Code", "UnknownClientError")
        msg = err.get("Message", "AWS service error")
        logger.error("DynamoDB ClientError: code=%s message=%s", code, msg)

        if code == "ConditionalCheckFailedException":
            return error_response(409, "Resource conflict or condition check failed.")
        if code == "TransactionCanceledException":
            reasons = exc.response.get("CancellationReasons")
            return error_response(
                409,
                "Order transaction could not be completed (resource missing or insufficient stock).",
                details=reasons,
            )
        if code == "ValidationException":
            return error_response(400, "Invalid DynamoDB request parameters.")
        if code in ("ProvisionedThroughputExceededException", "ThrottlingException"):
            return error_response(503, "Service temporarily throttled. Please retry.")
        return error_response(500, "Internal database error.")

    logger.exception("Unhandled exception in Lambda handler")
    return error_response(500, "Internal server error.")

