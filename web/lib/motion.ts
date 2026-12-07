export const ease: { out: [number, number, number, number]; inOut: [number, number, number, number] } = {
  out: [0.16, 1, 0.3, 1],
  inOut: [0.65, 0, 0.35, 1]
};

export const dur = { instant: 0.09, quick: 0.16, base: 0.24, slow: 0.42, scene: 1.1 } as const;

export const spring = {
  ui: { type: "spring", stiffness: 420, damping: 34, mass: 0.8 },
  layout: { type: "spring", stiffness: 260, damping: 30 },
  soft: { type: "spring", stiffness: 140, damping: 22 }
} as const;
