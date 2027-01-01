import { useCallback, useMemo } from "react";
import { failurePasses } from "@/lib/api/client";
import { dashboardRead, earlierStepsRead } from "@/lib/api/campaign-reads";
import { read } from "@/lib/api/reads";
import type {
  HierarchyStep,
  HierarchySteps,
  Said,
  ServedDashboard,
  WarmingDashboard,
} from "@/lib/api/types";
import { candidateOn } from "@/lib/derivations";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { reaskRead, type ReadFailure, type ReadResult } from "@/lib/read-cache";
import type { AddressRefusal } from "@/lib/address";
import { setViewState, useViewState } from "./view-state";
import { reportAddressGone, useKeys, usePick, useViewed, type GoneAddress } from "./workspace";

// Whose read failed: the viewed cycle's, chosen or followed, or with no cycle in view the reads that
// list and point at runs; a `GoneAddress` cause is the workspace's own notice, whatever is read now.
type FailureOf = "chosen" | "followed" | "listing" | GoneAddress["cause"];

const REFUSED_ADDRESS: Record<AddressRefusal, Pick<Said, "label" | "detail">> = {
  retired: {
    label: "This link is from an earlier version",
    detail: "Links of the #/c/… form no longer open: find its campaign in the list.",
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
  const keys = useKeys();
  const viewed = useViewed();
  // The pinned sample set is the viewed cycle's view key, so only its read is asked on it.
  const samples = address !== null && viewed?.address === address ? keys.samples : null;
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

// The round read: the key's, else the pick's own; null follows live.
export function useViewedRound(): number | null {
  const { dash } = useViewedDashboard();
  const picked = candidateOn(dash, usePick());
  return useKeys().round ?? picked?.reading.arm.round ?? null;
}

const RAY_WINDOW = 200;

interface TimeRay {
  steps: HierarchyStep[];
  head: ReadResult<HierarchySteps>;
  earlier: ReadResult<HierarchySteps>;
  hasMore: boolean;
  loadOlder: () => void;
}

// The viewed cycle's steps: a head window the feed moves, then pages asked one by one.
export function useTimeRay(): TimeRay {
  const unit = useViewed()?.address ?? null;
  const head = useRead(unit ? read("hierarchy-steps", { address: unit, limit: RAY_WINDOW }) : null);
  const headWindow = shownData(head);
  // The pages ride the cursor the head had when first paged, so a moving head never slides them.
  const paged = useViewState(unit, "paging");
  const own = paged.anchor !== null ? paged : null;
  const anchor = own?.anchor ?? null;
  const earlierAsk = unit && anchor ? earlierStepsRead(unit, RAY_WINDOW, anchor, { pages: paged.pages }) : null;
  const earlier = useRead(earlierAsk);
  const earlierId = earlierAsk?.id ?? null;
  const earlierWindow = shownData(earlier);
  // A head that moved past the anchor meets the pages through one bridge: the steps before it,
  // back to the newest one a page shows.
  const newest = earlierWindow?.steps.at(-1)?.address ?? null;
  const headCursor = headWindow?.cursor_prev ?? null;
  const bridged = unit && anchor && newest && headCursor && headCursor !== anchor;
  const bridge = useRead(bridged ? earlierStepsRead(unit, RAY_WINDOW, headCursor, { newerThan: newest }) : null);
  const bridgeSteps = bridged ? shownData(bridge)?.steps : undefined;
  const cursor = own ? (earlierWindow?.cursor_prev ?? null) : (headWindow?.cursor_prev ?? null);
  const earlierStatus = earlier.status;
  const loadOlder = useCallback(() => {
    // The same pages asked again re-ask the read; one more page names a new one.
    if (earlierStatus === "failed") {
      if (earlierId !== null) reaskRead(earlierId);
    } else if (earlierStatus === "loading" || cursor === null) return;
    else if (own) setViewState(unit, { paging: { anchor: own.anchor, pages: own.pages + 1 } });
    else setViewState(unit, { paging: { anchor: cursor, pages: 1 } });
  }, [earlierStatus, earlierId, cursor, own, unit]);

  const earlierSteps = earlierWindow?.steps;
  const headSteps = headWindow?.steps;
  const steps = useMemo(
    () => [...(earlierSteps ?? []), ...(bridgeSteps ?? []), ...(headSteps ?? [])],
    [earlierSteps, bridgeSteps, headSteps],
  );
  return { steps, head, earlier, hasMore: cursor !== null, loadOlder };
}
