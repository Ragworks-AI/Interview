import React from "react";
import clsx from "clsx";
import styles from "./Input.module.css";

/**
 * Props for the Input component.
 */
interface InputType {
  /** Visible label for the input (optional) */
  label?: string;
  /** Placeholder text shown inside the input */
  placeholder?: string;
  /** Custom CSS class name */
  className?: string;
  /** Current input value */
  value?: string | number;
  /** Change event handler */
  onChange?: (e: React.ChangeEvent<HTMLInputElement>) => void;
  /** Input type */
  type?: "text" | "password" | "email" | "number";
  /** Disable the input field */
  disabled?: boolean;
  /** Mark the field as required */
  required?: boolean;
  /** Error message (displays below input, turns border red) */
  error?: string;
  /** Success state (turns border green if true) */
  success?: boolean;
  /** Expand input to full width */
  fullWidth?: boolean;
  /** Expand input to fixed full height */
  fullHeight?: boolean;
  /** Input size */
  size?: "small" | "medium" | "large";
}
/**
 * Reusable and accessible Input component.
 * Supports label, placeholder, disabled state, error/success states, sizes, and full width/height options.
 *
 * @example Basic usage:
 * ```tsx
 * <Input label="Username" placeholder="Enter your username" />
 * ```
 *
 * @example With value and onChange:
 * ```tsx
 * const [value, setValue] = useState("");
 * <Input value={value} onChange={(e) => setValue(e.target.value)} label="Email" />
 * ```
 *
 * @example Disabled input:
 * ```tsx
 * <Input label="Password" placeholder="Enter password" type="password" disabled />
 * ```
 *
 * @example Error and success states:
 * ```tsx
 * <Input label="Email" placeholder="Enter email" error="Invalid email" />
 * <Input label="Email" placeholder="Enter email" success />
 * ```
 *
 * @example Full width and large size:
 * ```tsx
 * <Input label="Full Name" fullWidth size="large" />
 * ```
 */

const Input = ({
  label,
  onChange,
  className,
  placeholder = "Enter your input",
  value = "",
  size = "small",
  type = "text",
  disabled = false,
  required = false,
  error,
  success = false,
  fullWidth = false,
  fullHeight = false,
}: InputType) => {
  const id = React.useId();

  // Ensure input always has accessible label
  const ariaLabel = label || placeholder || "Input field";

  return (
    <div className={styles.wrapper}>
      {label && (
        <label htmlFor={id} className={styles.label}>
          {label}
        </label>
      )}
      <input
        id={id}
        type={type}
        value={value}
        onChange={onChange}
        disabled={disabled}
        required={required}
        placeholder={placeholder || undefined} // avoid empty placeholder
        aria-label={ariaLabel} // always accessible
        aria-invalid={!!error}
        aria-describedby={error ? `${id}-error-msg` : undefined}
        className={clsx(
          styles.base,
          styles[size],
          fullWidth && styles.fullWidth,
          fullHeight && styles.fullHeight,
          disabled && styles.disabled,
          error ? styles.errorState : success && styles.successState,
          className
        )}
      />
      {error && (
        <span id={`${id}-error-msg`} className={styles.error}>
          {error}
        </span>
      )}
    </div>
  );
};

export default Input;
