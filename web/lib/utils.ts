import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDateTime(value?: string | null) {
  if (!value) return "Not available";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "Not available" : date.toLocaleString();
}

export function formatNumber(value?: number | string | null, unit = "") {
  if (value === null || value === undefined || value === "") return "Missing";
  const numeric = Number(value);
  if (Number.isNaN(numeric)) return `${value}${unit ? ` ${unit}` : ""}`;
  return `${numeric.toLocaleString(undefined, { maximumFractionDigits: 2 })}${unit ? ` ${unit}` : ""}`;
}
