import type { PlotSeries } from "@/components/ui";
import type { Chart } from "@/lib/address";
import { CANDIDATE_SERIES_WORDS, type CandidateSeries, type Estimate, type ServedDashboard } from "@/lib/api/types";
import { liftOf, stepsOf } from "@/lib/derivations";
import { fmtPlotted, PLACEHOLDER } from "@/lib/format";
import type { useSteps } from "@/lib/hooks/useSteps";
import type { PlotAxis } from "@/lib/plot-axis";
import { seriesVar } from "@/lib/theme";
import type { ArmBar, CandidateBar } from "@/lib/types";

// What the plot draws, and each value as its reading says it.
type ScoreSeries = PlotSeries & { said: readonly (string | null)[] };

type Level = Pick<Estimate, "value" | "text"> & Partial<Pick<Estimate, "point" | "ci_lo" | "ci_hi">>;

// The score row's series off the served figures, in draw order, one value a bar: no reading is a blank, never 0. On
// picked questions only the bars read on them stand; under a formula, its bar beside the run's own.
export function scoreSeries({
  dash,
  views,
  chart,
  answered,
  pins,
}: {
  dash: ServedDashboard;
  views: readonly CandidateBar[];
  chart: Chart;
  // Whether the lineage answers the chart's formula yet.
  answered: boolean;
  pins: readonly { address: string; ink: string }[];
}): ScoreSeries[] {
  const unit = dash.line.find((c) => c.reading.own?.fitness)?.reading.own?.fitness?.unit ?? "rate";
  const column = (levelOf: (v: ArmBar) => Level | null | undefined) => {
    const levels = views.map((v) => (v.reading === null ? null : (levelOf(v) ?? null)));
    return {
      unit,
      grain: "slot" as const,
      values: levels.map((l) => l?.value ?? null),
      texts: levels.map((l) => l?.point ?? null),
      said: levels.map((l) => l?.text ?? null),
      lo: levels.map((l) => l?.ci_lo ?? null),
      hi: levels.map((l) => l?.ci_hi ?? null),
    };
  };
  // *read*: how many questions a series reads on, where its legend says it.
  const words = (key: CandidateSeries, read: number | null = null) => {
    const { label, sentence } = CANDIDATE_SERIES_WORDS[key];
    return { key, label: read === null ? label : `${label} (${read})`, hint: sentence };
  };
  const bar = {
    mark: "bar" as const,
    // The bars of no round's winner.
    light: views.map((v) => v.reading !== null && !v.node.facts.selected),
  };
  const fitness = {
    key: "fitness",
    label: dash.level_label ?? PLACEHOLDER,
    named: false,
    ink: "var(--color-accent)",
    ...bar,
    hollow: views.map((v) => v.reading?.partial_panel === true),
    ...column((v) => v.reading.own?.fitness),
  };
  const measured = (sr: ScoreSeries) => sr.values.some((v) => v !== null);
  if (chart.samples !== null) {
    const overlap: ScoreSeries = { ...words("overlap", chart.samples.length), ink: "var(--color-overlap)", ...bar, ...column((v) => v.overlap) };
    return [overlap].filter(measured);
  }
  const asked = chart.lens !== null && answered;
  const scored: ScoreSeries[] = asked
    ? [
        { ...fitness, label: "as run", named: true, light: undefined },
        { ...words("mask"), ink: "var(--series-counterfactual)", mark: "bar", ...column((v) => v.node.facts.lens_value) },
      ]
    : [
        fitness,
        {
          ...words("reference"),
          ink: "var(--color-text-primary)",
          mark: "tick",
          ...column((v) => {
            const lift = liftOf(v.reading.vs_reference);
            return lift?.rate_a == null || lift.measurand.key !== dash.graded_parts?.fitness ? null : { value: lift.rate_a, text: lift.rate_a_text };
          }),
        },
      ];
  const drawn: ScoreSeries[] = [
    ...scored,
    { ...words("bench", dash.bench_line_n), ink: "var(--color-success)", mark: "point", filled: true, beside: "before", ...column((v) => v.bench?.level) },
    { ...words("verify"), ink: "var(--color-success)", mark: "point", beside: "after", ...column((v) => v.verify?.level) },
    {
      ...words("cached"),
      ink: "var(--color-cache)",
      mark: "line",
      dashed: true,
      ...column(({ reading: { samples } }) =>
        !chart.cached || samples.cached_share === null ? null : { value: samples.cached_share, text: fmtPlotted("rate", samples.cached_share) },
      ),
      unit: "rate",
    },
    // A pin in the table's ink, on its own bar: a mark, never a second value.
    ...pins.map(({ address, ink }): ScoreSeries => {
      const label = views.find((v) => v.key === address)?.label;
      const own = column((v) => (v.key === address ? v.reading.own?.fitness : null));
      return { key: `pin:${address}`, label: `pinned ${label}`, ink, mark: "point", ...own, lo: undefined, hi: undefined };
    }),
  ];
  return drawn.filter(measured);
}

// The cost rows, one per served kind in served order, its ink its place. Per round: the round's
// bill, a stacked band across its candidates. Per candidate: each arm's own bill as served (none
// filed is unknown, never $0; a served 0 is a measured zero), and beside them the round's remainder
// as its own outlined mark: the calls its arms share are the round's, split nowhere. A slot of no
// arm holds no bill, so none is unknown there.
export function costSeries(dash: ServedDashboard, axis: PlotAxis, perCandidate: boolean): PlotSeries[] {
  const { rounds, series } = dash.spend_by_round;
  const kind = (k: number, label: string) => ({ key: `cost-${k}`, label, ink: seriesVar(k), unit: "usd" as const, mark: "stack" as const });
  if (!perCandidate) {
    return series.map((sr, k) => ({
      ...kind(k, sr.label),
      grain: "band",
      values: axis.bands.map(({ band }) => sr.billed_usd[rounds.indexOf(band)] ?? null),
    }));
  }
  const own = axis.slots.map(({ key }) => dash.line.find((c) => c.address === key) ?? null);
  const rest = axis.bands.map(({ band }) => dash.rounds.find((r) => r.round === band)?.remainder ?? null);
  return [
    ...series.map((sr, k) => ({
      ...kind(k, sr.label),
      grain: "slot" as const,
      values: own.map((bill) => bill?.spend?.billed_usd[k] ?? null),
      unknown: own.map((bill) => bill !== null && !bill.spend),
    })),
    {
      key: "cost-remainder",
      label: "for the whole round",
      hint: "What a round paid that belongs to no single candidate: the calls they share, and questions asked again of an earlier prompt.",
      ink: "var(--color-text-secondary)",
      unit: "usd",
      grain: "band",
      mark: "bar",
      outline: true,
      // The served bill's kinds, stacked into the one mark the round draws.
      values: rest.map((r) => (r ? r.billed_usd.reduce((a, b) => a + b, 0) : null)),
    },
  ];
}

// The time row: what each of the optimizer's steps took in each round, stacked, in its ink.
export function timeSeries(dash: ServedDashboard, axis: PlotAxis, { ids, inkOf, nameOf }: ReturnType<typeof useSteps>): PlotSeries[] {
  return ids.map((id) => ({
    key: `time-${id}`,
    label: nameOf(id),
    ink: inkOf(id),
    unit: "seconds",
    grain: "band",
    mark: "stack",
    values: axis.bands.map(({ band }) => stepsOf(dash, band).find((s) => s.node === id)?.seconds ?? null),
  }));
}
