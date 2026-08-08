import pytest
from pydantic import ValidationError

from medical_tools.models import (
    AdjustedBodyWeightInput,
    BMIInput,
    BSAInput,
    CockcroftGaultInput,
    IBWInput,
)


def test_bmi_input_accepts_valid_types() -> None:
    result = BMIInput(
        weight_kg=70.0,
        height_cm=175.0,
    )

    assert result.weight_kg == 70.0
    assert result.height_cm == 175.0


def test_bmi_input_rejects_string_number() -> None:
    with pytest.raises(ValidationError):
        BMIInput(
            weight_kg="70",  # type: ignore[arg-type]
            height_cm=175.0,
        )


def test_bmi_input_rejects_missing_height() -> None:
    with pytest.raises(ValidationError):
        BMIInput(weight_kg=70.0)


def test_bmi_input_rejects_extra_field() -> None:
    with pytest.raises(ValidationError):
        BMIInput(
            weight_kg=70.0,
            height_cm=175.0,
            age_years=40.0,
        )


def test_bsa_input_accepts_valid_types() -> None:
    result = BSAInput(
        weight_kg=70.0,
        height_cm=175.0,
    )

    assert result.weight_kg == 70.0
    assert result.height_cm == 175.0


def test_ibw_input_accepts_valid_types() -> None:
    result = IBWInput(
        height_cm=175.0,
        sex="male",
    )

    assert result.height_cm == 175.0
    assert result.sex == "male"


def test_adjusted_body_weight_input_accepts_valid_types() -> None:
    result = AdjustedBodyWeightInput(
        actual_body_weight_kg=100.0,
        ideal_body_weight_kg=70.0,
        correction_factor=0.4,
    )

    assert result.actual_body_weight_kg == 100.0
    assert result.ideal_body_weight_kg == 70.0
    assert result.correction_factor == 0.4


def test_cockcroft_gault_input_accepts_valid_types() -> None:
    result = CockcroftGaultInput(
        age_years=65.0,
        sex="male",
        serum_creatinine_mg_dl=1.2,
        body_weight_kg=70.0,
    )

    assert result.age_years == 65.0
    assert result.sex == "male"
    assert result.serum_creatinine_mg_dl == 1.2
    assert result.body_weight_kg == 70.0