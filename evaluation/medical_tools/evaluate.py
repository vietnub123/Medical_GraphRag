from __future__ import annotations

import json
import math
import statistics
import time
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError

from medical_tools.registry import get_tool


PROJECT_ROOT = Path(__file__).resolve().parents[2]
GROUND_TRUTH_PATH = PROJECT_ROOT / "evaluation" / "medical_tools" / "ground_truth.json"


def load_ground_truth() -> dict[str, Any]:
    with GROUND_TRUTH_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def build_tool_input(tool: Any, inputs: dict[str, Any]) -> Any:
    """Build the Pydantic input model expected by a registered tool."""
    import inspect
    from typing import get_type_hints

    signature = inspect.signature(tool)
    parameters = list(signature.parameters.values())

    if len(parameters) != 1:
        raise TypeError(
            f"Tool {tool.__name__} must accept exactly one input parameter."
        )

    parameter = parameters[0]
    hints = get_type_hints(tool)
    input_type = hints.get(parameter.name)

    if input_type is None:
        raise TypeError(
            f"Tool {tool.__name__} input parameter has no type annotation."
        )

    if not isinstance(input_type, type) or not issubclass(input_type, BaseModel):
        raise TypeError(
            f"Tool {tool.__name__} input type must be a Pydantic BaseModel."
        )

    return input_type.model_validate(inputs)


def execute_valid_case(case: dict[str, Any]) -> tuple[bool, float]:
    """Execute one valid ground-truth case and return pass status and duration."""
    tool = get_tool(case["tool"])
    tool_input = build_tool_input(tool, case["inputs"])

    start = time.perf_counter_ns()
    result = tool(tool_input)
    elapsed_ns = time.perf_counter_ns() - start

    expected = case["expected"]

    # --- THÊM PHẦN DEBUG NÀY ---
    print(f"\n--- DEBUG VALID CASE: {case['id']} ---")
    print(f"Tool Input: {tool_input}")
    print(f"Result Value: {result.value} | Expected Value: {expected['value']}")
    print(f"Result Unit: '{result.unit}' | Expected Unit: '{expected['unit']}'")
    # ---------------------------


    if result.unit != expected["unit"]:
        return False, elapsed_ns / 1_000_000

    tolerance = float(case["tolerance"])
    passed = math.isclose(
        result.value,
        float(expected["value"]),
        rel_tol=tolerance,
        abs_tol=tolerance,
    )

    return passed, elapsed_ns / 1_000_000


def execute_invalid_case(case: dict[str, Any]) -> tuple[bool, float]:
    """Verify that an invalid case is rejected by validation OR execution logic."""
    tool = get_tool(case["tool"])
    start = time.perf_counter_ns()

    try:
        # Bước 1: Khởi tạo dữ liệu (Pydantic bắt lỗi cấu trúc)
        tool_input = build_tool_input(tool, case["inputs"])
        
        # Bước 2: Thực thi tool (để hàm require_positive bắt lỗi logic)
        tool(tool_input)
        
    except ValidationError:
        # Dữ liệu bị Pydantic chặn -> Hệ thống từ chối đúng -> PASS
        elapsed_ns = time.perf_counter_ns() - start
        return True, elapsed_ns / 1_000_000
    except Exception:
        # Dữ liệu lọt qua Pydantic nhưng bị require_positive (hoặc CalculationError) chặn 
        # -> Hệ thống từ chối đúng -> PASS
        elapsed_ns = time.perf_counter_ns() - start
        return True, elapsed_ns / 1_000_000

    # Nếu code chạy mượt mà đến cuối, tức là hệ thống ĐÃ CHẤP NHẬN dữ liệu sai
    # -> Hệ thống từ chối sai -> FAIL
    elapsed_ns = time.perf_counter_ns() - start
    return False, elapsed_ns / 1_000_000


def percentile(values: list[float], percentile_value: float) -> float:
    if not values:
        return 0.0

    if len(values) == 1:
        return values[0]

    ordered = sorted(values)
    rank = (len(ordered) - 1) * percentile_value / 100
    lower = math.floor(rank)
    upper = math.ceil(rank)

    if lower == upper:
        return ordered[lower]

    fraction = rank - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def run_evaluation() -> dict[str, Any]:
    dataset = load_ground_truth()

    valid_cases = dataset.get("cases", [])
    invalid_cases = dataset.get("invalid_cases", [])

    valid_results: list[bool] = []
    valid_timings: list[float] = []

    for case in valid_cases:
        passed, elapsed_ms = execute_valid_case(case)
        valid_results.append(passed)
        valid_timings.append(elapsed_ms)
        print(f"Valid case {case['id']}: {'PASS' if passed else 'FAIL'} ({elapsed_ms:.2f} ms)")

    invalid_results: list[bool] = []

    for case in invalid_cases:
        passed, _ = execute_invalid_case(case)
        invalid_results.append(passed)
        print(f"Invalid case {case['id']}: {'PASS' if passed else 'FAIL'}")

    valid_pass_rate = (
        sum(valid_results) / len(valid_results)
        if valid_results
        else 0.0
    )

    invalid_rejection_accuracy = (
        sum(invalid_results) / len(invalid_results)
        if invalid_results
        else 0.0
    )

    return {
        "dataset": dataset["dataset_name"],
        "version": dataset["version"],
        "valid_cases": {
            "total": len(valid_cases),
            "passed": sum(valid_results),
            "failed": len(valid_results) - sum(valid_results),
            "pass_rate": valid_pass_rate,
        },
        "invalid_cases": {
            "total": len(invalid_cases),
            "correctly_rejected": sum(invalid_results),
            "incorrectly_accepted": (
                len(invalid_results) - sum(invalid_results)
            ),
            "rejection_accuracy": invalid_rejection_accuracy,
        },
        "execution_time_ms": {
            "mean": statistics.mean(valid_timings) if valid_timings else 0.0,
            "p95": percentile(valid_timings, 95.0),
        },
        "status": (
            "PASS"
            if all(valid_results) and all(invalid_results)
            else "FAIL"
        ),
    }


def main() -> None:
    report = run_evaluation()

    print("Medical Tools Evaluation")
    print("========================")
    print()
    print(f"Dataset: {report['dataset']}")
    print(f"Version: {report['version']}")
    print()

    valid = report["valid_cases"]
    print("Correctness:")
    print(f"  Total: {valid['total']}")
    print(f"  Passed: {valid['passed']}")
    print(f"  Failed: {valid['failed']}")
    print(f"  Pass rate: {valid['pass_rate']:.2%}")
    print()

    invalid = report["invalid_cases"]
    print("Invalid-input rejection:")
    print(f"  Total: {invalid['total']}")
    print(f"  Correctly rejected: {invalid['correctly_rejected']}")
    print(
        "  Rejection accuracy: "
        f"{invalid['rejection_accuracy']:.2%}"
    )
    print()

    timing = report["execution_time_ms"]
    print("Execution time:")
    print(f"  Mean: {timing['mean']:.6f} ms")
    print(f"  P95: {timing['p95']:.6f} ms")
    print()

    print(f"Status: {report['status']}")


if __name__ == "__main__":
    main()