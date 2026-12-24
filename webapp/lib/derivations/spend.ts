import type { Budget } from "@/lib/api/types";

// The served budget is fully laid over, so an axis it does not name has nothing beneath it; a
// lift crosses as the word `unbounded`.
export function budgetAxis(budget: Budget, axis: keyof Budget): number | null {
  const value = budget[axis];
  return typeof value === "number" ? value : null;
}
