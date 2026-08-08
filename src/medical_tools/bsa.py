from __future__ import annotations

import math

from .errors import CalculationError
from .models import BSAInput, MedicalToolResult
from .validation import require_positive


BSA_FORMULA = "sqrt((height_cm * weight_kg) / 3600)"
BSA_UNIT = "m^2"


def calculate_bsa(data: BSAInput) -> MedicalToolResult:
    """Calculate body surface area using the Mosteller formula."""
    weight_kg = require_positive(data.weight_kg, "weight_kg")
    height_cm = require_positive(data.height_cm, "height_cm")

    numerator = height_cm * weight_kg

    
    try:
        value = math.sqrt(numerator / 3600.0)
    except (ArithmeticError, OverflowError, ValueError) as exc:
        raise CalculationError(
            "BSA calculation failed."
        ) from exc

    if not math.isfinite(value):
        raise CalculationError(
            "BSA calculation produced a non-finite result."
        )

    return MedicalToolResult(
        tool_name="bsa",
        value=value,
        unit=BSA_UNIT,
        formula=BSA_FORMULA,
        inputs={
            "height_cm": height_cm,
            "weight_kg": weight_kg,
        },
    )