from __future__ import annotations


class MedicalToolError(Exception):
    """Base exception for all deterministic medical tool errors."""


class ValidationError(MedicalToolError):
    """Base exception for invalid tool input."""


class MissingInputError(ValidationError):
    """Raised when a required input is missing."""


class UnsupportedInputError(ValidationError):
    """Raised when an input has an unsupported type or value."""


class CalculationError(MedicalToolError):
    """Raised when a valid input cannot be processed safely."""