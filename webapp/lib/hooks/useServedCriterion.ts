import { useMemo } from "react";
import { useViewedDashboard } from "@/lib/state/dashboard";
import type { ServedScoring } from "@/lib/state/scoring-mask";

export function useServedCriterion(): ServedScoring {
  const { dash } = useViewedDashboard();
  const formula = dash?.composite_formula ?? null;
  const fitness = dash?.graded_parts?.fitness ?? null;
  const composite = dash?.graded_parts?.composite ?? null;
  return useMemo(() => ({ fitness, composite, formula }), [fitness, composite, formula]);
}
