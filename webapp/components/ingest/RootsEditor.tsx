import { read } from "@/lib/api";
import type { ManifestNodeOverlay, OptimizerSetup, RootsPrice, StartPreview } from "@/lib/api/types";
import type { RootDraft, RootsDraft } from "@/lib/derivations";
import { fmtDuration, fmtValue } from "@/lib/format";
import { useRead } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { Button, CommitInput, ReadState, Said, SegmentedControl } from "@/components/ui";
import { KnobItem, knobGroups } from "@/components/pipeline/NodeKnobsPanel";


const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

// What the draft's Start would post for this form, served: what it leaves unsent and its price; its refusal stands
// where Start is held. Idle (nothing drawn) while the origin has gaps.
function StartPreviewLines({ previewed }: { previewed: ReadResult<StartPreview> }) {
  return (
    <ReadState read={previewed} subject="what Start would send" className="mech-empty">
      {(preview) => (
        <>
          {preview.unsent.map((row) => (
            <Said key={row.key} tone={row.tone} label={row.label} sub={row.sub} detail={row.detail} />
          ))}
          {preview.unpriced ? (
            <Said tone="attention" label="Price unknown" detail={preview.unpriced.message} />
          ) : null}
          {preview.price ? <RootsPriceLine price={preview.price} /> : null}
        </>
      )}
    </ReadState>
  );
}

// The one figure the roots have before they spend: dollars and wall clock.
function RootsPriceLine({ price }: { price: RootsPrice }) {
  return (
    <p className="mech-row-desc" aria-label="The roots' price">
      {price.usd_text ?? "Unpriced: a root's optimizer has no round here"}
      {" · "}
      {price.wall_clock_s === null ? "wall clock unknown" : fmtDuration(price.wall_clock_s)}
    </p>
  );
}

// In the label grammar (`campaign.py::RootName`), so a default root starts.
function nextLabel(base: string, roots: RootDraft[]): string {
  const taken = new Set(roots.map((r) => r.label));
  let label = base;
  for (let n = 2; taken.has(label); n += 1) label = `${base}_${n}`;
  return label;
}

// Every knob the root sends, by `node.knob`.
const movesOf = (root: RootDraft): [string, unknown][] =>
  Object.entries(root.nodes).flatMap(([node, { config }]) =>
    Object.entries(config).map(([key, to]): [string, unknown] => [`${node}.${key}`, to]),
  );

// *patch* laid on the root, kept sparse: a knob set back to the setup's value leaves the root.
function moved(
  root: RootDraft,
  patch: Record<string, ManifestNodeOverlay>,
  groups: ReturnType<typeof knobGroups>,
) {
  let nodes = root.nodes;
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
  return { ...root, nodes };
}

function RootKnobs({
  root,
  setup,
  onRoot,
}: {
  root: RootDraft;
  setup: OptimizerSetup;
  onRoot: (root: RootDraft) => void;
}) {
  const count = movesOf(root).length;
  const groups = knobGroups(setup);
  return (
    <details className="fold mech-all">
      <summary>
        Knobs <small>{count === 0 ? "as the setup above" : `${count} moved`}</small>
      </summary>
      <ul className="mech-list">
        {groups.flatMap((g) =>
          g.knobs.map((knob) => {
            const own = root.nodes[g.node]?.config;
            const runs = own !== undefined && knob.key in own ? own[knob.key] : knob.value;
            const onChange = (patch: Record<string, ManifestNodeOverlay>) =>
              onRoot(moved(root, patch, groups));
            return (
              <KnobItem
                key={`${g.node}.${knob.key}`}
                node={g.node}
                // A root's move is no layer's: it is named against the setup alone.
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

function RootList({
  value,
  onChange,
  optimizers,
  base,
  setup,
}: {
  value: RootsDraft;
  onChange: (next: RootsDraft) => void;
  // The roster's names, in its order.
  optimizers: string[];
  // The optimizer the setup above runs: the one whose knobs a root moves here.
  base: string;
  setup: OptimizerSetup;
}) {
  const setRoot = (i: number, root: RootDraft) =>
    onChange({ ...value, roots: value.roots.map((r, j) => (j === i ? root : r)) });
  return (
    <div className="mech-groups">
      <p className="mech-lead">
        Start runs the setup above. Add roots to compare: each runs its own optimizer from this
        origin in one campaign, each bound by the run bounds, so their results compare.
      </p>
      {value.roots.length > 0 ? (
        <div className="mech-row-head">
          <span className="mech-row-label">Campaign</span>
          <CommitInput
            className="mech-knob-input"
            aria-label="Campaign the roots join"
            value={value.into}
            onCommit={(into) => onChange({ ...value, into })}
          />
        </div>
      ) : null}
      <ol className="mech-list">
        {value.roots.map((root, i) => (
          <li key={i} className="mech-row" role="group" aria-label={`Root ${root.label}`}>
            <div className="mech-row-head">
              <CommitInput
                className="mech-knob-input"
                aria-label="Root label"
                value={root.label}
                onCommit={(label) => setRoot(i, { ...root, label })}
              />
              <Button
                variant="ghost"
                onClick={() => onChange({ ...value, roots: value.roots.filter((_, j) => j !== i) })}
              >
                Remove
              </Button>
            </div>
            <SegmentedControl<string>
              options={optimizers.map((o) => ({ value: o, label: o }))}
              value={root.optimizer}
              onChange={(optimizer) =>
                setRoot(i, {
                  // A label no one typed follows its optimizer.
                  label: new RegExp(`^${root.optimizer}(_\\d+)?$`).test(root.label)
                    ? nextLabel(optimizer, value.roots.filter((_, j) => j !== i))
                    : root.label,
                  optimizer,
                  nodes: {},
                })
              }
              ariaLabel="Optimizer"
            />
            {root.optimizer === base ? (
              <RootKnobs root={root} setup={setup} onRoot={(next) => setRoot(i, next)} />
            ) : (
              <>
                <p className="mech-row-desc">
                  Knobs move here on {base} alone, the optimizer the setup above runs.
                </p>
                {movesOf(root).length > 0 ? (
                  // Moved while the setup ran this root's optimizer, and still sent: said, never dropped.
                  <p className="mech-row-default">
                    <span>
                      Starts with {movesOf(root).map(([name, to]) => `${name} = ${fmtValue(to)}`).join(", ")}
                    </span>
                    <Button
                      variant="ghost"
                      className="mech-reset"
                      onClick={() => setRoot(i, { ...root, nodes: {} })}
                    >
                      Reset
                    </Button>
                  </p>
                ) : null}
              </>
            )}
          </li>
        ))}
      </ol>
      <Button
        onClick={() =>
          onChange({
            ...value,
            roots: [...value.roots, { label: nextLabel(base, value.roots), optimizer: base, nodes: {} }],
          })
        }
      >
        Add root
      </Button>
    </div>
  );
}

export function RootsEditor({
  previewed,
  ...props
}: Omit<Parameters<typeof RootList>[0], "optimizers"> & { previewed: ReadResult<StartPreview> }) {
  const rosterRead = useRead(read("optimizers"));
  return (
    <ReadState read={rosterRead} subject="the optimizers this install runs" className="mech-empty">
      {(roster) => (
        <>
          <RootList {...props} optimizers={roster.optimizers.map((o) => o.name)} />
          <StartPreviewLines previewed={previewed} />
        </>
      )}
    </ReadState>
  );
}
