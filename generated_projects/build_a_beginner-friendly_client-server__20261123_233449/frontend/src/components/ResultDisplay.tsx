import React from 'react';

interface ResultDisplayProps {
  result: number | null;
  error: string | null;
  loading: boolean;
  success: boolean | null;
}

/**
 * ResultDisplay component to show calculation results, loading states, and errors.
 * Uses aria-live for accessibility to announce updates to screen readers.
 */
const ResultDisplay: React.FC<ResultDisplayProps> = ({ result, error, loading, success }) => {
  return (
    <div
      className="result-display"
      aria-live="polite"
      aria-busy={loading}
      role="status"
      style={{ marginTop: '1rem', padding: '1rem', border: '1px solid #ccc', borderRadius: '4px' }}
    >
      {loading ? (
        <p className="loading-indicator">Calculating...</p>
      ) : error ? (
        <p className="error-message" style={{ color: 'red' }}>Error: {error}</p>
      ) : success && result !== null ? (
        <p className="success-message" style={{ color: 'green', fontWeight: 'bold' }}>
          Result: {result}
        </p>
      ) : (
        <p className="placeholder">Enter numbers and select an operation to calculate.</p>
      )}
    </div>
  );
};

export default ResultDisplay;