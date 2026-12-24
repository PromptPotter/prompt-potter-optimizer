import { Fragment, useMemo, useState, type ReactNode } from "react";
import {
  type CapabilityMenu,
  type DraftPatch,
  type ModelCapability,
  type NodeConfigParam,
  type ParamIntent,
  MOVABLE_AGENT_LABELS,
} from "@/lib/api/types";
import { CommitInput, Details, HoverCard, ReadState, Switch, Term, ValueList } from "@/components/ui";
import { cx } from "@/lib/cx";
import { PLACEHOLDER } from "@/lib/format";
import {
  configRows,
  flatConfigKey,
  parseParam,
  nodeOverlayPatch,
  pickedRoute,
  rowIntents,
  seedOverlayFromRows,
  type ConfigMode,
  type ConfigRow,
} from "@/lib/derivations";
import { useStableContent } from "@/lib/stable";
import { useNodeSchema } from "@/lib/hooks/useConnector";
import type { NodeScope } from "@/lib/address";

export function NodeConfigEditor(props: {
  mode: ConfigMode;
  scope: NodeScope;
  address: string | null;
  overlay: Record<string, unknown>;
  node: string | undefined;
  compact: boolean | undefined;
  // Absent = UNKNOWN, never "no model supports it".
  modelCapabilities: CapabilityMenu | undefined;
  onApply: ((patch: DraftPatch) => void) | undefined;
  onNarrowing: ((node: string, rows: ParamIntent[]) => void) | undefined;
  onChange: ((overlay: Record<string, Record<string, unknown>>) => void) | undefined;
  keysAskedElsewhere: readonly string[] | undefined;
}) {
  const {
    mode,
    scope,
    address,
    overlay,
    node,
    compact = false,
    modelCapabilities,
    onApply,
    onNarrowing,
    onChange,
    keysAskedElsewhere,
  } = props;
  const { read, config: declared, reach, isSingleNode } = useNodeSchema(scope, address);
  const nodeId = node ?? "";
  // Keyed on its content: an answer whose base holds the same values keeps an edit in flight.
  const base = useStableContent(useMemo(() => configRows(declared, overlay, mode, node), [declared, overlay, mode, node]));
  const [rows, setRows] = useState<ConfigRow[]>(base);
  const [touched, setTouched] = useState<ReadonlySet<string>>(() => new Set());
  // A press on the params lock a host files nowhere it re-reads (a fork's narrowing) shows till it lands.
  const [lockPressed, setLockPressed] = useState(false);
  // The steer fork's seed lands async (`useRound`); an earlier edit must not mask it.
  const [prevBase, setPrevBase] = useState(base);
  if (base !== prevBase) {
    setPrevBase(base);
    setRows(base);
    setTouched(new Set());
    setLockPressed(false);
  }

  const drawn = (r: ConfigRow) => r.kind !== "prompt" && !keysAskedElsewhere?.includes(r.key);
  // What this node runs is the pipeline read's: unknown while it is out or failed, never empty.
  const stands = (body: () => ReactNode) => (
    <ReadState
      read={read}
      subject="what this campaign runs"
      idle={
        <div className="config-editor">
          <small className="config-hint">
            No campaign bound, so there is no resolved pipeline to read this node from.
          </small>
        </div>
      }
    >
      {body}
    </ReadState>
  );
  const shown = rows.filter(drawn);
  if (shown.length === 0) {
    return stands(() => <EmptyConfig schema={declared} node={node} />);
  }
  // Nothing here writes: what it runs with, as facts.
  if (!onApply && !onChange && !onNarrowing) {
    return stands(() => <ConfigFacts rows={shown} caps={pickedRoute(rows, modelCapabilities).caps} />);
  }
  // Unscoped, the rows are every node's, laid node by node (`configRows`). Where they span several nodes,
  // each node's first drawn row is headed by its id, as the prompt editor names its node, and a control
  // is named by `flatConfigKey`, so no two nodes' knobs read as one.
  const spans = node === undefined && new Set(shown.map((r) => r.node)).size > 1;
  const leads = new Set(spans ? shown.filter((r, j) => shown[j - 1]?.node !== r.node) : []);
  const named = (r: ConfigRow) => (spans ? flatConfigKey(r.node, r.key) : r.key);

  const persist = (next: ConfigRow[], marks: ReadonlySet<string>) => {
    onApply?.(nodeOverlayPatch(nodeId, next));
    for (const n of new Set(next.map((r) => r.node))) {
      onNarrowing?.(n, rowIntents(next.filter((r) => r.node === n)));
    }
    const edits = Object.fromEntries(
      next
        .filter((r) => marks.has(flatConfigKey(r.node, r.key)))
        .map((r) => [flatConfigKey(r.node, r.key), r.text]),
    );
    onChange?.(seedOverlayFromRows(base, edits));
  };
  const update = (i: number, patch: Partial<ConfigRow>) => {
    const next = rows.map((r, j) => (j === i ? { ...r, ...patch } : r));
    const marks =
      patch.text === undefined
        ? touched
        : new Set([...touched, flatConfigKey(next[i]!.node, next[i]!.key)]);
    setRows(next);
    setTouched(marks);
    persist(next, marks);
  };

  const narrowChannel = onApply !== undefined || onNarrowing !== undefined;

  // Served (`NodeReach`): the node's one params lock, never a fold of the rows' ticks.
  const tuning = node !== undefined ? reach?.[node] : undefined;
  const paramsLocked = (tuning?.params_locked ?? false) !== lockPressed;
  const toggleParamsLock = () => {
    const next = rows.map((r) =>
      r.lockable && r.kind !== "description" ? { ...r, locked: !paramsLocked } : r,
    );
    setRows(next);
    setLockPressed(!lockPressed);
    persist(next, touched);
  };

  const toggle = (i: number, value: string) => {
    const r = rows[i];
    if (!r) return;
    const on = r.allowed.includes(value);
    const next = on ? r.allowed.filter((v) => v !== value) : [...r.allowed, value];
    if (next.length === 0) return;
    update(i, { allowed: next });
  };
  // `PipelineSchema.narrow` REPLACES the permitted set, so an added value survives the mint.
  const add = (i: number, value: string) => {
    const r = rows[i];
    if (!r || r.allowed.includes(value)) return;
    update(i, { allowed: [...r.allowed, value] });
  };

  const { model: pickedModel, caps } = pickedRoute(rows, modelCapabilities);
  const lockable = (r: ConfigRow) => narrowChannel && drawn(r) && r.lockable;

  return stands(() => (
    <div className={cx("config-editor", compact && "is-compact")}>
      {rows.map((r, i) => {
        if (!drawn(r)) return null;
        const head = leads.has(r) ? (
          <div className="config-row config-node-row">
            <code className="opt-detail-id">{r.node}</code>
          </div>
        ) : null;
        if (r.kind !== "model" && r.kind !== "enum") {
          return (
            <Fragment key={`${r.node}.${r.key}`}>
              {head}
              <ConfigRowView
                row={r}
                name={named(r)}
                ignoredBy={caps?.unsupported_params?.includes(r.key) ? pickedModel : undefined}
                readOnly={r.pickable === "none"}
                onToggleLock={lockable(r) ? () => update(i, { locked: !r.locked }) : undefined}
                onValue={(v) => update(i, { text: v })}
              />
            </Fragment>
          );
        }
        // Served (`AxisValue`), the node's text first; a value this editor added is the campaign's own.
        const served = r.axis.filter((a) => a.value !== r.text);
        const added = r.allowed.filter((v) => v !== r.text && !r.axis.some((a) => a.value === v));
        const values = [...(r.text ? [r.text] : []), ...served.map((a) => a.value), ...added];
        const inert = r.axis.filter((a) => a.inert).map((a) => a.value);
        const userAdded = [...r.axis.filter((a) => a.user_added).map((a) => a.value), ...added];
        // Only what the editor may OFFER; the verdict and the press are `POST …/cycles/{id}/fork-preview`'s.
        const pickable = { any: values, permitted: r.permitted, none: [r.text] }[r.pickable];
        const barred = values.filter((v) => !pickable.includes(v));
        return (
          <Fragment key={`${r.node}.${r.key}`}>
            {head}
            <div className="config-row">
              <span className="config-label">
                {r.description ? <Term content={r.description}>{r.key}</Term> : r.key}
                <EvolvedMark row={r} />
              </span>
              {/* A div: `ValueList` opens a `Popover`, which is flow content. */}
              <div className="config-value">
                <ValueList
                  name={named(r)}
                  values={values}
                  checked={narrowChannel ? r.allowed : undefined}
                  inert={[...inert, ...barred]}
                  userAdded={userAdded}
                  note={axisNote(r, caps, pickedModel)}
                  addPlaceholder={r.kind === "model" ? "another model id…" : "another value…"}
                  onPick={(v) => update(i, { text: v })}
                  onToggle={narrowChannel ? (v) => toggle(i, v) : undefined}
                  onAdd={narrowChannel ? (v) => add(i, v) : undefined}
                />
                {r.kind === "model" && caps ? <ModelCard caps={caps} /> : null}
              </div>
            </div>
          </Fragment>
        );
      })}

      {!isSingleNode && narrowChannel && tuning && tuning.lockable > 0 ? (
        <div className="config-row config-node-row">
          <span className="config-label">Tuning</span>
          <HoverCard
            content={
              paramsLocked
                ? "Every free-valued param on this node is held at its origin value. Click to let the optimizer tune them."
                : "The optimizer may tune the unlocked params above. Click to hold them at origin."
            }
          >
            <button
              type="button"
              className={cx("config-lock", paramsLocked && "is-locked")}
              onClick={toggleParamsLock}
              aria-pressed={paramsLocked}
            >
              {paramsLocked ? "All held fixed" : "The search may change them"}
            </button>
          </HoverCard>
        </div>
      ) : null}
      {narrowChannel ? (
        <details className="config-hint">
          <summary>How to read this</summary>
          Open a setting to see its values. The first is where it starts; press another to start there.
          A tick is what the search may pick, and one tick left holds the setting fixed. A setting
          without a list says fixed or searched; press the word to change it.
        </details>
      ) : null}
    </div>
  ));
}

