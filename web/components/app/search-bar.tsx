"use client";

import { Search } from "lucide-react";
import { useEffect, useState } from "react";

import { Input } from "@/components/ui/input";

export function SearchBar({ value, onChange, placeholder = "Search", onSubmit }: { value?: string; onChange?: (value: string) => void; placeholder?: string; onSubmit?: (value: string) => void }) {
  const [query, setQuery] = useState(value ?? "");
  useEffect(() => setQuery(value ?? ""), [value]);
  return (
    <form
      role="search"
      className="relative"
      onSubmit={(event) => {
        event.preventDefault();
        onSubmit?.(query);
      }}
    >
      <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" aria-hidden="true" />
      <Input
        aria-label={placeholder}
        className="pl-9"
        placeholder={placeholder}
        value={query}
        onChange={(event) => {
          setQuery(event.target.value);
          onChange?.(event.target.value);
        }}
      />
    </form>
  );
}
