import { useEffect, useState } from 'react';

/**
 * Request payload for the /api/calculate endpoint.
 */
export interface CalculateRequest {
  num1: number;
  num2: number;
  operation: string;
}

/**
 * Successful response payload from the /api/calculate endpoint.
 */
export interface CalculateResponse {
  success: boolean;
  result: number;
  message: string;
}

/**
 * Error response payload from the /api/calculate endpoint.
 */
export interface CalculateErrorResponse {
  success: boolean;
  result: null;
  message: string;
}

/**
 * Base URL for the API. In a Vite environment this can be overridden by
 * setting VITE_API_BASE_URL in the .env file. Defaults to '/api'.
 */
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '/api';

/**
 * Calls the /api/calculate endpoint with the provided request data.
 *
 * @param request - The calculation request payload.
 * @returns A promise that resolves to a CalculateResponse.
 * @throws An Error containing the message from the API on non-200 responses.
 */
export async function calculate(request: CalculateRequest): Promise<CalculateResponse> {
  const url = `${API_BASE_URL}/calculate`;
  const response = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  const data = (await response.json()) as CalculateResponse | CalculateErrorResponse;

  if (!response.ok) {
    // API returns a JSON body with a message field even for errors.
    const errorMessage = (data as CalculateErrorResponse).message || 'Unknown error';
    throw new Error(errorMessage);
  }

  return data as CalculateResponse;
}

/**
 * Custom React hook that wraps the calculate function and provides loading,
 * error, and result state. This is optional but convenient for components.
 */
export function useCalculate() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<number | null>(null);

  const run = async (request: CalculateRequest) => {
    setLoading(true);
    setError(null);
    try {
      const res = await calculate(request);
      setResult(res.result);
    } catch (err) {
      if (err instanceof Error) {
        setError(err.message);
      } else {
        setError('An unexpected error occurred');
      }
    } finally {
      setLoading(false);
    }
  };

  return { run, loading, error, result };
}