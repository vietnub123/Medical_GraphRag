from __future__ import annotations

import math
from typing import Any

from .errors import MissingInputError, UnsupportedInputError


def require_input(
    inputs: dict[str, Any],
    name: str,
) -> Any:
    """Return a required input or raise MissingInputError."""
    if name not in inputs or inputs[name] is None:
        raise MissingInputError(
            f"Required input '{name}' is missing."
        )

    return inputs[name]


def _require_numeric(
    value: Any,
    name: str,
) -> float:
    """Validate that a value is a finite numeric value."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise UnsupportedInputError(
            f"Input '{name}' must be a numeric value."
        )

    numeric_value = float(value)

    if not math.isfinite(numeric_value):
        raise UnsupportedInputError(
            f"Input '{name}' must be finite."
        )

    return numeric_value


def require_positive(
    value: Any,
    name: str,
) -> float:
    """Validate and return a strictly positive numeric value."""
    numeric_value = _require_numeric(value, name)

    if numeric_value <= 0:
        raise UnsupportedInputError(
            f"Input '{name}' must be greater than zero."
        )

    return numeric_value


def require_non_negative(
    value: Any,
    name: str,
) -> float:
    """Validate and return a non-negative numeric value."""
    numeric_value = _require_numeric(value, name)

    if numeric_value < 0:
        raise UnsupportedInputError(
            f"Input '{name}' must be greater than or equal to zero."
        )

    return numeric_value