from __future__ import annotations

from typing import Any
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
import math

from pydantic import field_validator

class StrictInputModel(BaseModel):
    """Base model for deterministic medical tool inputs."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )


class MedicalToolResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tool_name: str
    value: float
    unit: str
    formula: str
    inputs: dict[str, object]


class BMIInput(StrictInputModel):
    """Inputs for BMI calculation."""

    weight_kg: float
    height_cm: float


class BSAInput(StrictInputModel):
    """Inputs for Mosteller BSA calculation."""

    weight_kg: float
    height_cm: float


class IBWInput(StrictInputModel):
    """Inputs for Devine ideal body weight calculation."""

    height_cm: float
    sex: str


class AdjustedBodyWeightInput(StrictInputModel):
    """Inputs for adjusted body weight calculation."""

    actual_body_weight_kg: float
    ideal_body_weight_kg: float
    correction_factor: float


class CockcroftGaultInput(BaseModel):
    """Validated inputs for the Cockcroft-Gault equation."""

    model_config = ConfigDict(extra="forbid")

    age_years: float = Field(gt=0)
    body_weight_kg: float = Field(gt=0)
    serum_creatinine_mg_dl: float = Field(gt=0)
    sex: Literal["male", "female"]

    @field_validator(
        "age_years",
        "body_weight_kg",
        "serum_creatinine_mg_dl",
    )
    @classmethod
    def validate_finite(cls, value: float) -> float:
        """Reject NaN and infinite numeric values."""
        if not math.isfinite(value):
            raise ValueError("Value must be finite.")
        return value