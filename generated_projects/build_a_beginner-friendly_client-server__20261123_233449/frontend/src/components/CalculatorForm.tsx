import React, { useState, FormEvent } from 'react';

interface CalculateRequest {
  num1: number;
  num2: number;
  operation: string;
}

interface CalculateResponse {
  success: boolean;
  result: number | null;
  message: string;
}

const CalculatorForm: React.FC = () => {
  const [num1, setNum1] = useState<string>('');
  const [num2, setNum2] = useState<string>('');
  const [operation, setOperation] = useState<string>('add');
  const [loading, setLoading] = useState<boolean>(false);
  const [result, setResult] = useState<number | null>(null);
  const [error, setError] = useState<string>('');

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError('');
    setResult(null);

    // Basic client‑side validation
    const parsedNum1 = parseFloat(num1);
    const parsedNum2 = parseFloat(num2);
    if (isNaN(parsedNum1) || isNaN(parsedNum2)) {
      setError('Please enter valid numeric values for both inputs.');
      return;
    }
    if (!['add', 'subtract', 'multiply', 'divide'].includes(operation)) {
      setError('Please select a valid operation.');
      return;
    }

    const requestPayload: CalculateRequest = {
      num1: parsedNum1,
      num2: parsedNum2,
      operation,
    };

    setLoading(true);
    try {
      const response = await fetch('/api/calculate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestPayload),
      });

      const data: CalculateResponse = await response.json();

      if (!response.ok) {
        // Backend returned an error status
        setError(data.message || 'An error occurred.');
      } else if (data.success) {
        setResult(data.result);
      } else {
        setError(data.message || 'Calculation failed.');
      }
    } catch (err) {
      setError('Network error: Unable to reach the server.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} aria-busy={loading} noValidate>
      <div className="form-group">
        <label htmlFor="num1">Number 1:</label>
        <input
          type="number"
          id="num1"
          name="num1"
          value={num1}
          onChange={(e) => setNum1(e.target.value)}
          required
          aria-required="true"
        />
      </div>

      <div className="form-group">
        <label htmlFor="num2">Number 2:</label>
        <input
          type="number"
          id="num2"
          name="num2"
          value={num2}
          onChange={(e) => setNum2(e.target.value)}
          required
          aria-required="true"
        />
      </div>

      <div className="form-group">
        <label htmlFor="operation">Operation:</label>
        <select
          id="operation"
          name="operation"
          value={operation}
          onChange={(e) => setOperation(e.target.value)}
          required
          aria-required="true"
        >
          <option value="add">Add</option>
          <option value="subtract">Subtract</option>
          <option value="multiply">Multiply</option>
          <option value="divide">Divide</option>
        </select>
      </div>

      <button type="submit" disabled={loading} aria-disabled={loading}>
        {loading ? 'Calculating...' : 'Calculate'}
      </button>

      {loading && (
        <div className="loading-indicator" aria-live="polite">
          Calculating…
        </div>
      )}

      {error && (
        <div className="error-message" role="alert" aria-live="assertive">
          {error}
        </div>
      )}

      {result !== null && !error && (
        <div className="result-display" aria-live="polite" aria-busy={loading}>
          Result: {result}
        </div>
      )}
    </form>
  );
};

export default CalculatorForm;