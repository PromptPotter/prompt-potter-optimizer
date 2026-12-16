import { type ArmReading, DISPLAY_METRIC_INFO, type DisplayMetric } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";

// DISPLAY only: the selector decides on its own objective (the served `elects_on`), whatever is read.

// The elected metric first: the bars paint it at full accent, so a node label must print it too.
export function primaryMetric(
  metrics: ReadonlySet<DisplayMetric>,
  elected?: DisplayMetric,
): DisplayMetric {
  if (elected && metrics.has(elected)) return elected;
  return wordKeys(DISPLAY_METRIC_INFO).find((m) => metrics.has(m)) ?? "fitness";
}

// The bars shown: the address's `;metrics=`, else fitness and the elected metric.
export function shownMetrics(
  keyed: readonly DisplayMetric[] | null,
  elected: DisplayMetric,
): ReadonlySet<DisplayMetric> {
  return new Set(keyed ?? ["fitness", elected]);
}

// The `;metrics=` key after *m* is toggled: never empty, and null back at the default.
export function toggledMetrics(
  m: DisplayMetric,
  shown: ReadonlySet<DisplayMetric>,
  elected: DisplayMetric,
): DisplayMetric[] | null {
  const next = new Set(shown);
  if (!next.has(m)) next.add(m);
  else if (next.size > 1) next.delete(m);
  const order = wordKeys(DISPLAY_METRIC_INFO);
  const keyed = order.filter((k) => next.has(k));
  const fallback = shownMetrics(null, elected);
  return keyed.length === fallback.size && keyed.every((k) => fallback.has(k)) ? null : keyed;
}

export function metricLevel(
  metric: DisplayMetric,
  reading: ArmReading | null | undefined,
): number | null {
  return reading?.own?.[metric]?.value ?? null;
}
