import * as RCheckbox from "@radix-ui/react-checkbox";
import { Check, Minus } from "lucide-react";
import { cn } from "../../lib/cn";

export interface CheckboxProps {
  checked: boolean | "indeterminate";
  onCheckedChange: (v: boolean) => void;
  label?: string;
  description?: string;
  id?: string;
  disabled?: boolean;
  className?: string;
}

export function Checkbox({
  checked, onCheckedChange, label, description, id, disabled, className,
}: CheckboxProps) {
  return (
    <label
      htmlFor={id}
      className={cn(
        "flex items-start gap-3 cursor-pointer",
        disabled && "opacity-50 cursor-not-allowed",
        className,
      )}
    >
      <RCheckbox.Root
        id={id}
        checked={checked}
        onCheckedChange={(v) => onCheckedChange(v === true)}
        disabled={disabled}
        className={cn(
          "w-5 h-5 rounded-sm shrink-0 mt-0.5",
          "border border-line bg-[rgba(255,255,255,0.03)]",
          "data-[state=checked]:bg-gold data-[state=checked]:border-gold",
          "data-[state=indeterminate]:bg-gold data-[state=indeterminate]:border-gold",
          "transition-colors",
          "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-gold focus-visible:ring-offset-2 focus-visible:ring-offset-bg",
        )}
      >
        <RCheckbox.Indicator className="flex items-center justify-center text-bg">
          {checked === "indeterminate" ? <Minus size={14} /> : <Check size={14} />}
        </RCheckbox.Indicator>
      </RCheckbox.Root>
      {(label || description) && (
        <div>
          {label && <span className="text-body-sm text-text">{label}</span>}
          {description && (
            <p className="text-caption text-muted">{description}</p>
          )}
        </div>
      )}
    </label>
  );
}
