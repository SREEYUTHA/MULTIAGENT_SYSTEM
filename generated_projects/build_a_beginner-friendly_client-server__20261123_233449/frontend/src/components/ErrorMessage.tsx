import React from 'react';

interface ErrorMessageProps {
  message: string | null;
}

/**
 * ErrorMessage component displays error messages returned by the API.
 * It uses aria-live for accessibility to ensure screen readers announce the error.
 */
const ErrorMessage: React.FC<ErrorMessageProps> = ({ message }) => {
  if (!message) {
    return null;
  }

  return (
    <div
      className="error-message"
      role="alert"
      aria-live="assertive"
      style={{
        color: '#721c24',
        backgroundColor: '#f8d7da',
        border: '1px solid #f5c6cb',
        padding: '10px',
        borderRadius: '4px',
        marginTop: '10px',
        marginBottom: '10px'
      }}
    >
      {message}
    </div>
  );
};

export default ErrorMessage;