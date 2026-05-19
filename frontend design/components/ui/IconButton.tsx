import { forwardRef, type ButtonHTMLAttributes, type ReactNode } from "react";
import { cn } from "../../lib/cn";

export interface IconButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "ghost" | "solid" | "outline";
  size?: "sm" | "md" | "lg";
  ariaLabel: string;
  children: ReactNode;
}

const sizeClass: Record<NonNullable<IconButtonProps["size"]>, string> = {
  sm: "w-8 h-8",
  md: "w-10 h-10",
  lg: "w-12 h-12",
};

const variantClass: Record<NonNullable<IconButtonProps["variant"]>, string> = {
  ghost:   "bg-transparent text-muted hover:text-text hover:bg-[rgba(255,255,255,0.04)]",
  solid:   "bg-card border border-line text-text hover:border-line-warm",
  outline: "bg-transparent border border-line-warm text-gold hover:bg-gold-glow",
};

export const IconButton = forwardRef<HTMLButtonElement, IconButtonProps>(
  function IconButton(
    { variant = "ghost", size = "md", ariaLabel, className, children, ...rest },
    ref,
  ) {
    return (
      <button
        ref={ref}
        aria-label={ariaLabel}
        className={cn(
          "rounded-full inline-flex items-center justify-center transition-all duration-fast",
          sizeClass[size],
          variantClass[variant],
          "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-gold focus-visible:ring-offset-2 focus-visible:ring-offset-bg",
          "disabled:opacity-50 disabled:cursor-not-allowed",
          className,
        )}
        {...rest}
      >
        {children}
      </button>
    );
  },
);
