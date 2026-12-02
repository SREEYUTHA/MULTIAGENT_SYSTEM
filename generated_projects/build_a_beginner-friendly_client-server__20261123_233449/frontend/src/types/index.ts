export interface CalculateRequest {
  num1: number;
  num2: number;
  operation: string;
}

export interface CalculateResponse {
  success: boolean;
  result: number;
  message: string;
}

export type OperationType = 'add' | 'subtract' | 'multiply' | 'divide';