function EmptyConfig({
  schema,
  node,
}: {
  schema: Record<string, NodeConfigParam[]> | null;
  node: string | undefined;
}) {
  const scoped = node !== undefined && schema !== null ? schema[node] : undefined;
  const declared = node !== undefined ? scoped : Object.values(schema ?? {}).flat();
  const subject = node !== undefined ? "node" : "pipeline";
  const said =
    node !== undefined && schema !== null && scoped === undefined
      ? `The served pipeline declares no node called ${node}.`
      : declared && declared.length > 0
        ? `Every setting of this ${subject} is a part of its prompt, above.`
        : `This ${subject} declares no params.`;
  return (
    <div className="config-editor">
      <small className="config-hint">{said}</small>
    </div>
  );
}

function axisNote(
  row: ConfigRow,
  caps: ModelCapability | undefined,
  pickedModel: string,
): string {
  const grant =
    row.kind === "model" && row.allowed.length === 0
      ? "No model list is stated: no steer may pick one, and a search draws on the whole menu. Tick to state it."
      : row.movable_by.length > 0
      ? `Searched by ${row.movable_by.map((a) => MOVABLE_AGENT_LABELS[a]).join(", ")} — ticks are what it may pick.`
      : "Nothing searches this axis today — ticks sanction a human fork.";
  if (row.role !== "effort" || !pickedModel || !caps) return grant;
  return `${grant} ${pickedModel}: ${caps.reasoning_note}`;
}

