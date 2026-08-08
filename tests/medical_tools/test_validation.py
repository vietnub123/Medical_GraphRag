import math

import pytest

from medical_tools.errors import (
    MissingInputError,
    UnsupportedInputError,
)
from medical_tools.validation import (
    require_input,
    require_non_negative,
    require_positive,
)


def test_require_input_returns_existing_value() -> None:
    inputs = {"weight_kg": 70.0}

    assert require_input(inputs, "weight_kg") == 70.0


def test_require_input_rejects_missing_key() -> None:
    with pytest.raises(MissingInputError):
        require_input({}, "weight_kg")


def test_require_input_rejects_none() -> None:
    with pytest.raises(MissingInputError):
        require_input({"weight_kg": None}, "weight_kg")


@pytest.mark.parametrize(
    "value",
    ["70", True, False, object(), None],
)
def test_require_positive_rejects_invalid_types(
    value: object,
) -> None:
    with pytest.raises(UnsupportedInputError):
        require_positive(value, "weight_kg")


@pytest.mark.parametrize(
    "value",
    [0, -1, -0.001],
)
def test_require_positive_rejects_non_positive_values(
    value: float,
) -> None:
    with pytest.raises(UnsupportedInputError):
        require_positive(value, "weight_kg")


@pytest.mark.parametrize(
    "value",
    [math.nan, math.inf, -math.inf],
)
def test_require_positive_rejects_non_finite_values(
    value: float,
) -> None:
    with pytest.raises(UnsupportedInputError):
        require_positive(value, "weight_kg")


@pytest.mark.parametrize(
    "value",
    [1, 70, 70.5],
)
def test_require_positive_accepts_positive_values(
    value: float,
) -> None:
    assert require_positive(value, "weight_kg") == float(value)


@pytest.mark.parametrize(
    "value",
    [0, 1, 70.5],
)
def test_require_non_negative_accepts_zero_and_positive_values(
    value: float,
) -> None:
    assert require_non_negative(value, "value") == float(value)


@pytest.mark.parametrize(
    "value",
    [-1, -0.001],
)
def test_require_non_negative_rejects_negative_values(
    value: float,
) -> None:
    with pytest.raises(UnsupportedInputError):
        require_non_negative(value, "value")