from __future__ import annotations

from .errors import CalculationError
from .models import BMIInput, MedicalToolResult
from .validation import require_positive


BMI_FORMULA = "weight_kg / height_m^2"
BMI_UNIT = "kg/m^2"


def calculate_bmi(data: BMIInput) -> MedicalToolResult:
    """Calculate BMI from body weight and height."""
    weight_kg = require_positive(data.weight_kg, "weight_kg")
    height_cm = require_positive(data.height_cm, "height_cm")

    height_m = height_cm / 100.0
    if height_m <= 0:
        raise CalculationError(
            "Height must produce a positive value in meters."
        )

    try:
        value = weight_kg / (height_m**2)
    except (ArithmeticError, OverflowError) as exc:
        raise CalculationError(
            "BMI calculation failed."
        ) from exc

    return MedicalToolResult(
        tool_name="bmi",
        value=value,
        unit=BMI_UNIT,
        formula=BMI_FORMULA,
        inputs={
            "weight_kg": weight_kg,
            "height_cm": height_cm,
        },
    )