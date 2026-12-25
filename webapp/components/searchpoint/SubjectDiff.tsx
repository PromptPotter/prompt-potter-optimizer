import { ReadState, Said } from "@/components/ui";
import type { CampaignPipelineResponse, Evidence } from "@/lib/api/types";
import { type ObserveConfig, promptFieldLabel } from "@/lib/derivations";
import { useConnector } from "@/lib/hooks/useConnector";
import type { OriginChanges } from "@/lib/hooks/useLeaderEvidence";
import { shownData } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { NodeSurface } from "@/components/node-surface/NodeSurface";

export function SubjectDiff({
  cfg,
  changes,
  read,
}: {
  cfg: ObserveConfig;
  changes: OriginChanges;
  read: ReadResult<Evidence>;
}) {
  return (
    <details className="subject-diff">
      <summary>
        <span className="subject-diff-label">{cfg.label}</span>
        <span className="subject-diff-changes">
          <Changes changes={changes} read={read} />
        </span>
      </summary>
      <NodeSurface
        node={null}
        point={{ origin_prompts: cfg.prompts, pipeline_overlay: {} }}
        overlay={cfg.config}
        mode="values"
        compact
      />
    </details>
  );
}

function Changes({ changes, read }: { changes: OriginChanges; read: ReadResult<Evidence> }) {
  // Not compared yet: the read's own wait or failure, or, read, a point the tree has not placed.
  if (changes === null) return <ReadState read={read} subject="the origin comparison">{() => "comparing to origin…"}</ReadState>;
  switch (changes.status) {
    case "unrecorded":
      return "no configuration is recorded to compare";
    case "unread":
      return <Said tone={changes.said.tone} label={changes.said.label} sub={changes.said.sub} detail={changes.said.detail} />;
    case "compared":
      return changes.keys.length === 0 ? (
        "identical to the origin you submitted"
      ) : (
        <>
          <ChangedLeaves keys={changes.keys} />
          <span className="l4-dim">{changes.same} keys the same</span>
        </>
      );
  }
}

type LeafKind = CampaignPipelineResponse["leaves"][string][string];

const verbatim = (key: string) => key;

// How each served kind of leaf is drawn: its mark, and its key as a person reads it.
const LEAF_VIEW: Record<LeafKind, { mark: string; named: (key: string) => string }> = {
  prompt: { mark: "✎", named: promptFieldLabel },
  shots: { mark: "✎", named: verbatim },
  config: { mark: "⚙", named: verbatim },
};

// The changed keys by node and kind, each as the pipeline serves it; one it does not serve is its bare key.
function ChangedLeaves({ keys }: { keys: readonly string[] }) {
  const nodes = Object.entries(shownData(useConnector())?.leaves ?? {});
  const changed = nodes.flatMap(([node, kinds]) =>
    Object.entries(kinds)
      .filter(([key]) => keys.includes(`${node}.${key}`))
      .map(([key, kind]) => ({ id: `${node}.${key}`, node, mark: LEAF_VIEW[kind].mark, name: LEAF_VIEW[kind].named(key) })),
  );
  const served = new Set(changed.map((leaf) => leaf.id));
  const unserved = keys.filter((key) => !served.has(key));
  const groups = new Map<string, { node: string; mark: string; names: string[] }>();
  for (const { node, mark, name } of changed) {
    const id = `${node} ${mark}`;
    groups.set(id, { node, mark, names: [...(groups.get(id)?.names ?? []), name] });
  }
  return (
    <>
      {[...groups].map(([id, { node, mark, names }]) => (
        <span key={id} className="subject-diff-group" aria-label={`${node} changed: ${names.join(", ")}`}>
          <span className="subject-diff-key" aria-hidden="true">
            {mark}
          </span>
          <span className="subject-diff-node" aria-hidden="true">
            {node}
          </span>
          <span aria-hidden="true">{names.join(", ")}</span>
        </span>
      ))}
      {unserved.length > 0 && <span className="subject-diff-group">{unserved.join(", ")}</span>}
    </>
  );
}
