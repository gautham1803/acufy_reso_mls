import type { ReactNode } from "react";
import { cn } from "../../lib/cn";

export type BadgeVariant =
  | "new"
  | "price-drop"
  | "open-house"
  | "hot"
  | "pending"
  | "sold"
  | "verified"
  | "foreclosure"
  | "coming-soon"
  | "neutral"
  | "gold";

const variantStyles: Record<BadgeVariant, string> = {
  new:           "bg-[rgba(74,154,106,0.15)] border-[rgba(74,154,106,0.35)] text-green-light",
  "price-drop":  "bg-[rgba(192,80,64,0.15)] border-[rgba(192,80,64,0.35)] text-red-light",
  "open-house":  "bg-gold-glow border-line-warm text-gold",
  hot:           "bg-[rgba(200,100,40,0.15)] border-[rgba(200,100,40,0.35)] text-orange-light",
  pending:       "bg-[rgba(74,122,170,0.15)] border-[rgba(74,122,170,0.35)] text-blue-light",
  sold:          "bg-[rgba(80,72,64,0.3)] border-line text-dim",
  verified:      "bg-[rgba(74,154,106,0.15)] border-[rgba(74,154,106,0.35)] text-green-light",
  foreclosure:   "bg-[rgba(192,80,64,0.15)] border-[rgba(192,80,64,0.35)] text-red-light",
  "coming-soon": "bg-[rgba(74,122,170,0.15)] border-[rgba(74,122,170,0.35)] text-blue-light",
  neutral:       "bg-[rgba(255,255,255,0.04)] border-line text-muted",
  gold:          "bg-gold-glow border-line-warm text-gold",
};

export interface BadgeProps {
  variant?: BadgeVariant;
  className?: string;
  children: ReactNode;
}

export function Badge({ variant = "neutral", className, children }: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 px-3 py-1 rounded-full border font-mono text-[10px] uppercase tracking-[0.12em] leading-none whitespace-nowrap",
        variantStyles[variant],
        className,
      )}
    >
      {children}
    </span>
  );
}
