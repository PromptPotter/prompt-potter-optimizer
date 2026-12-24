import { useSyncExternalStore } from "react";
import { STORAGE_KEYS } from "@/lib/storage-keys";

export type Theme = "light" | "dark";

const listeners = new Set<() => void>();

const themeNow = (): Theme => (document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark");

function subscribe(l: () => void): () => void {
  listeners.add(l);
  return () => listeners.delete(l);
}

export function applyTheme(t: Theme): void {
  if (t === "light") document.documentElement.setAttribute("data-theme", "light");
  else document.documentElement.removeAttribute("data-theme");
  try {
    window.localStorage.setItem(STORAGE_KEYS.theme, t);
  } catch {
    // Private mode or a host's frame: the choice holds for this page alone.
  }
  for (const l of listeners) l();
}

export const useTheme = (): Theme => useSyncExternalStore(subscribe, themeNow);
