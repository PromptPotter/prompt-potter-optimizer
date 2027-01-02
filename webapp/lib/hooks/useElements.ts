import { elementsRead } from "@/lib/api/campaign-reads";
import type { RunElements } from "@/lib/api/types";
import { shownData, useRead } from "./useRead";

const NONE: ReadonlyMap<string, RunElements | null> = new Map();

// What the candidates of each cycle are made of, by the cycle's address.
export function useElements(cycles: readonly string[]): ReadonlyMap<string, RunElements | null> {
  return shownData(useRead(cycles.length > 0 ? elementsRead(cycles) : null)) ?? NONE;
}
