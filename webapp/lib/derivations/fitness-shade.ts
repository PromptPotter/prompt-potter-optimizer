import type { CSSProperties } from "react";

export function fitnessStyle(fitness: number): CSSProperties {
  const hue = 5 + fitness * 125;
  const alpha = 0.18 + Math.abs(fitness - 0.5) * 0.4;
  return { background: `hsla(${hue},70%,45%,${alpha.toFixed(3)})` };
}

// The same reading as a mark: from wholly wrong to wholly right.
export function fitnessInk(fitness: number): string {
  return `color-mix(in srgb, var(--color-success) ${fitness * 100}%, var(--color-danger))`;
}
