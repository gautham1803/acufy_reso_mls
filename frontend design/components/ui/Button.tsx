import { forwardRef, type ButtonHTMLAttributes, type ReactNode } from "react";
import { motion } from "framer-motion";
import { cn } from "../../lib/cn";

function Spinner() {
  return (
    <motion.span
      aria-hidden
      className="inline-block w-3 h-3 rounded-full border-2 border-current border-t-transparent"
      animate={{ rotate: 360 }}
      transition={{ duration: 0.8, repeat: Infinity, ease: "linear" }}
    />
  );
}

type Variant = "primary" | "secondary" | "ghost" | "danger";
type Size = "sm" | "md" | "lg";

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
  loading?: boolean;
  leftIcon?: ReactNode;
  rightIcon?: ReactNode;
  fullWidth?: boolean;
}

const baseStyles =
  "inline-flex items-center justify-center gap-2 font-body font-medium rounded-md transition-all duration-base ease-smooth tracking-wide select-none disabled:opacity-50 disabled:cursor-not-allowed";

const variantStyles: Record<Variant, string> = {
  primary:
    "bg-gold text-bg hover:bg-gold-light hover:-translate-y-px hover:shadow-gold active:translate-y-0",
  secondary:
    "bg-transparent border border-line-warm text-muted hover:border-gold hover:text-gold",
  ghost:
    "bg-transparent text-muted hover:text-text",
  danger:
    "bg-red text-text hover:bg-red-light",
};

const sizeStyles: Record<Size, string> = {
  sm: "h-8 px-3 text-caption",
  md: "h-10 px-5 text-body-sm",
  lg: "h-12 px-7 text-body",
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  function Button(
    { variant = "primary", size = "md", loading, leftIcon, rightIcon, fullWidth, disabled, className, children, ...rest },
    ref,
  ) {
    return (
      <button
        ref={ref}
        disabled={disabled || loading}
        className={cn(
          baseStyles,
          variantStyles[variant],
          sizeStyles[size],
          fullWidth && "w-full",
          className,
        )}
        {...rest}
      >
        {loading ? <Spinner /> : leftIcon}
        {children}
        {!loading && rightIcon}
      </button>
    );
  },
);
