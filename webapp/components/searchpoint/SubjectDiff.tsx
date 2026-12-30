import { useState } from "react";
import { AuthorMark } from "@/components/setting/AuthorMark";
import { ChangeList } from "@/components/setting/Changed";
import { SegmentedControl } from "@/components/ui";
import { NodeSurface } from "@/components/node-surface/NodeSurface";
import type { ServedArm } from "@/lib/api/types";

type State = ServedArm["changed_from"][number]["to"];

// What a candidate changed, against the state its reader asks of (`first`, or the one there is), then its setup whole.
export function SubjectDiff({ arm, first, address }: { arm: ServedArm; first: State; address: string }) {
  const [to, setTo] = useState<State>(first);
  const states = arm.changed_from;
  const held = states.find((c) => c.to === to) ?? states[0];
  return (
    <div className="stack-6">
      {/* The start itself is held against nothing: who wrote it is all it says. */}
      {held?.said === null && held.written && <p className="text-dim-sm">The start <AuthorMark by={held.written} /></p>}
      {held?.said != null && (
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
          <ChangeList changes={held.changes ?? []} written={held.written} />
        </section>
      )}
      <details open={held?.said == null}>
        <summary className="text-dim-sm">{held?.said != null ?"The whole setup" : "The setup you started with"}</summary>
        <NodeSurface node={null} prompts={arm.prompts ?? {}} overlay={arm.resolved_params ?? {}} address={address} compact />
      </details>
    </div>
  );
}
