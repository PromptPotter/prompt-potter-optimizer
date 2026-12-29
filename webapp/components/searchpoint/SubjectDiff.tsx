import { useState } from "react";
import { Changed, SegmentedControl } from "@/components/ui";
import { NodeSurface } from "@/components/node-surface/NodeSurface";
import type { Change, ServedArm } from "@/lib/api/types";
import { promptFieldLabel } from "@/lib/derivations";

type State = ServedArm["changed_from"][number]["to"];

const nodeOf = (at: string) => at.slice(0, at.lastIndexOf("."));

// What a candidate changed, against the state its reader asks of (`first`, or the one there is), then its setup whole.
export function SubjectDiff({ arm, first, address }: { arm: ServedArm; first: State; address: string }) {
  const [to, setTo] = useState<State>(first);
  const states = arm.changed_from;
  const held = states.find((c) => c.to === to) ?? states[0];
  return (
    <div className="stack-6">
      {held && (
        <section className="stack-6" aria-label={`Changed from ${held.said}`}>
          <div className="subject-head">
            <span className="text-dim-sm">Changed from {held.said}</span>
            {states.length > 1 && (
              <SegmentedControl<State>
                options={states.map((c) => ({ value: c.to, label: c.to === "start" ? "Start" : "Parent", hint: `Against ${c.said}` }))}
                value={held.to}
                onChange={setTo}
                ariaLabel="Which earlier state to compare with"
              />
            )}
          </div>
          {held.changes?.length === 0 && <p className="text-dim-sm">Nothing: the two are alike.</p>}
          <ChangeList changes={held.changes ?? []} />
        </section>
      )}
      <details open={!held}>
        <summary className="text-dim-sm">{held ? "The whole setup" : "The setup you started with"}</summary>
        <NodeSurface node={null} prompts={arm.prompts ?? {}} overlay={arm.resolved_params ?? {}} address={address} compact />
      </details>
    </div>
  );
}

function ChangeList({ changes }: { changes: readonly Change[] }) {
  const spans = new Set(changes.map((c) => nodeOf(c.at))).size > 1;
  return changes.map((change) => {
    const node = nodeOf(change.at);
    const key = change.at.slice(node.length + 1);
    return (
      <div key={change.at} className="stack-4">
        <span className="text-dim-sm">
          {spans && `${node} · `}
          <strong>{change.kind === "config" ? key : promptFieldLabel(key)}</strong>
          {change.by && ` · ${change.by}`}
        </span>
        <Changed change={change} />
      </div>
    );
  });
}
