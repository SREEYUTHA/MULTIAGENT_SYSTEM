import React, { useState } from "react";
import NumberInput from "../components/NumberInput";
import OperationSelector from "../components/OperationSelector";
import CalculateButton from "../components/CalculateButton";
import ResultDisplay from "../components/ResultDisplay";

const CalculatorPage: React.FC = () => {
  const [num1, setNum1] = useState<string>("");
  const [num2, setNum2] = useState<string>("");
  const [operation, setOperation] = useState<string>("add");

  const [loading, setLoading] = useState<boolean>(false);
  const [result, setResult] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<boolean | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    setError(null);
    setResult(null);
    setSuccess(null);

    if (num1.trim() === "" || num2.trim() === "") {
      setError("Please enter both numbers.");
      setSuccess(false);
      return;
    }

    const parsedNum1 = Number(num1);
    const parsedNum2 = Number(num2);

    if (!Number.isFinite(parsedNum1) || !Number.isFinite(parsedNum2)) {
      setError("Both inputs must be valid numbers.");
      setSuccess(false);
      return;
    }

    if (!["add", "subtract", "multiply", "divide"].includes(operation)) {
      setError("Please select a valid operation.");
      setSuccess(false);
      return;
    }

    setLoading(true);

    try {
      const response = await fetch("/api/calculate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          num1: parsedNum1,
          num2: parsedNum2,
          operation,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || data.detail || "Calculation failed.");
      }

      if (data.success && typeof data.result === "number") {
        setResult(data.result);
        setSuccess(true);
      } else {
        setError(data.message || "Calculation failed.");
        setSuccess(false);
      }
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Network error. Please try again.",
      );
      setSuccess(false);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="calculator-page" aria-busy={loading}>
      <h1>Calculator</h1>

      <form onSubmit={handleSubmit} noValidate>
        <NumberInput
          id="num1"
          label="Number 1"
          value={num1}
          onChange={setNum1}
        />

        <NumberInput
          id="num2"
          label="Number 2"
          value={num2}
          onChange={setNum2}
        />

        <OperationSelector value={operation} onChange={setOperation} />

        <CalculateButton disabled={loading} />
      </form>

      <ResultDisplay
        result={result}
        error={error}
        loading={loading}
        success={success}
      />
    </main>
  );
};

export default CalculatorPage;
