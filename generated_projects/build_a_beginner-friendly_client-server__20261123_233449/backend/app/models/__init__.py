from pydantic import BaseModel
from typing import Optional

class CalculateRequest(BaseModel):
    num1: float
    num2: float
    operation: str

class CalculateResponse(BaseModel):
    success: bool
    result: Optional[float] = None
    message: str

__all__ = ["CalculateRequest", "CalculateResponse"]