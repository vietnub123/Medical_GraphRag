import json
from pathlib import Path


GROUND_TRUTH_PATH = (
    Path(__file__).resolve().parents[2]
    / "evaluation"
    / "medical_tools"
    / "ground_truth.json"
)


def test_ground_truth_file_exists() -> None:
    assert GROUND_TRUTH_PATH.is_file()


def test_ground_truth_is_valid_json() -> None:
    with GROUND_TRUTH_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert isinstance(data, dict)
    assert data["dataset_name"] == "medical_tools_ground_truth"
    assert isinstance(data["cases"], list)
    assert len(data["cases"]) > 0


def test_ground_truth_case_schema() -> None:
    with GROUND_TRUTH_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    for case in data["cases"]:
        assert isinstance(case["id"], str)
        assert isinstance(case["tool"], str)
        assert isinstance(case["inputs"], dict)
        assert isinstance(case["expected"], dict)
        assert "value" in case["expected"]
        assert "unit" in case["expected"]
        assert isinstance(case["tolerance"], (int, float))
        assert case["tolerance"] >= 0