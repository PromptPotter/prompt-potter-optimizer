import { NodeSurface } from "@/components/node-surface/NodeSurface";
import type { Change, CommandPayloads, InnerCampaignOutline, RunElements, ServedArm } from "@/lib/api/types";
import { candidateAt, changesSaid, elementId, heldBy, interiorNodes, withField } from "@/lib/derivations";
import type { Against } from "@/lib/hooks/useComparables";
import { useScopedPipeline } from "@/lib/hooks/useConnector";
import { useElements } from "@/lib/hooks/useElements";
import { useLeaderRoster } from "@/lib/hooks/useLeaderEvidence";
import { useNewCandidate } from "@/lib/hooks/useNewCandidate";
import { useSteps } from "@/lib/hooks/useSteps";
import { useViewedLineage } from "@/lib/state/lineage";
import { navigate, useViewed } from "@/lib/state/workspace";
import { ElementBox, type Drawn, type Row } from "./ElementBox";
import type { PartProps } from "./Part";
import s from "./elements.module.css";

// What a candidate is made of: each element and setting the run knows, as it has it, then each it changed that the
// run's read names not yet.
export function rowsOf(run: RunElements | null, at: string, changes: readonly Change[]): Row[] {
  const own = new Map(heldBy(run, at).map((h) => [elementId(h.element), h.text]));
  const changed = new Map(changes.map((c) => [c.at, c]));
  const known = (run?.elements ?? []).map((element): Row => {
    const id = elementId(element);
    return { id, node: element.node, key: element.key, element, text: own.get(id) ?? null, change: changed.get(id) ?? null };
  });
  const named = new Set(known.map((r) => r.id));
  const strays = changes.filter((c) => !named.has(c.at)).map((change): Row => {
    const [node = "", ...key] = change.at.split(".");
    return { id: change.at, node, key: key.join("."), element: null, text: null, change };
  });
  return [...known, ...strays].filter((r) => r.text !== null || r.change !== null);
}

export function useDrawn(cycle: string, arm: ServedArm): Drawn {
  const run = useElements([cycle]).get(cycle) ?? null;
  const { inkOf } = useLeaderRoster();
  const foreign = useViewed()?.address !== cycle;
  return { run, at: arm.address, inkOf, foreign, next: useNewCandidate() };
}

// What a candidate runs, each step of it or the one *node*, in the view every node has: its settings, open for the one
// node alone, and its prompt, both edited into the fork *onEdit* opens. Held `against` another, what it has otherwise
// says so, and a changed text is read there instead. Several steps stand one under the other, each folded where nothing
// changed in it.
export function CandidateElements({
  cycle,
  arm,
  against,
  node: only,
  onEdit,
}: {
  cycle: string;
  arm: ServedArm;
  against: Against | null;
  node?: string | undefined;
  onEdit: ((node: string, start: CommandPayloads["open-fork-draft"]["start"]) => void) | undefined;
}) {
  const { pipeline } = useScopedPipeline("target", arm.address);
  const { nameOf } = useSteps("target", cycle);
  const drawn = useDrawn(cycle, arm);
  const changes = against?.changes ?? [];
  const rows = rowsOf(drawn.run, arm.address, changes);
  const steps = only ? [only] : interiorNodes(pipeline?.view).flatMap(({ id }) => (pipeline?.node_config_schema[id]?.length ? [id] : []));

  const step = (node: string) => {
    const own = rows.filter((r) => r.node === node);
    const ofKind = (kind: Change["kind"]) => own.filter((r) => (r.element?.kind ?? r.change?.kind) === kind);
    const line = (row: Row, given?: PartProps) => <ElementBox key={row.id} row={row} drawn={drawn} {...(given && { given })} />;
    return (
      <div>
        {ofKind("config").map((row) => row.change && line(row))}
        <NodeSurface
          id={node}
          address={arm.address}
          prompts={arm.prompts ?? {}}
          told={{
            lost: ofKind("prompt").flatMap((r) => (r.change ? [r.key] : [])),
            line: (key, given) => {
              const row = ofKind("prompt").find((r) => r.key === key);
              return row && line(row, given);
            },
          }}
          folded={only ? undefined : String(arm.resolved_params?.[node]?.["model"] ?? "")}
          onApply={onEdit && (({ config }) => config && onEdit(node, { config }))}
          onPrompt={onEdit && ((_, field, text) => onEdit(node, { origin_prompts: { [node]: { fields: withField(arm.prompts?.[node]?.fields ?? {}, field, text) } } }))}
        />
        {ofKind("shots").map((row) => line(row))}
      </div>
    );
  };

  return (
    <>
      {against && changes.length === 0 && (
        <p className="text-dim-sm">{against.changes ? `Nothing changed from ${against.said}: the two are alike.` : `The texts of ${against.said} cannot be read here.`}</p>
      )}
      {steps.length === 1
        ? step(steps[0]!)
        : steps.map((node) => {
            const said = changesSaid(changes.filter((c) => c.at.startsWith(`${node}.`)));
            return (
              <details key={node} className="fold" open={against === null || said !== ""}>
                <summary>
                  {nameOf(node)} <span className="text-dim-sm">{against && (said || `as in ${against.said}`)}</span>
                </summary>
                {step(node)}
              </details>
            );
          })}
      {!only && <InnerRuns at={arm.address} />}
    </>
  );
}

// The campaigns one candidate of a self-optimization ran, each opened by its name.
function InnerRuns({ at }: { at: string }) {
  const { index } = useViewedLineage();
  const campaigns: readonly InnerCampaignOutline[] = candidateAt(index, at)?.children ?? [];
  if (campaigns.length === 0) return null;
  return (
    <details className="fold">
      <summary>
        Runs inside it <span className="text-dim-sm">{campaigns.length}</span>
      </summary>
      <ul className="stack-4">
        {campaigns.map(({ address, label, status, children: cycles }) => (
          <li key={address} className={s.chips}>
            <button type="button" className={`quiet-btn ${s.name}`} onClick={() => navigate({ campaign: address }, { resume: true })}>
              {label}
            </button>
            <span className="text-dim-sm">{[status.label, ...cycles.slice(-1).map((c) => `${c.facts.rounds_closed} rounds`)].join(" · ")}</span>
          </li>
        ))}
      </ul>
    </details>
  );
}
