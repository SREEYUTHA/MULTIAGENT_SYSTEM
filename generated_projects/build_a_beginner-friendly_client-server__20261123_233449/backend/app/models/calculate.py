"""Pydantic models for the calculator API.

This module defines the request and response schemas used by the
`/api/calculate` endpoint.  The models enforce the API contract and
provide validation logic for the operation field.
"""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field, validator

__all__ = ["CalculateRequest", "CalculateResponse"]

# Allowed operations (case‑insensitive)
_ALLOWED_OPERATIONS = {"add", "subtract", "multiply", "divide"}


class CalculateRequest(BaseModel):
    """Request payload for a calculation.

    Attributes
    ----------
    num1: float
        First numeric operand.
    num2: float
        Second numeric operand.
    operation: str
        Arithmetic operation to perform.  Accepted values are
        ``add``, ``subtract``, ``multiply`` and ``divide`` (case‑insensitive).
    """

    num1: float = Field(..., description="First numeric operand")
    num2: float = Field(..., description="Second numeric operand")
    operation: str = Field(..., description="Operation to perform")

    @validator("operation")
    def _validate_operation(cls, value: str) -> str:
        """Ensure the operation is one of the allowed values.

        The validator normalises the value to lower‑case and checks it
        against the set of allowed operations.  A ``ValueError`` is
        raised if the operation is invalid.
        """
        op = value.lower()
        if op not in _ALLOWED_OPERATIONS:
            raise ValueError("Invalid operation")
        return op

    class Config:
        # Reject any fields that are not explicitly defined.
        extra = "forbid"
        # Allow population by field name only.
        allow_population_by_field_name = True


class CalculateResponse(BaseModel):
    """Response payload for a calculation.

    Attributes
    ----------
    success: bool
        ``True`` if the calculation succeeded, ``False`` otherwise.
    result: Optional[float]
        The numeric result of the calculation.  ``None`` is used when
        the calculation failed (e.g., division by zero).
    message: str
        Human‑readable message describing the outcome.
    """

    success: bool = Field(..., description="Indicates if the calculation succeeded")
    result: Optional[float] = Field(None, description="Result of the calculation")
    message: str = Field(..., description="Human‑readable status message")

    class Config:
        orm_mode = True