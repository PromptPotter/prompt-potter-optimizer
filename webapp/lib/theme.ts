import { createModuleStore } from "@/lib/state/module-store";
import { STORAGE_KEYS } from "@/lib/storage-keys";

// `--chart-series-1..8` in `foundation/tokens.css`.
const SERIES_SLOTS = 8;

function seriesToken(index: number): string {
  return `--chart-series-${(index % SERIES_SLOTS) + 1}`;
}

export function seriesVar(index: number): string {
  return `var(${seriesToken(index)})`;
}

// The series that are hues: a neutral one reads as no candidate's.
const HUES = [0, 1, 3, 5, 4, 7];

// A candidate's colour by its place among those that have one (`useLeaderEvidence.ts::useLeaderRoster`), and that of one
// nothing singles out.
export const candidateInk = (place: number): string => seriesVar(HUES[place % HUES.length]!);
export const QUIET_INK = "var(--color-border)";

type Theme = "light" | "dark";

function storedTheme(): Theme {
  try {
    const v = window.localStorage.getItem(STORAGE_KEYS.theme);
    if (v === "dark" || v === "light") return v;
  } catch {
    /* ignore */
  }
  return "light";
}

const store = createModuleStore<{ theme: Theme }>({ theme: storedTheme() });

export const useTheme = (): Theme => store.useStore((s) => s.theme);

export function applyTheme(t: Theme): void {
  if (t === "light") {
    document.documentElement.setAttribute("data-theme", "light");
  } else {
    document.documentElement.removeAttribute("data-theme");
  }
  try {
    window.localStorage.setItem(STORAGE_KEYS.theme, t);
  } catch {
    /* ignore */
  }
  store.set({ theme: t });
}

export function flipTheme(): void {
  applyTheme(store.get().theme === "light" ? "dark" : "light");
}
