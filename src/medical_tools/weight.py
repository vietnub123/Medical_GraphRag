from __future__ import annotations

import math

from .errors import CalculationError, UnsupportedInputError
from .models import (
    AdjustedBodyWeightInput,
    IBWInput,
    MedicalToolResult,
)
from .validation import require_positive


IBW_FORMULA_MALE = "50 + 2.3 * (height_in - 60)"
IBW_FORMULA_FEMALE = "45.5 + 2.3 * (height_in - 60)"
IBW_UNIT = "kg"

ADJUSTED_BODY_WEIGHT_FORMULA = (
    "ideal_body_weight_kg + correction_factor "
    "* (actual_body_weight_kg - ideal_body_weight_kg)"
)
ADJUSTED_BODY_WEIGHT_UNIT = "kg"


def _require_supported_sex(sex: str) -> str:
    """Validate the sex value required by the Devine formula."""
    if sex not in {"male", "female"}:
        raise UnsupportedInputError(
            "sex must be exactly 'male' or 'female'."
        )

    return sex


def calculate_ibw(data: IBWInput) -> MedicalToolResult:
    """Calculate ideal body weight using the Devine formula."""
    height_cm = require_positive(data.height_cm, "height_cm")
    sex = _require_supported_sex(data.sex)

    height_in = height_cm / 2.54

    if sex == "male":
        value = 50.0 + 2.3 * (height_in - 60.0)
        formula = IBW_FORMULA_MALE
    else:
        value = 45.5 + 2.3 * (height_in - 60.0)
        formula = IBW_FORMULA_FEMALE

    if not math.isfinite(value):
        raise CalculationError(
            "IBW calculation produced a non-finite result."
        )

    return MedicalToolResult(
        tool_name="ibw",
        value=value,
        unit=IBW_UNIT,
        formula=formula,
        inputs={
            "height_cm": height_cm,
            "sex": sex,
        },
    )


def calculate_adjusted_body_weight(
    data: AdjustedBodyWeightInput,
) -> MedicalToolResult:
    """Calculate adjusted body weight using an explicit correction factor."""
    actual_body_weight_kg = require_positive(
        data.actual_body_weight_kg,
        "actual_body_weight_kg",
    )
    ideal_body_weight_kg = require_positive(
        data.ideal_body_weight_kg,
        "ideal_body_weight_kg",
    )
    correction_factor = require_positive(
        data.correction_factor,
        "correction_factor",
    )

    try:
        value = ideal_body_weight_kg + correction_factor * (
            actual_body_weight_kg - ideal_body_weight_kg
        )
    except (ArithmeticError, OverflowError) as exc:
        raise CalculationError(
            "Adjusted body weight calculation failed."
        ) from exc

    if not math.isfinite(value):
        raise CalculationError(
            "Adjusted body weight calculation produced a non-finite result."
        )

    return MedicalToolResult(
        tool_name="adjusted_body_weight",
        value=value,
        unit=ADJUSTED_BODY_WEIGHT_UNIT,
        formula=ADJUSTED_BODY_WEIGHT_FORMULA,
        inputs={
            "actual_body_weight_kg": actual_body_weight_kg,
            "ideal_body_weight_kg": ideal_body_weight_kg,
            "correction_factor": correction_factor,
        },
    )