import { readFileSync } from "node:fs";
import { resolve } from "node:path";

import { describe, expect, it } from "vitest";

/**
 * Contrast guard for the design tokens. Reads the --name: value lines in
 * app/globals.css and fails when a text/surface pair drops below its WCAG
 * threshold. Values may be HSL triplets (the Tailwind theme) or hex (the
 * decorative spectrums).
 */
const css = readFileSync(resolve(process.cwd(), "app/globals.css"), "utf8");

type Tokens = Record<string, string>;

function block(selector: string): Tokens {
  const start = css.indexOf(`${selector} {`);
  if (start < 0) throw new Error(`Missing ${selector} block in globals.css`);
  const end = css.indexOf("}", start);
  const tokens: Tokens = {};
  for (const match of css.slice(start, end).matchAll(/--([\w-]+):\s*([^;]+);/g)) {
    tokens[match[1]] = match[2].trim();
  }
  return tokens;
}

function hexToRgb(hex: string): [number, number, number] {
  const value = hex.replace("#", "");
  return [0, 2, 4].map((offset) => parseInt(value.slice(offset, offset + 2), 16) / 255) as [number, number, number];
}

function hslTripletToRgb(triplet: string): [number, number, number] {
  const [h, s, l] = triplet.split(/\s+/).map((part) => parseFloat(part));
  const hue = h / 360;
  const sat = s / 100;
  const light = l / 100;
  if (sat === 0) return [light, light, light];
  const q = light < 0.5 ? light * (1 + sat) : light + sat - light * sat;
  const p = 2 * light - q;
  const channel = (t: number) => {
    let value = t;
    if (value < 0) value += 1;
    if (value > 1) value -= 1;
    if (value < 1 / 6) return p + (q - p) * 6 * value;
    if (value < 1 / 2) return q;
    if (value < 2 / 3) return p + (q - p) * (2 / 3 - value) * 6;
    return p;
  };
  return [channel(hue + 1 / 3), channel(hue), channel(hue - 1 / 3)];
}

function parseColor(value: string): [number, number, number] {
  return value.startsWith("#") ? hexToRgb(value) : hslTripletToRgb(value);
}

function luminance(rgb: [number, number, number]): number {
  const [r, g, b] = rgb.map((channel) => (channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(foreground: string, background: string): number {
  const a = luminance(parseColor(foreground));
  const b = luminance(parseColor(background));
  const [light, dark] = a > b ? [a, b] : [b, a];
  return (light + 0.05) / (dark + 0.05);
}

const themes = [
  { name: "light", tokens: block(":root") },
  { name: "dark", tokens: block(".dark") }
];

const textPairs: Array<[string, string]> = [
  ["foreground", "background"],
  ["foreground", "card"],
  ["card-foreground", "card"],
  ["muted-foreground", "background"],
  ["muted-foreground", "card"],
  ["primary-foreground", "primary"],
  ["destructive-foreground", "destructive"]
];

const iconPairs: Array<[string, string]> = [["primary", "background"]];

describe.each(themes)("$name theme contrast", ({ tokens }) => {
  it.each(textPairs)("%s on %s reaches 4.5:1", (foreground, background) => {
    expect(tokens[foreground], `--${foreground} is not defined`).toBeDefined();
    expect(tokens[background], `--${background} is not defined`).toBeDefined();
    expect(contrast(tokens[foreground], tokens[background])).toBeGreaterThanOrEqual(4.5);
  });

  it.each(iconPairs)("%s on %s reaches 3:1 for icons", (foreground, background) => {
    expect(contrast(tokens[foreground], tokens[background])).toBeGreaterThanOrEqual(3);
  });
});

describe("decorative spectrums", () => {
  const tokens = block(":root");
  const spectrum = ["haze-night", "haze-violet", "haze-magenta", "haze-ember", "haze-gold", "clear-teal", "clear-cyan", "clear-ion"];

  it.each(spectrum)("--%s is defined as a hex colour", (name) => {
    expect(tokens[name]).toMatch(/^#[0-9a-f]{6}$/i);
  });

  it("keeps the dusk path on the longer hue side (gold is not reachable from cyan through green)", () => {
    // Guard against someone switching color-mix to the shorter hue path in the sky.
    expect(css).toContain("color-mix(in oklch longer hue");
  });
});
