"use client";

import { domAnimation, LazyMotion, MotionConfig } from "motion/react";

import { useUIStore } from "@/stores/ui";

/**
 * Root motion setup: lazy-loaded feature bundle, and a reduced-motion mode
 * that follows the system default unless the viewer overrides it.
 */
export function MotionProvider({ children }: { children: React.ReactNode }) {
  const reduceMotion = useUIStore((state) => state.reduceMotion);
  return (
    <LazyMotion features={domAnimation} strict>
      <MotionConfig reducedMotion={reduceMotion ? "always" : "user"}>{children}</MotionConfig>
    </LazyMotion>
  );
}