function ModelCard({ caps }: { caps: ModelCapability }) {
  const price =
    caps.input_usd_per_mtok_text === null && caps.output_usd_per_mtok_text === null
      ? null
      : `${caps.input_usd_per_mtok_text ?? "?"} in / ${caps.output_usd_per_mtok_text ?? "?"} out per Mtok${caps.provider ? ` on ${caps.provider}` : ""}`;
  const facts: [string, string | null][] = [
    ["context", caps.context_length_text],
    ["max out", caps.max_output_tokens_text],
    ["price", price],
    ["modality", caps.modality || null],
    // Null efforts: the catalogue never said, so the picker offers none rather than guessing.
    ["efforts", caps.reasoning_efforts === null ? null : caps.reasoning_efforts.join(", ") || "none"],
    ["refused", caps.refused_efforts.join(", ") || null],
    ["same output", caps.indistinct_efforts?.join(", ") || null],
    ["source", caps.fetched_at ? `${caps.source} · ${caps.fetched_at.slice(0, 10)}` : caps.source],
  ];
  const shown = facts.filter((f): f is [string, string] => f[1] !== null);
  if (shown.length === 0) return null;
  return (
    <dl className="model-card">
      {caps.display_name ? <div className="model-card-name">{caps.display_name}</div> : null}
      {shown.map(([k, v]) => (
        <div key={k} className="model-card-row">
          <dt>{k}</dt>
          <dd>{v}</dd>
        </div>
      ))}
    </dl>
  );
}

