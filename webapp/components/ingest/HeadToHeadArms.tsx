import {
  headToHeadPriceRead,
  optimizerRosterRead,
  type HeadToHeadPlan,
  type StartCheckinOptions,
} from "@/lib/api";
import type { ManifestNodeOverlay, OptimizerSetup } from "@/lib/api/types";
import { fmtDuration, fmtUsd } from "@/lib/format";
import { useRead } from "@/lib/hooks/useRead";
import { Button, CommitInput, ReadState, SegmentedControl } from "@/components/ui";
import { KnobItem, knobGroups } from "@/components/pipeline/NodeKnobsPanel";

/** One arm as declared: what it runs unlike the setup above, and nothing else. */
export interface ArmDraft {
  key: string;
  optimizer: string;
  // Sparse: a knob sits here only while this arm runs it unlike the setup.
  nodes: Record<string, ManifestNodeOverlay>;
}

export interface HeadToHeadDraft {
  id: string;
  arms: ArmDraft[];
}

const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

const optimizationOf = (a: ArmDraft) => ({
  optimizer: a.optimizer,
  ...(Object.keys(a.nodes).length > 0 ? { nodes: a.nodes } : {}),
});

// No arm is one campaign; arms carry the launch's bound as the one budget each arm runs.
export function startOptions(launch: StartCheckinOptions, h2h: HeadToHeadDraft): StartCheckinOptions {
  if (h2h.arms.length === 0) return launch;
  return {
    head_to_head: {
      head_to_head_id: h2h.id,
      arms: h2h.arms.map((a) => ({ arm_key: a.key, optimization: optimizationOf(a) })),
      ...(launch.budget ? { budget: launch.budget } : {}),
    },
  };
}

// What Start would mint, as the price read asks it: one replicate, the launch's bound the one
// budget point; none under two arms, which mint no head-to-head.
export function pricePlan(
  dataset: string,
  launch: StartCheckinOptions,
  h2h: HeadToHeadDraft,
): HeadToHeadPlan | null {
  if (h2h.arms.length < 2) return null;
  return {
    head_to_head_id: h2h.id,
    dataset_name: dataset,
    arms: Object.fromEntries(h2h.arms.map((a) => [a.key, optimizationOf(a)])),
    replicates: 1,
    budgets: { point: launch.budget ?? {} },
  };
}

// The one figure a head-to-head has before it spends: dollars and wall clock, each arm's refusal.
function ArmsPrice({ plan }: { plan: HeadToHeadPlan }) {
  const priced = useRead(headToHeadPriceRead(plan));
  return (
    <ReadState read={priced} subject="what these arms cost" className="mech-empty">
      {(price) => (
        <div className="mech-row-desc" aria-label="Head-to-head price">
          <p>
            {price.usd === null ? "Unpriced: an arm's optimizer has no round here" : fmtUsd(price.usd)}
            {" · "}
            {price.wall_clock_s === null ? "wall clock unknown" : fmtDuration(price.wall_clock_s)}
          </p>
          {price.arms
            .filter((a) => a.refused !== null)
            .map((a) => (
              <p key={a.arm_key}>
                {a.arm_key}: {a.refused}
              </p>
            ))}
        </div>
      )}
    </ReadState>
  );
}

// In the plan's key grammar (`head_to_head_plan.py::_Key`), so a default arm prices.
function nextKey(base: string, arms: ArmDraft[]): string {
  const taken = new Set(arms.map((a) => a.key));
  let key = base;
  for (let n = 2; taken.has(key); n += 1) key = `${base}_${n}`;
  return key;
}

// *patch* laid on the arm, kept sparse: a knob set back to the setup's value leaves the arm.
function moved(
  arm: ArmDraft,
  patch: Record<string, ManifestNodeOverlay>,
  groups: ReturnType<typeof knobGroups>,
) {
  let nodes = arm.nodes;
  for (const [node, { config }] of Object.entries(patch)) {
    const rows = groups.find((g) => g.node === node)?.knobs;
    const held = Object.entries({ ...nodes[node]?.config, ...config }).filter(([key, value]) => {
      const row = rows?.find((k) => k.key === key);
      return row === undefined || !same(row.value, value);
    });
    const rest = Object.entries(nodes).filter(([n]) => n !== node);
    nodes = Object.fromEntries(
      held.length > 0 ? [...rest, [node, { config: Object.fromEntries(held) }]] : rest,
    );
  }
  return { ...arm, nodes };
}

