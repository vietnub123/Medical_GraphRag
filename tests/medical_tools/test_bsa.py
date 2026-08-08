import math

import pytest
from pydantic import ValidationError

from medical_tools.bsa import calculate_bsa
from medical_tools.errors import UnsupportedInputError
from medical_tools.models import BSAInput


def test_bsa_mosteller_normal_case() -> None:
    result = calculate_bsa(
        BSAInput(
            weight_kg=70.0,
            height_cm=175.0,
        )
    )

    expected = math.sqrt((175.0 * 70.0) / 3600.0)

    assert result.tool_name == "bsa"
    assert result.value == pytest.approx(expected)
    assert result.unit == "m^2"
    assert result.formula == "sqrt((height_cm * weight_kg) / 3600)"
    assert result.inputs == {
        "height_cm": 175.0,
        "weight_kg": 70.0,
    }


def test_bsa_integer_inputs() -> None:
    result = calculate_bsa(
        BSAInput(
            weight_kg=70,
            height_cm=175,
        )
    )

    expected = math.sqrt((175 * 70) / 3600)

    assert result.value == pytest.approx(expected)


def test_bsa_small_positive_values() -> None:
    result = calculate_bsa(
        BSAInput(
            weight_kg=0.1,
            height_cm=1.0,
        )
    )

    expected = math.sqrt((1.0 * 0.1) / 3600.0)

    assert result.value == pytest.approx(expected)


@pytest.mark.parametrize(
    ("weight_kg", "height_cm"),
    [
        (0.0, 175.0),
        (-1.0, 175.0),
        (70.0, 0.0),
        (70.0, -1.0),
    ],
)
def test_bsa_rejects_non_positive_inputs(
    weight_kg: float,
    height_cm: float,
) -> None:
    with pytest.raises(UnsupportedInputError):
        calculate_bsa(
            BSAInput(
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
def test_bsa_rejects_non_finite_inputs(
    weight_kg: float,
    height_cm: float,
) -> None:
    with pytest.raises(UnsupportedInputError):
        calculate_bsa(
            BSAInput(
                weight_kg=weight_kg,
                height_cm=height_cm,
            )
        )


def test_bsa_rejects_invalid_types_at_model_boundary() -> None:
    with pytest.raises(ValidationError):
        BSAInput(
            weight_kg="70",  # type: ignore[arg-type]
            height_cm=175.0,
        )


def test_bsa_regression_65kg_170cm() -> None:
    result = calculate_bsa(
        BSAInput(
            weight_kg=65.0,
            height_cm=170.0,
        )
    )

    expected = math.sqrt((170.0 * 65.0) / 3600.0)

    assert result.value == pytest.approx(expected)