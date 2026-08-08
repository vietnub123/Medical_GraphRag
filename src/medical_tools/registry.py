from collections.abc import Callable
from typing import Any

from medical_tools.bmi import calculate_bmi
from medical_tools.bsa import calculate_bsa
from medical_tools.models import MedicalToolResult
from medical_tools.renal import calculate_cockcroft_gault
from medical_tools.weight import (
    calculate_adjusted_body_weight,
    calculate_ibw,
)


MedicalToolFunction = Callable[[Any], MedicalToolResult]


_TOOL_REGISTRY: dict[str, MedicalToolFunction] = {
    "bmi": calculate_bmi,
    "bsa": calculate_bsa,
    "cockcroft_gault": calculate_cockcroft_gault,
    "ideal_body_weight": calculate_ibw,
    "adjusted_body_weight": calculate_adjusted_body_weight,
}


def get_tool(name: str) -> MedicalToolFunction:
    """Return a registered medical tool by name."""
    try:
        return _TOOL_REGISTRY[name]
    except KeyError as exc:
        raise KeyError(f"Unknown medical tool: {name}") from exc


def list_tools() -> tuple[str, ...]:
    """Return registered medical tool names."""
    return tuple(sorted(_TOOL_REGISTRY))


def has_tool(name: str) -> bool:
    """Return whether a medical tool is registered."""
    return name in _TOOL_REGISTRY