function ArmKnobs({
  arm,
  setup,
  onArm,
}: {
  arm: ArmDraft;
  setup: OptimizerSetup;
  onArm: (arm: ArmDraft) => void;
}) {
  const count = Object.values(arm.nodes).reduce((n, o) => n + Object.keys(o.config).length, 0);
  const groups = knobGroups(setup);
  return (
    <details className="mech-all">
      <summary>
        Knobs <small>{count === 0 ? "as the setup above" : `${count} moved`}</small>
      </summary>
      <ul className="mech-list">
        {groups.flatMap((g) =>
          g.knobs.map((knob) => {
            const own = arm.nodes[g.node]?.config;
            const runs = own !== undefined && knob.key in own ? own[knob.key] : knob.value;
            const onChange = (patch: Record<string, ManifestNodeOverlay>) =>
              onArm(moved(arm, patch, groups));
            return (
              <KnobItem
                key={`${g.node}.${knob.key}`}
                node={g.node}
                // An arm's move is no layer's: it is named against the setup alone.
                knob={{ ...knob, declared: knob.value, value: runs, source: "unset" }}
                declaredLabel="the setup's"
                showNode
                onChange={onChange}
                onReset={() => onChange({ [g.node]: { config: { [knob.key]: knob.value } } })}
              />
            );
          }),
        )}
      </ul>
    </details>
  );
}

export function HeadToHeadArms({
  value,
  onChange,
  optimizers,
  base,
  setup,
}: {
  value: HeadToHeadDraft;
  onChange: (next: HeadToHeadDraft) => void;
  // The roster's names, in its order.
  optimizers: string[];
  // The optimizer the setup above runs: the one whose knobs an arm moves here.
  base: string;
  setup: OptimizerSetup;
}) {
  const setArm = (i: number, arm: ArmDraft) =>
    onChange({ ...value, arms: value.arms.map((a, j) => (j === i ? arm : a)) });
  return (
    <div className="mech-groups">
      <p className="mech-lead">
        With no arm, Start runs one campaign. Each arm is a campaign of its own from this origin,
        all under one head-to-head and each bound by the run bounds, so their results compare.
      </p>
      {value.arms.length > 0 ? (
        <div className="mech-row-head">
          <span className="mech-row-label">Head-to-head</span>
          <CommitInput
            className="mech-knob-input"
            aria-label="Head-to-head id"
            value={value.id}
            onCommit={(id) => onChange({ ...value, id })}
          />
        </div>
      ) : null}
      <ol className="mech-list">
        {value.arms.map((arm, i) => (
          <li key={i} className="mech-row" role="group" aria-label={`Arm ${arm.key}`}>
            <div className="mech-row-head">
              <CommitInput
                className="mech-knob-input"
                aria-label="Arm key"
                value={arm.key}
                onCommit={(key) => setArm(i, { ...arm, key })}
              />
              <Button
                variant="ghost"
                onClick={() => onChange({ ...value, arms: value.arms.filter((_, j) => j !== i) })}
              >
                Remove
              </Button>
            </div>
            <SegmentedControl<string>
              options={optimizers.map((o) => ({ value: o, label: o }))}
              value={arm.optimizer}
              onChange={(optimizer) => setArm(i, { ...arm, optimizer, nodes: {} })}
              ariaLabel="Optimizer"
            />
            {arm.optimizer === base ? (
              <ArmKnobs arm={arm} setup={setup} onArm={(next) => setArm(i, next)} />
            ) : (
              <p className="mech-row-desc">
                Knobs move here on {base} alone, the optimizer the setup above runs.
              </p>
            )}
          </li>
        ))}
      </ol>
      <Button
        onClick={() =>
          onChange({
            ...value,
            arms: [...value.arms, { key: nextKey(base, value.arms), optimizer: base, nodes: {} }],
          })
        }
      >
        Add arm
      </Button>
    </div>
  );
}

export function HeadToHeadSection({
  dataset,
  launch,
  ...props
}: Omit<Parameters<typeof HeadToHeadArms>[0], "optimizers"> & {
  dataset: string;
  launch: StartCheckinOptions;
}) {
  const rosterRead = useRead(optimizerRosterRead());
  const plan = pricePlan(dataset, launch, props.value);
  return (
    <ReadState read={rosterRead} subject="the optimizers this install runs" className="mech-empty">
      {(roster) => (
        <>
          <HeadToHeadArms {...props} optimizers={roster.optimizers.map((o) => o.name)} />
          {plan ? <ArmsPrice plan={plan} /> : null}
        </>
      )}
    </ReadState>
  );
}
