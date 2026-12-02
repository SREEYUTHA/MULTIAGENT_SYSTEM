from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ValidationError
from typing import Literal

app = FastAPI(title="Calculator API")

# Allow CORS for development purposes. In production, restrict origins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CalculateRequest(BaseModel):
    num1: float = Field(..., description="First numeric operand")
    num2: float = Field(..., description="Second numeric operand")
    operation: Literal["add", "subtract", "multiply", "divide"] = Field(
        ..., description="Arithmetic operation to perform"
    )

class CalculateResponse(BaseModel):
    success: bool
    result: float | None
    message: str

@app.post("/api/calculate", response_model=CalculateResponse)
async def calculate(request: CalculateRequest):
    """Perform the requested arithmetic operation on two numbers.

    The operation string is case‑insensitive. Division by zero returns a 400
    error. All other validation errors are handled by FastAPI/Pydantic.
    """
    op = request.operation.lower()
    num1 = request.num1
    num2 = request.num2

    try:
        if op == "add":
            result = num1 + num2
        elif op == "subtract":
            result = num1 - num2
        elif op == "multiply":
            result = num1 * num2
        elif op == "divide":
            if num2 == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Division by zero is not allowed.",
                )
            result = num1 / num2
        else:
            # This branch should never be reached due to Pydantic validation
            raise HTTPException(
                status_code=400,
                detail="Invalid operation. Supported operations: add, subtract, multiply, divide.",
            )
    except HTTPException as exc:
        # Re‑raise to let FastAPI handle the response
        raise exc
    except Exception as exc:  # pragma: no cover
        # Unexpected errors
        raise HTTPException(
            status_code=500,
            detail="Internal server error.",
        ) from exc

    return CalculateResponse(
        success=True,
        result=result,
        message="Calculation successful.",
    )

# Custom exception handler for validation errors to match API contract
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "result": None,
            "message": "Missing or invalid inputs.",
        },
    )

# Optional startup event for logging or future extensions
@app.on_event("startup")
async def startup_event():
    # Placeholder for any startup logic (e.g., database connections)
    pass