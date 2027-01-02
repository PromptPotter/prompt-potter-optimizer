import { useMemo, useState } from "react";
import { Empty, Plot, ReadState, Select, type PlotLane, type SelectOption } from "@/components/ui";
import { plotAxis } from "@/lib/plot-axis";
import { fmtCompact, fmtPlotted } from "@/lib/format";
import { seriesVar } from "@/lib/theme";
import { useRead } from "@/lib/hooks/useRead";
import { read } from "@/lib/api";
import {
  type ActivityGroupBy,
  type ActivityResponse,
  type ActivityWindow,
  type MeasurandUnit,
  ACTIVITY_WINDOW_INFO,
} from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";

const START = new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", hourCycle: "h23" });

const WINDOW_ORDER = wordKeys(ACTIVITY_WINDOW_INFO);
const GROUP_BY_OPTIONS: readonly SelectOption<ActivityGroupBy>[] = [
  { value: "model", label: "By Model" },
  { value: "api_key", label: "By API Key" },
];

export function AccountActivityTab() {
  const [window, setWindow] = useState<ActivityWindow>("1d");
  const [groupBy, setGroupBy] = useState<ActivityGroupBy>("model");
  const served = useRead(read("activity", { window, group_by: groupBy }));

  return (
    <>
      <div className="activity-window-row">
        <label className="text-caps-xs" htmlFor="activity-window-select">Window</label>
        <Select
          id="activity-window-select"
          value={window}
          options={WINDOW_ORDER.map((id) => ({ value: id, label: ACTIVITY_WINDOW_INFO[id].label }))}
          onChange={setWindow}
        />
        <label className="text-caps-xs" htmlFor="activity-group-select">Color by</label>
        <Select
          id="activity-group-select"
          value={groupBy}
          options={GROUP_BY_OPTIONS}
          onChange={setGroupBy}
        />
      </div>
      <ReadState
        read={served}
        subject="activity"
        empty={(data) =>
          data.total_requests === 0 ? (
            <Empty title={`No model calls in the ${ACTIVITY_WINDOW_INFO[window].label.toLowerCase()}`}>
              Spend, requests and tokens appear here as soon as a campaign runs. Widen the window
              to look further back.
            </Empty>
          ) : null
        }
      >
        {(data) => <ActivityCharts data={data} />}
      </ReadState>
    </>
  );
}

// One plot, three lanes on the window's buckets: each a stack of the served series, read in words at the cursor.
function ActivityCharts({ data: { buckets, ...total } }: { data: ActivityResponse }) {
  const axis = useMemo(
    () => plotAxis(buckets.map((b) => ({ key: b.starts_at, label: START.format(new Date(b.starts_at)) }))),
    [buckets],
  );
  const labels = [...new Set(buckets.flatMap((b) => Object.keys(b.series)))];
  const lane = (label: string, sub: string, of: "spend" | "requests" | "tokens", unit: MeasurandUnit, fmt: (v: number) => string): PlotLane => {
    const said = (i: number) => {
      const parts = Object.entries(buckets[i]!.series).map(([name, sent]) => `${name} ${fmt(sent[of])}`);
      return `${label} from ${axis.slots[i]!.label} · ${parts.join(" · ") || "none"}`;
    };
    return {
      key: label,
      label,
      sub,
      height: 90,
      // A series a bucket holds nothing of draws blank.
      series: labels.map((name, k) => ({
        key: name,
        label: name,
        ink: seriesVar(k),
        unit,
        grain: "slot",
        mark: "stack",
        values: buckets.map((b) => b.series[name]?.[of] ?? null),
      })),
      axisLabels: of === "tokens",
      current: null,
      said,
      reading: said,
    };
  };
  return (
    <Plot
      axis={axis}
      hint="Hover, press or ← → a lane to read a bucket."
      lanes={[
        lane("Spend", total.bill, "spend", "usd", (v) => fmtPlotted("usd", v)),
        lane("Requests", total.total_requests.toLocaleString(), "requests", "none", (v) => v.toLocaleString()),
        lane("Tokens", fmtCompact(total.total_tokens), "tokens", "tokens", (v) => fmtPlotted("tokens", v)),
      ]}
    />
  );
}
