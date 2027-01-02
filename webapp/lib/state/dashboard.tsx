import { useMemo } from "react";
import { failurePasses } from "@/lib/api/client";
import { dashboardRead } from "@/lib/api/campaign-reads";
import type { Said, ServedDashboard, WarmingDashboard } from "@/lib/api/types";
import { shownData, useRead } from "@/lib/hooks/useRead";
import type { ReadFailure, ReadResult } from "@/lib/read-cache";
import type { AddressRefusal } from "@/lib/address";
import { useAskedChart } from "./chart";
import { reportAddressGone, useViewed, type GoneAddress } from "./workspace";

// Whose read failed: the viewed cycle's, chosen or followed, or with no cycle in view the reads that
// list and point at runs; a `GoneAddress` cause is the workspace's own notice, whatever is read now.
type FailureOf = "chosen" | "followed" | "listing" | GoneAddress["cause"];

const REFUSED_ADDRESS: Record<AddressRefusal, Pick<Said, "label" | "detail">> = {
  retired: {
    label: "This link is from an earlier version",
    detail: "Links of that version no longer open: find its campaign in the list.",
  },
  malformed: {
    label: "This link opens nothing",
    detail: "Its address is not one this version reads.",
  },
};

// The CONNECTION's own row, never the run's (that is the served `dash.said`): the one `Said` the
// client makes, off the failed read itself, else off a feed that is *lost*. Only a transient failure is the server unreachable;
// an answered refusal says its own sentence, and one that passes is asked again. A 404 says a
// campaign is gone on the viewed cycle's read alone, and the run is returned to only off a pin
// (`workspace.tsx::reportAddressGone`): a followed run gone stays in view until the pointer moves.
export function connectionSaid(failure: ReadFailure | null, of: FailureOf, lost: boolean): Said | null {
  if (of === "retired" || of === "malformed") {
    return { key: "address_refused", tone: "attention", value: null, sub: null, ...REFUSED_ADDRESS[of] };
  }
  const gone = failure?.kind === "gone" && of !== "listing";
  if (of === "gone" || gone) {
    return {
      key: "address_gone",
      tone: "attention",
      label: "Nothing stands at this address",
      value: null,
      sub: "what a deleted campaign measured stays in the archive",
      detail: `It was deleted, its store was reset, or the address is not a run's.${of === "followed" ? "" : " Returning to the active run."}`,
    };
  }
  const row = { key: "connection_lost", tone: "danger", value: null, sub: null } as const;
  if (failure === null) {
    const detail = "Reconnecting — what this page shows may have moved on since.";
    return lost ? { ...row, label: "Live updates lost", detail } : null;
  }
  const offline = failure.kind === "transient";
  return {
    ...row,
    label: offline ? "PromptPotter API unreachable" : failure.message,
    detail: !failurePasses(failure.kind)
      ? null
      : offline
        ? "Reconnecting — check the server is running."
        : "Retrying automatically.",
  };
}

interface CycleDashboard {
  read: ReadResult<ServedDashboard>;
  // The read's body, or the unit's last one while another sample set loads; null once the unit is gone.
  dash: ServedDashboard | null;
  isLive: boolean;
}

// A cycle's dashboard: every caller naming one unit shares one read, re-asked when the
// feed says its store moved.
export function useDashboard(address: string | null): CycleDashboard {
  const chart = useAskedChart();
  const viewed = useViewed();
  // A chart's questions are asked of the viewed cycle alone.
  const samples = viewed?.address === address ? chart.samples : null;
  const read = useRead<ServedDashboard, ServedDashboard | WarmingDashboard>(
    address
      ? { ...dashboardRead(address, samples), onGone: () => reportAddressGone(address) }
      : null,
  );
  const gone = read.status === "failed" && read.failure.kind === "gone";
  const dash = gone ? null : shownData(read);
  const isLive = dash?.live === true;
  return useMemo(() => ({ read, dash, isLive }), [read, dash, isLive]);
}

export function useViewedDashboard(): CycleDashboard {
  return useDashboard(useViewed()?.address ?? null);
}
