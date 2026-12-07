"use client";

import { AnimatePresence, m } from "motion/react";

import { dur, ease } from "@/lib/motion";

/**
 * A value that rolls to its next reading. Missing data shows an em dash and
 * never animates up from zero: missing is not zero.
 */
export function RollingNumber({ value, className }: { value: string | number | null | undefined; className?: string }) {
  const display = value === null || value === undefined || value === "" ? "—" : String(value);
  return (
    <AnimatePresence mode="popLayout" initial={false}>
      <m.span
        key={display}
        initial={{ y: "0.55em", opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        exit={{ y: "-0.55em", opacity: 0 }}
        transition={{ duration: dur.base, ease: ease.out }}
        className={className}
        style={{ display: "inline-block", fontVariantNumeric: "tabular-nums" }}
      >
        {display}
      </m.span>
    </AnimatePresence>
  );
}
