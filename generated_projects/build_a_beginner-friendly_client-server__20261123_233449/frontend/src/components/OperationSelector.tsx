import React, { FC } from 'react';

export interface OperationSelectorProps {
  /**
   * Current selected operation value. Expected to be one of 'add', 'subtract', 'multiply', or 'divide'.
   */
  value: string;
  /**
   * Callback invoked when the user selects a different operation.
   */
  onChange: (value: string) => void;
  /**
   * Optional id for the select element. Defaults to 'operation'.
   */
  id?: string;
  /**
   * Disable the selector.
   */
  disabled?: boolean;
}

const OperationSelector: FC<OperationSelectorProps> = ({
  value,
  onChange,
  id = 'operation',
  disabled = false,
}) => {
  const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    onChange(e.target.value);
  };

  return (
    <div className="operation-selector">
      <label htmlFor={id}>Operation</label>
      <select
        id={id}
        value={value}
        onChange={handleChange}
        disabled={disabled}
        aria-required="true"
      >
        <option value="add">Add</option>
        <option value="subtract">Subtract</option>
        <option value="multiply">Multiply</option>
        <option value="divide">Divide</option>
      </select>
    </div>
  );
};

export default OperationSelector;