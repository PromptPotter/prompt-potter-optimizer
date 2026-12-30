import { read } from "@/lib/api";
import type { HeldDraft, ManifestNodeOverlay, OptimizerSetup, RootStart, RootsPrice, StartPreview } from "@/lib/api/types";
import { fmtDuration, fmtValue } from "@/lib/format";
import { useRead } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import type { DraftEdit } from "@/lib/hooks/useIngestFlow";
import { Button, CommitInput, ReadState, Said, SegmentedControl } from "@/components/ui";
import { KnobItem, knobGroups } from "@/components/pipeline/NodeKnobsPanel";


const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

// What the draft's Start costs, served; its refusal stands where Start is held. Idle (nothing drawn) while the origin has gaps.
function StartPreviewLines({ previewed }: { previewed: ReadResult<StartPreview> }) {
  return (
    <ReadState read={previewed} subject="what Start would send" className="mech-empty">
      {(preview) => (
        <>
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

// What a root runs unlike the setup above, by node.
const nodesOf = (root: RootStart): Record<string, ManifestNodeOverlay> =>
  Object.fromEntries(
    Object.entries(root.config.optimization?.nodes ?? {}).map(([node, laid]) => [node, { config: laid?.config ?? {} }]),
  );

// *root* on that optimizer, its moved knobs alone beside it.
const running = (root: RootStart, optimizer: string, nodes: Record<string, ManifestNodeOverlay>): RootStart => {
  const optimization = { ...root.config.optimization, optimizer, nodes };
  if (Object.keys(nodes).length === 0) delete (optimization as { nodes?: unknown }).nodes;
  return { ...root, config: { ...root.config, optimization } };
};

// In the label grammar (`campaign.py::RootName`), so a default root starts.
function nextLabel(base: string, roots: RootStart[]): string {
  const taken = new Set(roots.map((r) => r.label));
  let label = base;
  for (let n = 2; taken.has(label); n += 1) label = `${base}_${n}`;
  return label;
}

// Every knob the root sends, by `node.knob`.
const movesOf = (root: RootStart): [string, unknown][] =>
  Object.entries(nodesOf(root)).flatMap(([node, { config }]) =>
    Object.entries(config).map(([key, to]): [string, unknown] => [`${node}.${key}`, to]),
  );

// *patch* laid on the root, kept sparse: a knob set back to the setup's value leaves the root.
function moved(
  root: RootStart,
  patch: Record<string, ManifestNodeOverlay>,
  groups: ReturnType<typeof knobGroups>,
): Record<string, ManifestNodeOverlay> {
  let nodes = nodesOf(root);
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
  return nodes;
}

function RootKnobs({
  root,
  setup,
  onMove,
}: {
  root: RootStart;
  setup: OptimizerSetup;
  onMove: (next: (root: RootStart) => Record<string, ManifestNodeOverlay>) => void;
}) {
  const count = movesOf(root).length;
  const groups = knobGroups(setup);
  const nodes = nodesOf(root);
  return (
    <details className="fold mech-all">
      <summary>
        Knobs <small>{count === 0 ? "as the setup above" : `${count} moved`}</small>
      </summary>
      <ul className="mech-list">
        {groups.flatMap((g) =>
          g.knobs.map((knob) => {
            const own = nodes[g.node]?.config;
            const runs = own !== undefined && knob.key in own ? own[knob.key] : knob.value;
            const onChange = (patch: Record<string, ManifestNodeOverlay>) =>
              onMove((held) => moved(held, patch, groups));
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
  held,
  onEdit,
  optimizers,
  base,
  setup,
}: {
  held: HeldDraft;
  onEdit: (edit: DraftEdit) => void;
  // The roster's names, in its order.
  optimizers: string[];
  // The optimizer the setup above runs: the one whose knobs a root moves here.
  base: string;
  setup: OptimizerSetup;
}) {
  const { roots, into } = held.start;
  // Each built on the roots its turn finds held, so two presses never undo each other.
  const setRoot = (i: number, next: (root: RootStart, all: RootStart[]) => RootStart) =>
    onEdit(({ held: { start } }) => ({
      start: { roots: start.roots.map((r, j) => (j === i ? next(r, start.roots) : r)) },
    }));
  const setNodes = (i: number, next: (root: RootStart) => Record<string, ManifestNodeOverlay>) =>
    setRoot(i, (r) => running(r, optimizerOf(r), next(r)));
  const optimizerOf = (root: RootStart) => root.config.optimization?.optimizer ?? base;
  return (
    <div className="mech-groups">
      <p className="mech-lead">
        Start runs the setup above. Add roots to compare: each runs its own optimizer from this
        origin in one campaign, each bound by the run bounds, so their results compare.
      </p>
      {roots.length > 0 ? (
        <div className="mech-row-head">
          <span className="mech-row-label">Campaign</span>
          <CommitInput
            className="mech-knob-input"
            aria-label="Campaign the roots join"
            value={into ?? ""}
            onCommit={(name) => onEdit({ start: { into: name || null } })}
          />
        </div>
      ) : null}
      <ol className="mech-list">
        {roots.map((root, i) => (
          <li key={i} className="mech-row" role="group" aria-label={`Root ${root.label}`}>
            <div className="mech-row-head">
              <CommitInput
                className="mech-knob-input"
                aria-label="Root label"
                value={root.label}
                onCommit={(label) => setRoot(i, (r) => ({ ...r, label }))}
              />
              <Button
                variant="ghost"
                onClick={() =>
                  onEdit((served) => {
                    const left = served.held.start.roots.filter((_, j) => j !== i);
                    // The campaign is its roots' to join: the last one takes its name along.
                    return { start: { roots: left, ...(left.length === 0 ? { into: null } : {}) } };
                  })
                }
              >
                Remove
              </Button>
            </div>
            <SegmentedControl<string>
              options={optimizers.map((o) => ({ value: o, label: o }))}
              value={optimizerOf(root)}
              onChange={(optimizer) =>
                setRoot(i, (r, all) => ({
                  ...running(r, optimizer, {}),
                  // A label no one typed follows its optimizer.
                  label: new RegExp(`^${optimizerOf(r)}(_\\d+)?$`).test(r.label)
                    ? nextLabel(optimizer, all.filter((_, j) => j !== i))
                    : r.label,
                }))
              }
              ariaLabel="Optimizer"
            />
            {optimizerOf(root) === base ? (
              <RootKnobs root={root} setup={setup} onMove={(next) => setNodes(i, next)} />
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
                      onClick={() => setNodes(i, () => ({}))}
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
          onEdit(({ held: { slug, start } }) => {
            const added: RootStart = { label: nextLabel(base, start.roots), from_: null, origin_prompts: {}, config: {} };
            // A slug may hold "/" or ".": the name is a RootName, `[A-Za-z0-9_-]+`.
            const name = start.into ?? slug.replace(/[^A-Za-z0-9_-]/g, "-");
            return { start: { roots: [...start.roots, running(added, base, {})], into: name } };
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
