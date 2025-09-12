import React from "react";
import clsx from "clsx";
import styles from "./Button.module.css";

/**
 * Props for the Button component.
 */
interface ButtonProps {
  /** Button label or content */
  children: React.ReactNode;
  /** Function called when button is clicked */
  onClick?: React.MouseEventHandler<HTMLButtonElement>;
  /** Whether the button is disabled */
  disabled?: boolean;
  /** Custom CSS class name */
  className?: string;
  /** Visual style of the button */
  variant?: "primary" | "secondary" | "danger" | "outline";
  /** Button size */
  size?: "small" | "medium" | "large";
  /** Show a loading spinner instead of normal state */
  loading?: boolean;
  /** Icon placed before the text */
  startIcon?: React.ReactNode;
  /** Icon placed after the text */
  endIcon?: React.ReactNode;
  /** HTML button type */
  buttonType?: "button" | "submit" | "reset";
  /** Shape of the button */
  shape?: "rounded" | "square" | "pill";
  /** Make the button take full width */
  fullWidth?: boolean;
  /** Make the button take full height */
  fullHeight?: boolean;
}

/**
 * Reusable and accessible Button component.
 * Supports variants, sizes, icons, loading state, and full-width options.
 *
 * @example Basic usage:
 * ```tsx
 * <Button onClick={() => alert("Clicked!")}>Click Me</Button>
 * ```
 *
 * @example With variant and size:
 * ```tsx
 * <Button variant="danger" size="large">Delete</Button>
 * ```
 *
 * @example With icons and loading:
 * ```tsx
 * <Button loading startIcon={<Icon />} endIcon={<Arrow />}>
 *   Loading...
 * </Button>
 * ```
 */
const Button = ({
  children,
  onClick,
  disabled,
  className,
  variant = "primary",
  size = "small",
  loading = false,
  startIcon,
  endIcon,
  buttonType = "button",
  shape = "square",
  fullWidth = false,
  fullHeight = false,
}: ButtonProps) => {
  return (
    <button
      type={buttonType}
      onClick={onClick}
      disabled={disabled || loading}
      aria-busy={loading ? true : undefined}
      className={clsx(
        styles.base,
        styles[variant],
        styles[size],
        styles[shape],
        (disabled || loading) && styles.disabled,
        fullWidth && styles.fullWidth,
        fullHeight && styles.fullHeight,
        className
      )}
    >
      {loading && <span className={styles.spinner}></span>}
      {startIcon && <span className={styles.icon}>{startIcon}</span>}
      {children}
      {endIcon && <span className={styles.icon}>{endIcon}</span>}
    </button>
  );
};

export default Button;
