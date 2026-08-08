import math

from medical_tools.errors import CalculationError
from medical_tools.models import CockcroftGaultInput, MedicalToolResult


def calculate_cockcroft_gault(
    data: CockcroftGaultInput,
) -> MedicalToolResult:
    """Calculate creatinine clearance using Cockcroft-Gault.

    The caller is responsible for selecting the body weight supplied in
    ``data.body_weight_kg``. This function does not automatically choose
    actual, ideal, or adjusted body weight.
    """
    try:
        base_crcl = (
            (140.0 - data.age_years)
            * data.body_weight_kg
            / (72.0 * data.serum_creatinine_mg_dl)
        )

        value = base_crcl if data.sex == "male" else base_crcl * 0.85

        if not math.isfinite(value):
            raise CalculationError(
                "Cockcroft-Gault calculation produced a non-finite result."
            )

        return MedicalToolResult(
            tool_name="cockcroft_gault",
            value=value,
            unit="mL/min",
            formula=(
                "((140 - age_years) * body_weight_kg) / "
                "(72 * serum_creatinine_mg_dl)"
                " * 0.85 for female"
            ),
            inputs=data.model_dump(),
        )

    except CalculationError:
        raise
    except (ArithmeticError, ValueError) as exc:
        raise CalculationError(
            "Cockcroft-Gault calculation failed."
        ) from exc