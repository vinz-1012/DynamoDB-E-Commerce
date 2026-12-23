"""Structured JSON logging helper for AWS Lambda and CloudWatch Logs."""

import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any

_logger = logging.getLogger("ecommerce.api")
if not _logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(message)s"))
    _logger.addHandler(_handler)
_logger.setLevel(logging.INFO)
_logger.propagate = False


def get_request_id(event: dict[str, Any] | None, context: Any = None) -> str:
    """Extract AWS Lambda request ID from context or API Gateway event."""
    if context is not None:
        req_id = getattr(context, "aws_request_id", None)
        if req_id:
            return str(req_id)
    if isinstance(event, dict):
        req_ctx = event.get("requestContext") or {}
        if isinstance(req_ctx, dict) and req_ctx.get("requestId"):
            return str(req_ctx["requestId"])
    return "local"


def _extract_method_path(event: dict[str, Any] | None) -> tuple[str, str]:
    if not isinstance(event, dict):
        return "UNKNOWN", "/"
    req_ctx = event.get("requestContext") or {}
    http_ctx = req_ctx.get("http") if isinstance(req_ctx, dict) else {}
    method = (
        (http_ctx.get("method") if isinstance(http_ctx, dict) else None)
        or event.get("httpMethod")
        or "UNKNOWN"
    )
    path = (
        event.get("rawPath")
        or (http_ctx.get("path") if isinstance(http_ctx, dict) else None)
        or event.get("path")
        or "/"
    )
    return str(method).upper(), str(path)


def emit_json_log(
    level: str,
    service: str,
    message: str,
    **fields: Any,
) -> str:
    """Emit a single-line structured JSON log record without PII or secrets."""
    record: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "level": level.upper(),
        "service": service,
        "message": message,
    }
    for key, val in fields.items():
        if val is not None:
            record[key] = val

    line = json.dumps(record, ensure_ascii=False, separators=(",", ":"))
    log_level = getattr(logging, level.upper(), logging.INFO)
    _logger.log(log_level, line)
    return line


def log_request_outcome(
    service: str,
    event: dict[str, Any] | None,
    context: Any,
    status_code: int,
    duration_ms: float,
    error_type: str | None = None,
    error_message: str | None = None,
) -> str:
    """Log the outcome of a Lambda HTTP invocation as structured JSON."""
    method, path = _extract_method_path(event)
    request_id = get_request_id(event, context)

    if status_code >= 500:
        level = "ERROR"
    elif status_code >= 400:
        level = "WARNING"
    else:
        level = "INFO"

    return emit_json_log(
        level=level,
        service=service,
        message="request_completed",
        request_id=request_id,
        method=method,
        path=path,
        status_code=status_code,
        duration_ms=round(duration_ms, 2),
        error_type=error_type,
        error_message=error_message,
    )

