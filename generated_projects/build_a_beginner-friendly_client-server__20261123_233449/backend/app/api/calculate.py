from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Literal

router = APIRouter()

class CalculateRequest(BaseModel):
    num1: float = Field(..., description="First numeric operand")
    num2: float = Field(..., description="Second numeric operand")
    operation: str = Field(..., description="Arithmetic operation: add, subtract, multiply, divide")

    class Config:
        # Reject any extra fields to enforce strict contract
        extra = "forbid"

class CalculateResponse(BaseModel):
    success: bool
    result: float | None
    message: str

@router.post(
    "/api/calculate",
    response_model=CalculateResponse,
    status_code=status.HTTP_200_OK,
    summary="Perform arithmetic operation on two numbers",
)
async def calculate(request: CalculateRequest) -> CalculateResponse:
    """Calculate the result of a basic arithmetic operation.

    The operation string is case‑insensitive. Division by zero is
    explicitly rejected with a 400 Bad Request.
    """
    op = request.operation.lower()
    allowed_ops = {"add", "subtract", "multiply", "divide"}

    if op not in allowed_ops:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid operation. Supported operations: add, subtract, multiply, divide.",
        )

    # Handle division by zero early
    if op == "divide" and request.num2 == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Division by zero is not allowed.",
        )

    # Perform calculation
    if op == "add":
        result = request.num1 + request.num2
    elif op == "subtract":
        result = request.num1 - request.num2
    elif op == "multiply":
        result = request.num1 * request.num2
    else:  # divide
        result = request.num1 / request.num2

    return CalculateResponse(
        success=True,
        result=result,
        message="Calculation successful.",
    )