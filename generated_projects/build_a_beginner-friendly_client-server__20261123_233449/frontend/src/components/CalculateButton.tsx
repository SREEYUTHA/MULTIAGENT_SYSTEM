import React from 'react';

export interface CalculateButtonProps {
  /**
   * Whether the button should be disabled. Typically true while a request is in flight.
   */
  disabled?: boolean;
  /**
   * Indicates a loading state. When true the button shows a loading indicator and is disabled.
   */
  loading?: boolean;
  /**
   * The button label. Defaults to "Calculate".
   */
  children?: React.ReactNode;
}

/**
 * A reusable submit button for the calculator form.
 * It respects the loading state, disables interaction when necessary,
 * and provides a semantic <button> element for accessibility.
 */
const CalculateButton: React.FC<CalculateButtonProps> = ({
  disabled = false,
  loading = false,
  children,
}) => {
  const isDisabled = disabled || loading;
  return (
    <button
      type="submit"
      disabled={isDisabled}
      aria-busy={loading}
      className="calculate-button"
    >
      {loading ? 'Calculating...' : children ?? 'Calculate'}
    </button>
  );
};

export default CalculateButton;