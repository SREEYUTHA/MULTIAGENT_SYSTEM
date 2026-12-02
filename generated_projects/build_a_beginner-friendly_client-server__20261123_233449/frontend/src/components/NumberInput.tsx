import React from 'react';

export interface NumberInputProps {
  /**
   * Unique identifier for the input element. Used to associate the label.
   */
  id: string;
  /**
   * Text displayed in the label.
   */
  label: string;
  /**
   * Current value of the input. It can be a string to allow an empty value.
   */
  value: string | number;
  /**
   * Callback invoked when the input value changes.
   * The value passed is the raw string from the input.
   */
  onChange: (value: string) => void;
  /**
   * Optional error message. When present, the input is marked as invalid.
   */
  error?: string;
  /**
   * Whether the field is required.
   */
  required?: boolean;
  /**
   * Placeholder text for the input.
   */
  placeholder?: string;
}

/**
 * A reusable numeric input component that handles basic validation and
 * accessibility concerns. It renders a label, an input of type number, and
 * an optional error message. The component accepts a string value to allow
 * the user to clear the field.
 */
const NumberInput: React.FC<NumberInputProps> = ({
  id,
  label,
  value,
  onChange,
  error,
  required = false,
  placeholder = '',
}) => {
  const errorId = `${id}-error`;

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    // Pass the raw string value to the parent. The parent can decide how to
    // interpret or validate it. Using type="number" ensures the browser
    // restricts input to numeric characters, but we still forward the
    // string to allow an empty value.
    onChange(e.target.value);
  };

  return (
    <div className="number-input">
      <label htmlFor={id} className="number-input__label">
        {label} {required && <span aria-hidden="true">*</span>}
      </label>
      <input
        type="number"
        id={id}
        name={id}
        className={`number-input__field ${error ? 'number-input__field--error' : ''}`}
        value={value}
        onChange={handleChange}
        aria-invalid={!!error}
        aria-describedby={error ? errorId : undefined}
        required={required}
        placeholder={placeholder}
        step="any"
      />
      {error && (
        <p id={errorId} className="number-input__error" role="alert" aria-live="assertive">
          {error}
        </p>
      )}
    </div>
  );
};

export default NumberInput;