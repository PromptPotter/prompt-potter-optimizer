import { memo } from "react";
import { Bar } from "react-chartjs-2";
import type { ChartOptions } from "chart.js";
import { CHART_DEFAULTS, ensureChartRegistered } from "@/lib/chart";
import { seriesColor, useThemeVersion } from "@/lib/theme";
import { ChartReading, Empty, Pane, ReadState, useChartReading } from "@/components/ui";
import { useViewedDashboard } from "@/lib/state/poll";

ensureChartRegistered();

// How the bill splits by round, as served (`SpendByRound`); the bill itself is the masthead's SPEND.
export const SpendPane = memo(function SpendPane() {
  const { dash, read } = useViewedDashboard();
  useThemeVersion();
  const spend = dash?.spend_by_round;
  const rounds = spend?.rounds ?? [];
  const { at, events, frame } = useChartReading(rounds.length);

  const labels = rounds.map(String);
  // A kind's ink is its place in the served order, every kind served.
  const datasets = (spend?.series ?? []).map((s, ink) => ({
    label: s.label,
    data: s.billed_usd,
    backgroundColor: seriesColor(ink),
    borderWidth: 0,
  }));

  const options: ChartOptions<"bar"> = {
    ...CHART_DEFAULTS,
    ...events,
    plugins: {
      legend: { display: true, labels: { boxWidth: 10, font: { size: 10 } } },
    },
    scales: {
      x: { stacked: true, ticks: { font: { size: 9 } }, grid: { display: false } },
      y: { stacked: true, ticks: { font: { size: 9 } } },
    },
  };

  const readings = spend?.readings ?? [];
  // The served sentence where nothing billed: an empty axis says nothing.
  return (
    <Pane>
      <ReadState
        read={read}
        subject="this run’s spend"
        empty={({ spend_by_round: { empty } }) => (empty === null ? null : <Empty>{empty}</Empty>)}
      >
        {() => (
          <div>
            <div className="chart-frame" {...frame}>
              <Bar
                data={{ labels, datasets }}
                options={options}
                aria-label="Spend per round, stacked by the buckets that round carried"
              />
            </div>
            <ChartReading hint="Hover, tap or press ← → on the chart to read a round's bill.">
              {at === null ? null : (readings[at] ?? null)}
            </ChartReading>
          </div>
        )}
      </ReadState>
    </Pane>
  );
});