// The served `source`, never seed membership: a steered fork's seed writes every key.
function EvolvedMark({ row }: { row: ConfigRow }) {
  return row.source === "evolved" ? (
    <span className="config-evolved" title="Set by this searchpoint's own mutation">
      changed by this candidate
    </span>
  ) : null;
}

function ConfigRowView({
  row,
  name,
  readOnly,
  ignoredBy,
  onToggleLock,
  onValue,
}: {
  row: ConfigRow;
  name: string;
  readOnly: boolean;
  ignoredBy: string | undefined;
  onToggleLock: (() => void) | undefined;
  onValue: (v: string) => void;
}) {
  return (
    <div className="config-row">
      <span className="config-label">
        {row.key}
        <EvolvedMark row={row} />
        {ignoredBy ? (
          <Term
            className="config-optlocked"
            content={`${ignoredBy} does not accept ${row.key} — it is dropped by the provider, so this value has no effect.`}
          >
            ignored
          </Term>
        ) : null}
        {onToggleLock ? (
          <LockButton locked={row.locked} onClick={onToggleLock} />
        ) : row.movable_by.length > 0 ? (
          <Term
            className="config-optmovable"
            content={`Searched by ${row.movable_by.map((a) => MOVABLE_AGENT_LABELS[a]).join(", ")}.`}
          >
            searched
          </Term>
        ) : (
          <Term className="config-optlocked" content={lockReason(row, readOnly)}>
            fixed
          </Term>
        )}
      </span>
      <div className="config-value">
          <KnobValue
            type={row}
            name={name}
            text={row.text}
            blank="inherit"
            disabled={readOnly}
            className="config-input"
            onCommit={onValue}
          />
      </div>
    </div>
  );
}

