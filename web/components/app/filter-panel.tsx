"use client";

export interface FilterOption { value: string; label: string }

export function FilterPanel({ options, value, onChange, label = "Filter" }: { options: FilterOption[]; value: string; onChange: (value: string) => void; label?: string }) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <span className="text-sm text-muted-foreground">{label}:</span>
      <button type="button" onClick={() => onChange("")} aria-pressed={value === ""} className={`rounded-full border px-3 py-1 text-xs ${value === "" ? "bg-primary text-primary-foreground" : "hover:bg-muted"}`}>All</button>
      {options.map((option) => (
        <button key={option.value} type="button" onClick={() => onChange(option.value)} aria-pressed={value === option.value} className={`rounded-full border px-3 py-1 text-xs ${value === option.value ? "bg-primary text-primary-foreground" : "hover:bg-muted"}`}>{option.label}</button>
      ))}
    </div>
  );
}
