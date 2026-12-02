"""Custom exception classes and handlers for the calculator API.

This module defines a small set of domain‑specific exceptions that are raised
by the business logic in :mod:`backend.app.api.calculate`.  The
:func:`register_exception_handlers` helper registers FastAPI exception
handlers that convert these exceptions into the JSON response format
required by the API contract.

The handlers return a 400 Bad Request status code with a payload of the
form::

    {
        "success": false,
        "result": null,
        "message": "<error message>"
    }

The message is taken directly from the exception instance, allowing the
business logic to provide a clear, user‑friendly error description.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

__all__ = [
    "ValidationError",
    "DivisionByZeroError",
    "InvalidOperationError",
    "register_exception_handlers",
]


class ValidationError(Exception):
    """Raised when required fields are missing or contain invalid data.

    The exception message should describe the validation failure.
    """

    def __init__(self, message: str = "Invalid input data") -> None:
        super().__init__(message)
        self.message = message


class DivisionByZeroError(Exception):
    """Raised when a division by zero is attempted.

    The exception message is typically ``"Division by zero"``.
    """

    def __init__(self, message: str = "Division by zero") -> None:
        super().__init__(message)
        self.message = message


class InvalidOperationError(Exception):
    """Raised when the operation string is not one of the supported
    arithmetic operations.
    """

    def __init__(self, message: str = "Invalid operation") -> None:
        super().__init__(message)
        self.message = message


def register_exception_handlers(app: FastAPI) -> None:
    """Register FastAPI exception handlers for the custom error types.

    Parameters
    ----------
    app:
        The FastAPI application instance.
    """

    @app.exception_handler(ValidationError)
    async def validation_error_handler(request: Request, exc: ValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "result": None,
                "message": exc.message,
            },
        )

    @app.exception_handler(DivisionByZeroError)
    async def division_by_zero_handler(request: Request, exc: DivisionByZeroError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "result": None,
                "message": exc.message,
            },
        )

    @app.exception_handler(InvalidOperationError)
    async def invalid_operation_handler(request: Request, exc: InvalidOperationError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "result": None,
                "message": exc.message,
            },
        )