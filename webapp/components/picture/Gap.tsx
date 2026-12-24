// The space before a round, opened: the optimizer's calls in the order they were made, each as long as it took.

import { useMemo } from "react";
import type { NodeOutput } from "@/lib/api/types";
import { nodeKey } from "@/lib/address";
import { fmtSecs } from "@/lib/format";
import { useRoundNodes } from "@/lib/hooks/useRoundNodes";
import { openDoc, useOpenDoc } from "@/lib/state/workspace";
import { cx } from "@/lib/cx";
import type { Scene } from "./useScene";

// What came out of one call, in the model's own words: the change asked for, or each candidate's reason.
function gist({ reply, error }: NodeOutput): string | null {
  if (error) return error;
  if (reply?.kind === "potter.l1_critique") return reply.said.priority_fix;
  return reply?.kind === "potter.l1_generate" ? reply.said.variants.map((v) => v.mechanism).filter(Boolean).join(" / ") : null;
}

export function Gap({ scene, round }: { scene: Scene; round: number }) {
  const { nodes, showsCurrent } = useRoundNodes(round);
  const open = useOpenDoc();
  const calls = useMemo(() => {
    const all = Object.entries(nodes).flatMap(([node, own]) => own.map((block) => ({ node, block })));
    const most = Math.max(...all.map((c) => c.block.duration_s ?? NaN).filter(Number.isFinite), 1e-9);
    return all.sort((a, b) => a.block.timestamp.localeCompare(b.block.timestamp)).map((c) => ({ ...c, share: c.block.duration_s === null ? null : c.block.duration_s / most }));
  }, [nodes]);
  const active = showsCurrent ? (scene.dash?.active ?? null) : null;
  return (
    <ol className="calls" aria-label={`What the optimizer did before round ${round}`}>
      {calls.map(({ node, block, share }) => {
        const key = nodeKey({ id: node, scope: "optimizer" });
        return (
          <li key={block.call_id}>
            <button type="button" className={cx(open?.kind === "node" && open.key === key && "is-on")} onClick={() => openDoc("node", key)}>
              <b>{node.replaceAll("_", " ")}</b>
              <small>{fmtSecs(block.duration_s)}{block.output.error ? " · failed" : ""}</small>
              <span className={block.output.error ? "is-wrong" : undefined}>{gist(block.output)}</span>
              {share !== null && <i style={{ transform: `scaleX(${share})` }} />}
            </button>
          </li>
        );
      })}
      {active && <li className="is-live" role="status"><b>{active.node.replaceAll("_", " ")}</b> <small>at work</small></li>}
      {calls.length === 0 && !active && <li className="quiet">{round === 0 ? "The start needed no optimizer." : "No model was called here."}</li>}
    </ol>
  );
}
