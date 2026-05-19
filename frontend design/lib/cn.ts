import clsx, { type ClassValue } from "clsx";

/**
 * Merge a list of class names. Falsey values are dropped automatically.
 */
export function cn(...inputs: ClassValue[]): string {
  return clsx(inputs);
}
