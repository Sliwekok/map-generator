import type { ElementColorOverwrite } from "@/lib/types";

export type ColorKey = keyof ElementColorOverwrite;

/**
 * Colour adjustments of an item. Every value is stored as an offset where 0 = unchanged,
 * so a missing key (or a missing `colors` object) means "no adjustment".
 */
export const COLOR_ADJUSTMENTS: { key: ColorKey; min: number; max: number; step: number; unit: "%" | "°"; signed: boolean }[] = [
  { key: "brightness", min: -1, max: 1, step: 0.01, unit: "%", signed: true },
  { key: "contrast", min: -1, max: 1, step: 0.01, unit: "%", signed: true },
  { key: "saturate", min: -1, max: 1, step: 0.01, unit: "%", signed: true },
  { key: "hue", min: -180, max: 180, step: 1, unit: "°", signed: true },
  { key: "grayscale", min: 0, max: 1, step: 0.01, unit: "%", signed: false },
  { key: "invert", min: 0, max: 1, step: 0.01, unit: "%", signed: false },
];

/** Drops neutral (0) values; undefined when nothing is adjusted, so plain items stay plain. */
export function cleanColors(c: ElementColorOverwrite | undefined): ElementColorOverwrite | undefined {
  if (!c) return undefined;
  const out: ElementColorOverwrite = {};
  for (const { key } of COLOR_ADJUSTMENTS) {
    const v = c[key];
    if (typeof v === "number" && Number.isFinite(v) && v !== 0) out[key] = v;
  }
  return Object.keys(out).length ? out : undefined;
}

/** Validation of untrusted input (API / JSON import). */
export function sanitizeColors(raw: unknown): ElementColorOverwrite | undefined {
  if (!raw || typeof raw !== "object") return undefined;
  const r = raw as Record<string, unknown>;
  const out: ElementColorOverwrite = {};
  for (const { key, min, max } of COLOR_ADJUSTMENTS) {
    const v = r[key];
    if (typeof v === "number" && Number.isFinite(v)) out[key] = Math.min(max, Math.max(min, v));
  }
  return cleanColors(out);
}

/** Slider label: "+20%", "-35°", "40%". */
export function formatColorValue(key: ColorKey, v: number): string {
  const def = COLOR_ADJUSTMENTS.find((a) => a.key === key)!;
  const n = def.unit === "%" ? Math.round(v * 100) : Math.round(v);
  return `${def.signed && n > 0 ? "+" : ""}${n}${def.unit}`;
}
