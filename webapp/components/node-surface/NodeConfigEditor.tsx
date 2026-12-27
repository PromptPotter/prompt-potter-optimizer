import { Fragment, useMemo, useState, type ReactNode } from "react";
import {
  type CapabilityMenu,
  type DraftPatch,
  type ModelCapability,
  type NodeConfigParam,
  type ParamIntent,
  MOVABLE_AGENT_LABELS,
} from "@/lib/api/types";
import { CommitInput, HoverCard, ReadState, Switch, Term, ValueList } from "@/components/ui";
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
  readOnly: boolean;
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
    readOnly,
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
  const canSetValue = onApply !== undefined || onChange !== undefined;

  // Served (`NodeReach`): the node's one params lock, never a fold of the rows' ticks.
  const tuning = node !== undefined ? reach?.[node] : undefined;
  const paramsLocked = (tuning?.params_locked ?? false) !== lockPressed;
  const toggleParamsLock = () => {
    const next = rows.map((r) =>
      r.lockable && !["description", "model", "enum"].includes(r.kind)
        ? { ...r, locked: !paramsLocked }
        : r,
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
  const toggleLock = (i: number, r: ConfigRow) =>
    narrowChannel && r.lockable ? () => update(i, { locked: !r.locked }) : undefined;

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
                readOnly={readOnly || r.pickable === "none"}
                onToggleLock={toggleLock(i, r)}
                onValue={canSetValue ? (v) => update(i, { text: v }) : undefined}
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
                <RowLock row={r} readOnly={readOnly} onToggle={toggleLock(i, r)} />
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
                  readOnly={readOnly}
                  addPlaceholder={r.kind === "model" ? "another model id…" : "another value…"}
                  onPick={canSetValue ? (v) => update(i, { text: v }) : undefined}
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
              disabled={readOnly}
              aria-pressed={paramsLocked}
            >
              {paramsLocked ? "🔒 Params locked" : "🔓 Params open"}
            </button>
          </HoverCard>
        </div>
      ) : null}
      {narrowChannel ? (
        <details className="config-hint">
          <summary>How axes work</summary>
          Click an axis to drop its list. The first value is where this point starts — click
          another to move it there. 🔒 / 🔓 = held / tunable; ☑ = what the optimizer may pick once it
          is open, and one value left locks it.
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
        ? `Every param on this ${subject} is a prompt field — the prompt editor below is where they are.`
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
    row.kind === "model" && row.allowed.length === 0 && !row.locked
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
      ·evolved
    </span>
  ) : null;
}

function RowLock({
  row,
  readOnly,
  onToggle,
}: {
  row: ConfigRow;
  readOnly: boolean;
  onToggle: (() => void) | undefined;
}) {
  if (onToggle) return <LockButton locked={row.locked} readOnly={readOnly} onClick={onToggle} />;
  return row.movable_by.length > 0 ? (
    <Term
      className="config-optmovable"
      content={`Searched by ${row.movable_by.map((a) => MOVABLE_AGENT_LABELS[a]).join(", ")}.`}
    >
      🔓
    </Term>
  ) : (
    <span className="config-optlocked" title={lockReason(row, readOnly)}>
      🔒
    </span>
  );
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
  onValue: ((v: string) => void) | undefined;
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
            ⊘
          </Term>
        ) : null}
        <RowLock row={row} readOnly={readOnly} onToggle={onToggleLock} />
      </span>
      <div className="config-value">
        {!onValue ? (
          <span className={cx("config-static", row.kind === "nested" && "is-structured")}>
            {row.text || PLACEHOLDER}
          </span>
        ) : (
          <KnobValue
            type={row}
            name={name}
            text={row.text}
            blank="inherit"
            disabled={readOnly}
            className="config-input"
            onCommit={onValue}
          />
        )}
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
    return "The dataset offers this as a search axis and it is locked here. Open its lock on a fork or a new campaign to search it.";
  }
  if (row.permitted.length === 1) return "One value is left to pick, so nothing varies it.";
  return "Nothing searches this, and no fork can open it: an axis is a key in the dataset's own `param_keys` for this node.";
}

export function LockButton({
  locked,
  readOnly,
  onClick,
}: {
  locked: boolean;
  readOnly: boolean;
  onClick: () => void;
}) {
  return (
    // A bare button: `.schema-field-row > .config-lock` places it in its grid column.
    // Its label says the state; `aria-pressed` says a press flips it.
    <button
      type="button"
      className={cx("config-lock", locked && "is-locked")}
      onClick={onClick}
      disabled={readOnly}
      aria-pressed={locked}
      title={locked ? "Origin-locked" : "Open to tuning"}
    >
      {locked ? "🔒" : "🔓"}
    </button>
  );
}