// The one widget a knob's value is typed into, read by both hosts. `blank` is what an emptied
// field means to the host's transport: the base value (`inherit`) or the knob's null (`null`).
export function KnobValue({
  type,
  name,
  text,
  blank,
  disabled = false,
  className,
  onCommit,
}: {
  type: NodeConfigParam;
  name: string;
  text: string;
  blank: "inherit" | "null";
  disabled?: boolean;
  className: string;
  onCommit: (text: string) => void;
}) {
  if (type.kind === "bool") {
    const on = text === "true";
    return (
      <Switch
        checked={on}
        label={name}
        locked={disabled}
        lockedNote="read-only"
        onChange={() => onCommit(on ? "false" : "true")}
      />
    );
  }
  if (type.kind === "enum") {
    const rest = type.options.filter((o) => o !== text);
    return (
      <ValueList
        name={name}
        values={text ? [text, ...rest] : rest}
        readOnly={disabled}
        onPick={onCommit}
      />
    );
  }
  // An out-of-bounds or non-integer value stays on screen uncommitted.
  const validate = (d: string) =>
    (blank === "inherit" && d.trim() === "") || parseParam(type, d) !== undefined;
  const field = {
    value: text,
    disabled,
    placeholder:
      [blank === "inherit" ? "inherit" : type.nullable ? "off" : "", ...type.options]
        .filter(Boolean)
        .join(" · ") || undefined,
    "aria-label": name,
    validate,
    onCommit,
  };
  if (type.kind === "nested") {
    return <CommitInput rows={6} className={cx(className, "is-structured")} {...field} />;
  }
  return (
    <CommitInput
      inputMode={type.kind === "number" ? (type.integer ? "numeric" : "decimal") : undefined}
      className={className}
      {...field}
    />
  );
}

function lockReason(row: ConfigRow, readOnly: boolean): string {
  if (row.never_axis === "schema_owned") {
    return "The structured-output contract — the shape this node answers in, and which slots carry the answer. No optimizer may search it; set it here to steer a fork onto a different contract.";
  }
  if (row.never_axis === "cost_lever") {
    const held =
      "Never a search axis — the gateway and the route are cost levers set against a measured capture.";
    return readOnly
      ? `${held} Locked on this fork.`
      : `${held} You can still set it on this fork (a babysit edit).`;
  }
  if (row.held) {
    return "The dataset offers this as a search axis and this campaign closed it. A fork cannot reopen it; a new campaign can search it.";
  }
  return "Nothing searches this, and no fork can open it: an axis is a key in the dataset's own `param_keys` for this node.";
}

export function LockButton({ locked, onClick }: { locked: boolean; onClick: () => void }) {
  return (
    // A bare button: `.schema-field-row > .config-lock` places it in its grid column.
    // Its word says the state; `aria-pressed` says a press flips it.
    <button type="button" className={cx("config-lock", locked && "is-locked")} onClick={onClick} aria-pressed={locked}>
      {locked ? "fixed" : "searched"}
    </button>
  );
}

// What a node runs with: the model and what the search may change first, what is held fixed behind a fold.
function ConfigFacts({ rows, caps }: { rows: ConfigRow[]; caps: ModelCapability | undefined }) {
  const line = (r: ConfigRow) => (
    <div key={flatConfigKey(r.node, r.key)}>
      <dt>
        <Term
          content={[
            r.description,
            r.movable_by.length > 0
              ? `The search may change it${r.permitted.length > 1 ? `: ${r.permitted.join(", ")}` : ""}.`
              : lockReason(r, true),
            caps?.unsupported_params?.includes(r.key) ? "This model does not take it, so it has no effect." : "",
          ].filter(Boolean).join(" ")}
        >
          {r.key}
        </Term>
        <EvolvedMark row={r} />
      </dt>
      <dd>{r.text || PLACEHOLDER}</dd>
    </div>
  );
  const first = rows.filter((r) => r.kind === "model" || r.movable_by.length > 0);
  const held = rows.filter((r) => !first.includes(r));
  return (
    <div className="config-facts">
      <h3>{first.length > 0 ? "What it runs with" : "Its settings"}</h3>
      {first.length > 0 && <dl className="facts">{first.map(line)}</dl>}
      {caps && <ModelCard caps={caps} />}
      {held.length > 0 && (
        <Details summary={`${held.length} setting${held.length === 1 ? "" : "s"} held fixed`} lazy={() => <dl className="facts">{held.map(line)}</dl>} />
      )}
    </div>
  );
}
