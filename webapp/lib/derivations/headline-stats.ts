import { type ArmReading, BENCH_COLUMN_INFO, type BenchColumn, type CycleEntryFacts } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";

// The columns the cycle elected on: each whose role's part is the served `elects_on`; none where no
// role's is (the part's name then stands as text), or before an election.
export function electedColumns(
  facts: Pick<CycleEntryFacts, "elects_on" | "graded_parts"> | undefined,
): ReadonlySet<BenchColumn> {
  const parts = facts?.graded_parts;
  if (!parts || facts.elects_on === null) return new Set();
  return new Set(wordKeys(BENCH_COLUMN_INFO).filter((col) => parts[col] === facts.elects_on));
}

// An elected column first: the bars paint it at full accent, so a node label must print it too.
export function primaryMetric(
  metrics: ReadonlySet<BenchColumn>,
  elected: ReadonlySet<BenchColumn>,
): BenchColumn {
  const shown = wordKeys(BENCH_COLUMN_INFO).find((m) => elected.has(m) && metrics.has(m));
  if (shown) return shown;
  return wordKeys(BENCH_COLUMN_INFO).find((m) => metrics.has(m)) ?? "fitness";
}

// The bars shown: the address's `;metrics=`, else fitness and the campaign's `display_metric`.
export function shownMetrics(
  keyed: readonly BenchColumn[] | null,
  display: BenchColumn,
): ReadonlySet<BenchColumn> {
  return new Set(keyed ?? ["fitness", display]);
}

// The `;metrics=` key after *m* is toggled: never empty, and null back at the default.
export function toggledMetrics(
  m: BenchColumn,
  shown: ReadonlySet<BenchColumn>,
  display: BenchColumn,
): BenchColumn[] | null {
  const next = new Set(shown);
  if (!next.has(m)) next.add(m);
  else if (next.size > 1) next.delete(m);
  const order = wordKeys(BENCH_COLUMN_INFO);
  const keyed = order.filter((k) => next.has(k));
  const fallback = shownMetrics(null, display);
  return keyed.length === fallback.size && keyed.every((k) => fallback.has(k)) ? null : keyed;
}

export function metricLevel(
  metric: BenchColumn,
  reading: ArmReading | null | undefined,
): number | null {
  return reading?.own?.[metric]?.value ?? null;
}
