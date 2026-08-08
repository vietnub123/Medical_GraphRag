import math

import pytest

from medical_tools.bmi import calculate_bmi
from medical_tools.errors import UnsupportedInputError
from medical_tools.models import BMIInput
from pydantic import ValidationError

def test_bmi_normal_case() -> None:
    result = calculate_bmi(
        BMIInput(
            weight_kg=70.0,
            height_cm=175.0,
        )
    )

    assert result.tool_name == "bmi"
    assert result.unit == "kg/m^2"
    assert result.formula == "weight_kg / height_m^2"
    assert result.value == pytest.approx(22.8571428571)
    assert result.inputs == {
        "weight_kg": 70.0,
        "height_cm": 175.0,
    }


def test_bmi_integer_inputs() -> None:
    result = calculate_bmi(
        BMIInput(
            weight_kg=70,
            height_cm=175,
        )
    )

    assert result.value == pytest.approx(22.8571428571)


def test_bmi_small_positive_values() -> None:
    result = calculate_bmi(
        BMIInput(
            weight_kg=0.1,
            height_cm=1.0,
        )
    )

    assert result.value == pytest.approx(1000.0)


@pytest.mark.parametrize(
    ("weight_kg", "height_cm"),
    [
        (0.0, 175.0),
        (-1.0, 175.0),
        (70.0, 0.0),
        (70.0, -1.0),
    ],
)
def test_bmi_rejects_non_positive_inputs(
    weight_kg: float,
    height_cm: float,
) -> None:
    with pytest.raises(UnsupportedInputError):
        calculate_bmi(
            BMIInput(
                weight_kg=weight_kg,
                height_cm=height_cm,
            )
        )


@pytest.mark.parametrize(
    ("weight_kg", "height_cm"),
    [
        (math.nan, 175.0),
        (math.inf, 175.0),
        (-math.inf, 175.0),
        (70.0, math.nan),
        (70.0, math.inf),
        (70.0, -math.inf),
    ],
)
def test_bmi_rejects_non_finite_inputs(
    weight_kg: float,
    height_cm: float,
) -> None:
    with pytest.raises(UnsupportedInputError):
        calculate_bmi(
            BMIInput(
                weight_kg=weight_kg,
                height_cm=height_cm,
            )
        )


def test_bmi_rejects_invalid_types_at_model_boundary() -> None:
    with pytest.raises(ValidationError):
        BMIInput(
            weight_kg="70",  # type: ignore[arg-type]
            height_cm=175.0,
        )


def test_bmi_regression_170cm_65kg() -> None:
    result = calculate_bmi(
        BMIInput(
            weight_kg=65.0,
            height_cm=170.0,
        )
    )

    assert result.value == pytest.approx(22.49134948096886)