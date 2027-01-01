import { useMemo } from "react";
import { useViewedDashboard } from "@/lib/state/dashboard";
import type { ServedScoring } from "@/lib/state/scoring-mask";

export function useServedCriterion(): ServedScoring {
  const { dash } = useViewedDashboard();
  const formula = dash?.fitness_formula ?? null;
  const fitness = dash?.graded_parts?.fitness ?? null;
  return useMemo(() => ({ fitness, formula }), [fitness, formula]);
}
