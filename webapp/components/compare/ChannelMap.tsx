import { useCallback, useMemo, useState } from "react";
import type { HierarchyCampaign, HierarchyCandidate } from "@/lib/api/types";
import { candidateSubject, readingPath } from "@/lib/api/reads";
import {
  Forest,
  type CladogramChannel,
  type CladogramCtx,
} from "@/components/candidates/Forest";
import type { RoundNodePos } from "@/components/candidates/lineage-tree";
import { Empty, Loading, ReadState } from "@/components/ui";
import { shownData } from "@/lib/hooks/useRead";
import { useSeededOnce } from "@/lib/hooks/useSeededOnce";
import { useChannelView, useCompareSelection } from "@/lib/state/compare-selection";
import { nodeOverlays, pathCampaign, type CompareItem } from "@/lib/derivations";
import { LINEAGE_WARMING } from "@/lib/state/lineage";
import { fmtUnit } from "@/lib/format";
import { cycleAddressOf, encodeCyclePath } from "@/lib/ids";
import { channelInk, useChannelTree, useInvalidated } from "./channel-hooks";

export function ChannelMap({
  item,
  run,
  points,
}: {
  item: CompareItem;
  run: HierarchyCampaign | null;
  points: readonly CladogramChannel[];
}) {
  const { reading, subject } = item;
  const own = channelInk(item, points);
  const tree = useChannelTree(run);
  const { index, rootPath } = tree;
  const { selected, select: setSelected } = useChannelView(item, index);
  const invalidated = useInvalidated(index);
  const root = shownData(tree.read);
  const [expanded, setExpanded] = useState<ReadonlySet<string>>(() => new Set());
  const [whole, setWhole] = useState(false);

  // The channel's own campaign, its reading's at any depth; an unread channel's is the campaign its subject names.
  const campaign = useMemo(
    () => (reading ? pathCampaign(index, readingPath(reading)) : root),
    [reading, index, root],
  );
  const { valueByKey } = useMemo(() => nodeOverlays(campaign, "fitness"), [campaign]);

  const viewedKey = useMemo(
    () => (reading ? encodeCyclePath(readingPath(reading)) : null),
    [reading],
  );
  const laneKeys = useMemo(() => {
    if (!campaign) return [];
    const lanes = new Set(campaign.children.map((c) => c.address));
    const keys = [...new Set(points.map((p) => cycleAddressOf(p.address)).filter((c) => lanes.has(c)))];
    return keys.length > 0 ? keys : [campaign.facts.root];
  }, [campaign, points]);
  // Compared as a string: `points` is rebuilt every evidence fetch, and re-seeding would drop opened lanes.
  // `expanded` only: clearing the selection here leaves the head picker lit on nothing.
  useSeededOnce(laneKeys.join("~"), () => setExpanded(new Set(laneKeys)));

  const onLaneActivate = useCallback((key: string) => {
    setExpanded((prev) => {
      const next = new Set(prev);
      if (!next.delete(key)) next.add(key);
      return next;
    });
  }, []);

  const ctx = useMemo<CladogramCtx>(
    () => ({
      viewedKey,
      channels: points,
      clip: whole ? null : own,
      invalidated,
      isPicked: (n: RoundNodePos) => n.candKey === selected?.address,
      // The served node, not a lane lookup: a fork-contributed attempt is indexed under the fork's lane.
      onPickCandidate: (n: RoundNodePos) => setSelected(n.node === selected ? null : n.node),
    }),
    [viewedKey, selected, setSelected, points, own, whole, invalidated],
  );

  if (rootPath.length === 0) {
    return <Empty>This campaign has no branch in the registry to map.</Empty>;
  }
  // Null until the read stands, or while it stands without the channel's cycle: warming, never an empty frame.
  if (campaign === null) {
    return (
      <ReadState read={tree.read} subject="this campaign’s lineage">
        {() => <Loading>{LINEAGE_WARMING}</Loading>}
      </ReadState>
    );
  }
  return (
    <div className="cmp-channel-map">
      {own && (
        <p className="cmp-map-scope">
          <span className="l4-dim">
            {whole
              ? "The whole campaign — everything after this point too."
              : "How this point came to be — the family up to it, and no further."}
          </span>
          <button type="button" className="cmp-link" onClick={() => setWhole((v) => !v)}>
            {whole ? "Cut to this point" : "Show the whole campaign"}
          </button>
        </p>
      )}
      {selected && <ArmedActions armed={selected} subject={subject} />}
      <Forest
        tree={campaign}
        valueByKey={valueByKey}
        metric="fitness"
        expanded={expanded}
        onLaneActivate={onLaneActivate}
        ctx={ctx}
      />
    </div>
  );
}

function ArmedActions({ armed, subject }: { armed: HierarchyCandidate; subject: string }) {
  const { hasSubject, addSubject, replace } = useCompareSelection();
  const { reading } = armed.facts;
  const fitness = reading.own?.fitness?.value ?? null;
  const next = candidateSubject(armed.address);
  if (next === subject) return null;
  const already = hasSubject(next);
  return (
    <p className="cmp-armed">
      <strong>{armed.label}</strong>
      <span className="l4-dim">
        {" "}
        R{reading.arm.round} · {fmtUnit("score", fitness)}
      </span>
      {fitness === null && (
        <span className="l4-dim">nothing scored here yet — it reads as unmeasured</span>
      )}
      <button
        type="button"
        className="cmp-button"
        disabled={next === subject}
        onClick={() => replace(subject, next)}
      >
        Move this channel here
      </button>
      <button
        type="button"
        className="cmp-button"
        disabled={already}
        onClick={() => addSubject(next)}
      >
        {already ? "Already a channel" : "Compare — add as a channel"}
      </button>
    </p>
  );
}
