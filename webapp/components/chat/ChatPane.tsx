// The disabled controls are INTENTIONAL placeholders (`docs/specs/roadmap.md` § Host assistant): never hide them.
import { useLayoutEffect, useState } from "react";
import { useViewedCycle } from "@/lib/state/lineage";
import { openView, useViewed } from "@/lib/state/workspace";
import { NEW_CHECKIN } from "@/lib/hooks/useIngestFlow";
import { useCheckinSubject } from "@/lib/state/ingest-flow";
import { IngestComposer, useIngestItems } from "@/components/ingest/IngestConversation";
import { STOP_REASON_INFO, type HierarchyCycle } from "@/lib/api/types";
import { PipelineStack } from "@/components/pipeline/PipelineStack";
import { useCycleEvents } from "@/lib/hooks/useCycleEvents";
import {
  appendRun,
  checkinThreadKey,
  runThreadKey,
  useThread,
  type ThreadItem,
} from "@/lib/state/chat-thread";
import { Thread } from "@/components/chat/Thread";
import { LiveSegment } from "@/components/chat/LiveSegment";
import { RunCard, RunSummaryItem } from "@/components/chat/RunCard";
import { AuthCore } from "@/components/login/AuthCore";
import { useAuth } from "@/lib/state/auth";
import { Button, Pane } from "@/components/ui";

// The pane renders ONE subject's conversation: the viewed check-in's, or the viewed run's.
export function ChatPane() {
  const { status, me } = useAuth();
  const viewed = useViewed();
  const subject = useCheckinSubject();
  const runKey = viewed ? runThreadKey(viewed.address) : null;
  const threadKey =
    subject === null && runKey !== null
      ? runKey
      : checkinThreadKey(subject === null || subject === NEW_CHECKIN ? null : subject);
  const stored = useThread<HierarchyCycle>(threadKey);

  const cycle = useViewedCycle();

  // The served `attached`, NOT `isLive`, which is false at the gate. The cycle entry is frozen
  // whole on its own detach, so the ending is one served read.
  const liveCycle = cycle?.state.attached ? cycle.address : null;
  const [prevLiveCycle, setPrevLiveCycle] = useState(liveCycle);
  const [ended, setEnded] = useState<readonly HierarchyCycle[]>([]);
  if (liveCycle !== prevLiveCycle) {
    setPrevLiveCycle(liveCycle);
    // The identity check stops a cycle switch filing another cycle under this one's ending.
    // A launch withdrawn from its line, or between its line and its run, ended nothing.
    if (prevLiveCycle && !liveCycle && cycle?.address === prevLiveCycle && cycle.state.status.run_phase !== "minted") {
      // Read under a mask, the served caveat already names which.
      // The cycle's row alone: a frozen item holds none of the entries under it.
      setEnded((all) => [...all, { ...cycle, children: [] }]);
    }
  }
  // Before the paint, so no frame lacks it; an ending seen while the pane was hidden is filed as it shows.
  useLayoutEffect(() => {
    for (const run of ended) appendRun(runThreadKey(run.address), run.state.stop?.at ?? "", run);
  }, [ended]);

  const live = useCycleEvents(status === "authed" ? (viewed?.address ?? null) : null);
  const mounted: ThreadItem<HierarchyCycle>[] = [];
  if (subject === null && viewed) {
    mounted.push({
      id: "live",
      kind: "block",
      node: (
        <LiveSegment
          notices={live.notices}
          status={live.status}
          listening={live.connected && liveCycle !== null}
          decision={live.decision}
        />
      ),
    });
    // No provider is sign-in off: whoever runs it at home.
    const stop = cycle?.state.stop?.stop_reason;
    if (me && !me.provider && stop && stop !== "nothing_kept" && stop !== "rebased_to_fork" && STOP_REASON_INFO[stop].outcome === "success") {
      mounted.push({ id: "winner", kind: "block", node: <Button onClick={() => openView("leader")}>Open the winning prompt</Button> });
    }
  }
  if (subject === null && viewed) {
    mounted.push({
      id: "run-card",
      kind: "block",
      node: <RunCard />,
    });
  }
  const ingestItems = useIngestItems(stored.length === 0);
  const items: ThreadItem<HierarchyCycle>[] =
    subject === null
      ? [...stored, ...mounted]
      : [...ingestItems.head, ...stored, ...ingestItems.tail];

  return (
    <Pane className="chat-pane">
      {/* A run's alone: over a check-in its steps draw the draft's pipeline. */}
      {subject === null && viewed && status === "authed" && (
        <div className="wf-hero">
          <PipelineStack datasetName={viewed.dataset} />
        </div>
      )}

      <div className="chat-grid">
        <div className="chat-panel">
          <div className="ingest-conversation">
            {/* I4: signed out, the pane is the sign-in, never an upload no read would take. */}
            {status === "unauthed" ? (
              <AuthCore />
            ) : (
              <>
                <Thread items={items} renderRun={(cycle) => <RunSummaryItem cycle={cycle} />} />
                <IngestComposer />
              </>
            )}
          </div>
        </div>
      </div>
    </Pane>
  );
}
