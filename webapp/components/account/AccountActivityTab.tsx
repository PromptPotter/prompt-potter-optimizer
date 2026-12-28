import { useMemo, useState } from "react";
import { Empty, Plot, ReadState, Select, type PlotLane, type SelectOption } from "@/components/ui";
import { plotAxis } from "@/lib/derivations";
import { fmtCompact, fmtPlotted } from "@/lib/format";
import { seriesVar } from "@/lib/theme";
import { useRead } from "@/lib/hooks/useRead";
import { read } from "@/lib/api";
import {
  type ActivityBucket,
  type ActivityGroupBy,
  type ActivityResponse,
  type ActivityWindow,
  type MeasurandUnit,
  ACTIVITY_WINDOW_INFO,
} from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";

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

// One plot, three lanes on the window's buckets: each a stack of the served series, on the served
// peak, read in words at the cursor.
function ActivityCharts({ data }: { data: ActivityResponse }) {
  const labels = data.series_labels;
  const axis = useMemo(
    () => plotAxis(data.buckets.map((_, i) => ({ key: String(i), round: null, label: String(i + 1), ahead: false }))),
    [data.buckets],
  );
  const lane = (
    title: string,
    total: string,
    unit: MeasurandUnit | "requests",
    accessor: (b: ActivityBucket) => Record<string, number>,
    peak: number | null,
  ): PlotLane => {
    const said = (i: number) => {
      const bucket = data.buckets[i];
      if (!bucket) return "";
      const parts = labels.flatMap((label) => {
        const v = accessor(bucket)[label];
        return v === undefined || v <= 0 ? [] : [`${label} ${unit === "requests" ? v.toLocaleString() : fmtPlotted(unit, v)}`];
      });
      return `${title}, bucket ${i + 1} of ${data.buckets.length} · ${parts.length > 0 ? parts.join(" · ") : "none"}`;
    };
    return {
      key: title,
      label: title,
      sub: total,
      height: 90,
      // A series a bucket holds nothing of draws blank.
      series: labels.map((label, k) => ({
        key: label,
        label,
        ink: seriesVar(k),
        unit: `${title}`,
        grain: "slot" as const,
        mark: "stack" as const,
        values: data.buckets.map((b) => accessor(b)[label] ?? null),
      })),
      ...(peak !== null && { domains: { [title]: [0, peak] as const } }),
      instead: peak === null ? <Empty className="activity-chart-empty">No data in this window</Empty> : undefined,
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
        lane("Spend", data.bill, "usd", (b) => b.series_spend, data.peak_spend_usd),
        lane("Requests", data.total_requests.toLocaleString(), "requests", (b) => b.series_requests, data.peak_requests),
        lane("Tokens", fmtCompact(data.total_tokens), "tokens", (b) => b.series_tokens, data.peak_tokens),
      ]}
    />
  );
}
