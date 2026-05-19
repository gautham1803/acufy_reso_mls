/* ============================================================
   ACUFY FORMATTERS
   US-locale, USD-pricing helpers. Pure functions, no React.
   ============================================================ */

const usd0 = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
const usd2 = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 2 });
const num0 = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });

/* ──────────────── PRICE ──────────────── */

export function formatPrice(value: number | null | undefined): string {
  if (value == null || isNaN(value)) return "—";
  return usd0.format(value);
}

export function formatPriceShort(value: number | null | undefined): string {
  if (value == null || isNaN(value)) return "—";
  if (value >= 1_000_000) return `$${(value / 1_000_000).toFixed(value % 1_000_000 === 0 ? 0 : 2)}M`;
  if (value >= 1_000) return `$${Math.round(value / 1_000)}K`;
  return usd0.format(value);
}

export function formatPricePerSqft(value: number | null | undefined): string {
  if (value == null) return "—";
  return `${usd0.format(value)}/sqft`;
}

export function formatRent(value: number | null | undefined): string {
  if (value == null) return "—";
  return `${usd0.format(value)}/mo`;
}

export function formatPaymentMonthly(value: number | null | undefined): string {
  if (value == null || isNaN(value)) return "—";
  return usd2.format(value);
}

/* ──────────────── NUMBER ──────────────── */

export function formatSqft(value: number | null | undefined): string {
  if (value == null) return "—";
  return `${num0.format(value)} sqft`;
}

export function formatLotSize(sqft: number | null | undefined): string {
  if (sqft == null) return "—";
  if (sqft >= 43_560) {
    const acres = sqft / 43_560;
    return `${acres.toFixed(acres >= 10 ? 1 : 2)} acres`;
  }
  return `${num0.format(sqft)} sqft`;
}

export function formatNumber(value: number | null | undefined): string {
  if (value == null) return "—";
  return num0.format(value);
}

export function formatNumberShort(value: number | null | undefined): string {
  if (value == null) return "—";
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}M`;
  if (value >= 1_000) return `${(value / 1_000).toFixed(value >= 10_000 ? 0 : 1)}K`;
  return num0.format(value);
}

export function formatPct(value: number | null | undefined, sign = false): string {
  if (value == null) return "—";
  const prefix = sign && value > 0 ? "+" : "";
  return `${prefix}${value.toFixed(value % 1 === 0 ? 0 : 1)}%`;
}

/* ──────────────── SPECS ──────────────── */

export function formatBeds(beds: number | null | undefined): string {
  if (beds == null) return "—";
  if (beds === 0) return "Studio";
  return `${beds} bd`;
}

export function formatBaths(full: number | null | undefined, half: number | null | undefined): string {
  const f = full ?? 0;
  const h = half ?? 0;
  if (f === 0 && h === 0) return "—";
  const total = f + h * 0.5;
  return `${total % 1 === 0 ? total : total.toFixed(1)} ba`;
}

/* ──────────────── ADDRESS ──────────────── */

export interface AddressParts {
  address_line1: string;
  address_line2?: string | null;
  city: string;
  state: string;
  zip: string;
}

export function formatAddress(p: AddressParts): string {
  const line2 = p.address_line2 ? `, ${p.address_line2}` : "";
  return `${p.address_line1}${line2}, ${p.city}, ${p.state} ${p.zip}`;
}

export function formatAddressShort(p: AddressParts): string {
  return `${p.city}, ${p.state} ${p.zip}`;
}

/* ──────────────── DATE ──────────────── */

const dateFmtShort     = new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric", year: "numeric" });
const dateFmtMonthYear = new Intl.DateTimeFormat("en-US", { month: "short", year: "numeric" });
const dateFmtTime      = new Intl.DateTimeFormat("en-US", { hour: "numeric", minute: "2-digit", hour12: true });

export function formatDate(input: string | Date | null | undefined): string {
  if (!input) return "—";
  const d = typeof input === "string" ? new Date(input) : input;
  if (isNaN(d.getTime())) return "—";
  return dateFmtShort.format(d);
}

export function formatMonthYear(input: string | Date | null | undefined): string {
  if (!input) return "—";
  const d = typeof input === "string" ? new Date(input) : input;
  if (isNaN(d.getTime())) return "—";
  return dateFmtMonthYear.format(d);
}

export function formatDateTime(input: string | Date | null | undefined): string {
  if (!input) return "—";
  const d = typeof input === "string" ? new Date(input) : input;
  if (isNaN(d.getTime())) return "—";
  return `${dateFmtShort.format(d)} · ${dateFmtTime.format(d)}`;
}

/* ──────────────── RELATIVE TIME ──────────────── */

const rtf = new Intl.RelativeTimeFormat("en-US", { numeric: "auto" });

export function formatRelativeTime(input: string | Date | null | undefined): string {
  if (!input) return "—";
  const d = typeof input === "string" ? new Date(input) : input;
  if (isNaN(d.getTime())) return "—";

  const diffSec = Math.round((d.getTime() - Date.now()) / 1000);
  const abs = Math.abs(diffSec);

  if (abs < 60)       return rtf.format(diffSec, "second");
  if (abs < 3600)     return rtf.format(Math.round(diffSec / 60), "minute");
  if (abs < 86400)    return rtf.format(Math.round(diffSec / 3600), "hour");
  if (abs < 2592000)  return rtf.format(Math.round(diffSec / 86400), "day");
  if (abs < 31536000) return rtf.format(Math.round(diffSec / 2592000), "month");
  return rtf.format(Math.round(diffSec / 31536000), "year");
}

/* ──────────────── PHONE ──────────────── */

export function formatPhone(input: string | null | undefined): string {
  if (!input) return "—";
  const digits = input.replace(/\D/g, "");
  if (digits.length === 10) {
    return `(${digits.slice(0, 3)}) ${digits.slice(3, 6)}-${digits.slice(6)}`;
  }
  if (digits.length === 11 && digits.startsWith("1")) {
    return `+1 (${digits.slice(1, 4)}) ${digits.slice(4, 7)}-${digits.slice(7)}`;
  }
  return input;
}
