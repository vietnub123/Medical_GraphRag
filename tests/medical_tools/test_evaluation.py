import pytest

from evaluation.medical_tools.evaluate import (
    load_ground_truth,
    percentile,
)


def test_load_ground_truth() -> None:
    dataset = load_ground_truth()

    assert dataset["dataset_name"] == "medical_tools_ground_truth"
    assert isinstance(dataset["cases"], list)


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([1.0], 1.0),
        ([1.0, 2.0, 3.0], 2.9),
        ([1.0, 2.0, 3.0, 4.0], 3.85),
    ],
)
def test_percentile(values: list[float], expected: float) -> None:
    assert percentile(values, 95.0) == pytest.approx(expected)


def test_percentile_empty() -> None:
    assert percentile([], 95.0) == 0.0