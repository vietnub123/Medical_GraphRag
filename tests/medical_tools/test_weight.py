import math

import pytest
from pydantic import ValidationError

from medical_tools.errors import UnsupportedInputError
from medical_tools.models import AdjustedBodyWeightInput, IBWInput
from medical_tools.weight import (
    calculate_adjusted_body_weight,
    calculate_ibw,
)


def test_ibw_devine_male_at_5ft() -> None:
    result = calculate_ibw(
        IBWInput(
            height_cm=152.4,
            sex="male",
        )
    )

    assert result.tool_name == "ibw"
    assert result.unit == "kg"
    assert result.formula == "50 + 2.3 * (height_in - 60)"
    assert result.value == pytest.approx(50.0)


def test_ibw_devine_female_at_5ft() -> None:
    result = calculate_ibw(
        IBWInput(
            height_cm=152.4,
            sex="female",
        )
    )

    assert result.tool_name == "ibw"
    assert result.unit == "kg"
    assert result.formula == "45.5 + 2.3 * (height_in - 60)"
    assert result.value == pytest.approx(45.5)


def test_ibw_devine_male_175cm() -> None:
    height_in = 175.0 / 2.54
    expected = 50.0 + 2.3 * (height_in - 60.0)

    result = calculate_ibw(
        IBWInput(
            height_cm=175.0,
            sex="male",
        )
    )

    assert result.value == pytest.approx(expected)


def test_ibw_devine_female_175cm() -> None:
    height_in = 175.0 / 2.54
    expected = 45.5 + 2.3 * (height_in - 60.0)

    result = calculate_ibw(
        IBWInput(
            height_cm=175.0,
            sex="female",
        )
    )

    assert result.value == pytest.approx(expected)


@pytest.mark.parametrize(
    "sex",
    [
        "",
        "Male",
        "Female",
        "unknown",
        "other",
    ],
)
def test_ibw_rejects_unsupported_sex(sex: str) -> None:
    with pytest.raises(UnsupportedInputError):
        calculate_ibw(
            IBWInput(
                height_cm=175.0,
                sex=sex,
            )
        )


@pytest.mark.parametrize(
    "height_cm",
    [
        0.0,
        -1.0,
        math.nan,
        math.inf,
        -math.inf,
    ],
)
def test_ibw_rejects_invalid_height(height_cm: float) -> None:
    with pytest.raises(UnsupportedInputError):
        calculate_ibw(
            IBWInput(
                height_cm=height_cm,
                sex="male",
            )
        )


def test_ibw_rejects_invalid_sex_type() -> None:
    with pytest.raises(ValidationError):
        IBWInput(
            height_cm=175.0,
            sex=123,  # type: ignore[arg-type]
        )


def test_ibw_regression_male_180cm() -> None:
    height_in = 180.0 / 2.54
    expected = 50.0 + 2.3 * (height_in - 60.0)

    result = calculate_ibw(
        IBWInput(
            height_cm=180.0,
            sex="male",
        )
    )

    assert result.value == pytest.approx(expected)


def test_adjusted_body_weight_with_explicit_factor() -> None:
    result = calculate_adjusted_body_weight(
        AdjustedBodyWeightInput(
            actual_body_weight_kg=100.0,
            ideal_body_weight_kg=70.0,
            correction_factor=0.4,
        )
    )

    expected = 70.0 + 0.4 * (100.0 - 70.0)

    assert result.tool_name == "adjusted_body_weight"
    assert result.unit == "kg"
    assert result.formula == (
        "ideal_body_weight_kg + correction_factor "
        "* (actual_body_weight_kg - ideal_body_weight_kg)"
    )
    assert result.value == pytest.approx(expected)


def test_adjusted_body_weight_factor_one_returns_actual_weight() -> None:
    result = calculate_adjusted_body_weight(
        AdjustedBodyWeightInput(
            actual_body_weight_kg=100.0,
            ideal_body_weight_kg=70.0,
            correction_factor=1.0,
        )
    )

    assert result.value == pytest.approx(100.0)


def test_adjusted_body_weight_equal_weights() -> None:
    result = calculate_adjusted_body_weight(
        AdjustedBodyWeightInput(
            actual_body_weight_kg=70.0,
            ideal_body_weight_kg=70.0,
            correction_factor=0.4,
        )
    )

    assert result.value == pytest.approx(70.0)


@pytest.mark.parametrize(
    (
        "actual_body_weight_kg",
        "ideal_body_weight_kg",
        "correction_factor",
    ),
    [
        (0.0, 70.0, 0.4),
        (-1.0, 70.0, 0.4),
        (100.0, 0.0, 0.4),
        (100.0, -1.0, 0.4),
        (100.0, 70.0, 0.0),
        (100.0, 70.0, -0.4),
        (math.nan, 70.0, 0.4),
        (100.0, math.nan, 0.4),
        (100.0, 70.0, math.nan),
        (math.inf, 70.0, 0.4),
        (100.0, math.inf, 0.4),
        (100.0, 70.0, math.inf),
    ],
)
def test_adjusted_body_weight_rejects_invalid_inputs(
    actual_body_weight_kg: float,
    ideal_body_weight_kg: float,
    correction_factor: float,
) -> None:
    with pytest.raises(UnsupportedInputError):
        calculate_adjusted_body_weight(
            AdjustedBodyWeightInput(
                actual_body_weight_kg=actual_body_weight_kg,
                ideal_body_weight_kg=ideal_body_weight_kg,
                correction_factor=correction_factor,
            )
        )


def test_adjusted_body_weight_requires_correction_factor() -> None:
    with pytest.raises(ValidationError):
        AdjustedBodyWeightInput(
            actual_body_weight_kg=100.0,
            ideal_body_weight_kg=70.0,
        )


def test_adjusted_body_weight_rejects_invalid_types() -> None:
    with pytest.raises(ValidationError):
        AdjustedBodyWeightInput(
            actual_body_weight_kg="100",  # type: ignore[arg-type]
            ideal_body_weight_kg=70.0,
            correction_factor=0.4,
        )


def test_adjusted_body_weight_regression() -> None:
    result = calculate_adjusted_body_weight(
        AdjustedBodyWeightInput(
            actual_body_weight_kg=120.0,
            ideal_body_weight_kg=75.0,
            correction_factor=0.4,
        )
    )

    assert result.value == pytest.approx(93.0)