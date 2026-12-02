"""Business logic for performing arithmetic calculations.

This module contains the core calculation logic used by the API layer. It
provides a single ``CalculatorService`` class with a static ``calculate``
method that accepts two numeric operands and an operation string. The
operation string is case‑insensitive and must be one of ``add``, ``subtract``,
``multiply`` or ``divide``. Division by zero raises a ``ZeroDivisionError``
which the API layer translates into a 400 Bad Request response.

The service deliberately contains no external dependencies or state so it
is straightforward to unit‑test in isolation.
"""

from __future__ import annotations

from typing import Union

Number = Union[int, float]


class CalculatorService:
    """Provides arithmetic operations.

    The ``calculate`` method performs the requested operation on the two
    operands. It validates the operation string and handles division by
    zero. Any unsupported operation results in a ``ValueError``.
    """

    @staticmethod
    def calculate(num1: Number, num2: Number, operation: str) -> Number:
        """Perform a calculation.

        Parameters
        ----------
        num1: Number
            The first operand.
        num2: Number
            The second operand.
        operation: str
            One of ``add``, ``subtract``, ``multiply`` or ``divide``.

        Returns
        -------
        Number
            The result of the calculation.

        Raises
        ------
        ZeroDivisionError
            If ``operation`` is ``divide`` and ``num2`` is zero.
        ValueError
            If ``operation`` is not one of the supported operations.
        """

        op = operation.strip().lower()

        if op == "add":
            return num1 + num2
        if op == "subtract":
            return num1 - num2
        if op == "multiply":
            return num1 * num2
        if op == "divide":
            if num2 == 0:
                raise ZeroDivisionError("Division by zero")
            return num1 / num2

        raise ValueError(f"Unsupported operation: {operation}")