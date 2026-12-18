"""Decimal JSON encoder and numeric conversion helpers for DynamoDB."""

import json
from decimal import Decimal, InvalidOperation
from typing import Any


class DecimalEncoder(json.JSONEncoder):
    """JSON encoder that serializes DynamoDB Decimal values into int or float."""

    def default(self, obj: Any) -> Any:
        if isinstance(obj, Decimal):
            if obj % 1 == 0:
                return int(obj)
            return float(obj)
        return super().default(obj)


def to_decimal(value: Any, field_name: str = "value") -> Decimal:
    """Convert a numeric or string value into Decimal without float precision issues."""
    if isinstance(value, bool) or value is None:
        raise ValueError(f"'{field_name}' must be a valid number.")
    try:
        dec = Decimal(str(value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"'{field_name}' must be a valid number.") from exc
    if not dec.is_finite():
        raise ValueError(f"'{field_name}' must be a finite number.")
    return dec

