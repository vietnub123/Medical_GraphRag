import math

import pytest
from pydantic import ValidationError

from medical_tools.models import CockcroftGaultInput
from medical_tools.renal import calculate_cockcroft_gault


def test_cockcroft_gault_male() -> None:
    data = CockcroftGaultInput(
        age_years=65,
        body_weight_kg=70,
        serum_creatinine_mg_dl=1.0,
        sex="male",
    )

    result = calculate_cockcroft_gault(data)

    assert result.tool_name == "cockcroft_gault"
    assert result.unit == "mL/min"
    assert result.value == pytest.approx(72.9166667)
    assert result.inputs["body_weight_kg"] == 70


def test_cockcroft_gault_female() -> None:
    data = CockcroftGaultInput(
        age_years=65,
        body_weight_kg=70,
        serum_creatinine_mg_dl=1.0,
        sex="female",
    )

    result = calculate_cockcroft_gault(data)

    assert result.value == pytest.approx(61.9791667)


def test_cockcroft_gault_uses_explicit_body_weight() -> None:
    data = CockcroftGaultInput(
        age_years=60,
        body_weight_kg=100,
        serum_creatinine_mg_dl=1.0,
        sex="male",
    )

    result = calculate_cockcroft_gault(data)

    expected = ((140 - 60) * 100) / 72

    assert result.value == pytest.approx(expected)


def test_cockcroft_gault_does_not_select_weight_type() -> None:
    data = CockcroftGaultInput(
        age_years=60,
        body_weight_kg=80,
        serum_creatinine_mg_dl=1.0,
        sex="male",
    )

    result = calculate_cockcroft_gault(data)

    assert result.inputs["body_weight_kg"] == 80
    assert result.value == pytest.approx((80 * 80) / 72)


@pytest.mark.parametrize(
    "field,value",
    [
        ("age_years", 0),
        ("age_years", -1),
        ("body_weight_kg", 0),
        ("body_weight_kg", -1),
        ("serum_creatinine_mg_dl", 0),
        ("serum_creatinine_mg_dl", -1),
    ],
)
def test_cockcroft_gault_rejects_non_positive_values(
    field: str,
    value: float,
) -> None:
    values = {
        "age_years": 65.0,
        "body_weight_kg": 70.0,
        "serum_creatinine_mg_dl": 1.0,
        "sex": "male",
    }

    values[field] = value

    with pytest.raises(ValidationError):
        CockcroftGaultInput(**values)


@pytest.mark.parametrize(
    "field",
    [
        "age_years",
        "body_weight_kg",
        "serum_creatinine_mg_dl",
    ],
)
@pytest.mark.parametrize(
    "value",
    [
        math.nan,
        math.inf,
        -math.inf,
    ],
)
def test_cockcroft_gault_rejects_non_finite_values(
    field: str,
    value: float,
) -> None:
    values = {
        "age_years": 65.0,
        "body_weight_kg": 70.0,
        "serum_creatinine_mg_dl": 1.0,
        "sex": "male",
    }

    values[field] = value

    with pytest.raises(ValidationError):
        CockcroftGaultInput(**values)


def test_cockcroft_gault_rejects_invalid_sex() -> None:
    with pytest.raises(ValidationError):
        CockcroftGaultInput(
            age_years=65,
            body_weight_kg=70,
            serum_creatinine_mg_dl=1.0,
            sex="unknown",
        )


def test_cockcroft_gault_requires_all_inputs() -> None:
    with pytest.raises(ValidationError):
        CockcroftGaultInput(
            age_years=65,
            body_weight_kg=70,
            sex="male",
        )


def test_cockcroft_gault_boundary_age_one() -> None:
    data = CockcroftGaultInput(
        age_years=1,
        body_weight_kg=10,
        serum_creatinine_mg_dl=1.0,
        sex="male",
    )

    result = calculate_cockcroft_gault(data)

    assert result.value == pytest.approx((139 * 10) / 72)


def test_cockcroft_gault_regression_case() -> None:
    data = CockcroftGaultInput(
        age_years=50,
        body_weight_kg=80,
        serum_creatinine_mg_dl=2.0,
        sex="male",
    )

    result = calculate_cockcroft_gault(data)

    expected = ((140 - 50) * 80) / (72 * 2)

    assert result.value == pytest.approx(expected)