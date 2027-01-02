import { useMemo, useState, type ReactNode } from "react";
import {
  type DraftPatch,
  type PipelineGraph,
  type ModelCapability,
  MOVABLE_AGENT_LABELS,
} from "@/lib/api/types";
import { SettingRow, type SettingLook } from "@/components/setting/SettingRow";
import { HoverCard, IconLock, IconLockOpen, ReadState, Term, ValueList } from "@/components/ui";
import { askedBy } from "@/lib/asker";
import { cx } from "@/lib/cx";
import {
  configRows,
  nodeOverlayPatch,
  pickedRoute,
  type ConfigRow,
} from "@/lib/derivations";
import { useStableContent } from "@/lib/stable";
import type { ReadResult } from "@/lib/read-cache";

const CONFIG_LOOK: SettingLook = {
  as: "div",
  row: "config-row",
  label: "config-label",
  box: "config-value",
  input: "config-input",
};

export function NodeConfigEditor({
  node,
  read,
  pipeline,
  onApply,
  narrows,
  behind = [],
  keysAskedElsewhere,
}: {
  node: string;
  read: ReadResult<unknown>;
  pipeline: PipelineGraph | null;
  // Absent, the same rows are read-only.
  onApply: ((patch: DraftPatch) => void) | undefined;
  // A campaign says what of this node a search may move: each row's lock and ticks.
  narrows: boolean;
  // The rows folded behind the others, by key.
  behind?: readonly string[] | undefined;
  keysAskedElsewhere: readonly string[] | undefined;
}) {
  const declared = pipeline?.node_config_schema[node];
  // Keyed on its content: an answer whose base holds the same values keeps an edit in flight.
  const base = useStableContent(useMemo(() => configRows(declared ?? []), [declared]));
  const [rows, setRows] = useState<ConfigRow[]>(base);
  const [prevBase, setPrevBase] = useState(base);
  if (base !== prevBase) {
    setPrevBase(base);
    setRows(base);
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
  if (!rows.some(drawn)) {
    const said = !declared
      ? `The served pipeline declares no node called ${node}.`
      : declared.length > 0
        ? "Every param on this node is a prompt field — the prompt editor below is where they are."
        : "This node declares no params.";
    return stands(() => <div className="config-editor"><small className="config-hint">{said}</small></div>);
  }

  const persist = (next: ConfigRow[]) => {
    setRows(next);
    // Refused, the rows are laid from what runs again.
    const relaid = () => {
      setPrevBase([]);
      return false;
    };
    askedBy(relaid, () => onApply?.(nodeOverlayPatch(node, next)));
  };
  const update = (i: number, patch: Partial<ConfigRow>) =>
    persist(rows.map((r, j) => (j === i ? { ...r, ...patch } : r)));

  const readOnly = onApply === undefined;
  const ticked = !readOnly && narrows;

  // Served (`NodeReach`): the node's one params lock, never a fold of the rows' ticks.
  const tuning = pipeline?.reach[node];
  const paramsLocked = tuning?.params_locked ?? false;
  const toggleParamsLock = () =>
    persist(rows.map((r) =>
      r.lockable && !["prompt", "description", "model", "enum"].includes(r.kind)
        ? { ...r, locked: !paramsLocked }
        : r,
    ));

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

  const { model: pickedModel, caps } = pickedRoute(rows, pipeline?.model_capabilities ?? null);
  const toggleLock = (i: number, r: ConfigRow) =>
    ticked && r.lockable ? () => update(i, { locked: !r.locked }) : undefined;
  const axis = (r: ConfigRow, i: number) => {
    // Served, the node's text first; a value this editor added is the campaign's own.
    const added = r.allowed.filter((v) => v !== r.text && !r.axis.includes(v));
    const values = [...(r.text ? [r.text] : []), ...r.axis.filter((v) => v !== r.text), ...added];
    // Only what the editor may OFFER.
    const pickable = { any: values, permitted: r.permitted, none: [r.text] }[r.pickable];
    return (
      <>
        <ValueList
          name={r.key}
          values={values}
          start={r.text}
          checked={ticked ? r.allowed : undefined}
          inert={[...r.inert,...values.filter((v) => !pickable.includes(v))]}
          userAdded={[...r.user_added, ...added]}
          note={axisNote(r, caps, pickedModel)}
          readOnly={readOnly}
          addPlaceholder={r.kind === "model" ? "another model id…" : "another value…"}
          onPick={readOnly ? undefined : (v) => update(i, { text: v })}
          onToggle={ticked ? (v) => toggle(i, v) : undefined}
          onAdd={ticked ? (v) => add(i, v) : undefined}
        />
        {r.kind === "model" && caps ? <ModelCard caps={caps} /> : null}
      </>
    );
  };
  const row = (r: ConfigRow, i: number) => {
    const listed = r.kind === "model" || r.kind === "enum";
    const fixed = readOnly || (!listed && r.pickable === "none");
    return (
      <SettingRow
        key={r.key}
        look={CONFIG_LOOK}
        type={r}
        name={r.key}
        label={
          <>
            {listed && r.description ? <Term content={r.description}>{r.key}</Term> : r.key}
            {!listed && caps?.unsupported_params?.includes(r.key) ? (
              <Term
                className="config-optlocked"
                content={`${pickedModel} does not accept ${r.key} — it is dropped by the provider, so this value has no effect.`}
              >
                ⊘
              </Term>
            ) : null}
            {(narrows || r.movable_by.length > 0) && <RowLock row={r} readOnly={fixed} onToggle={toggleLock(i, r)} />}
          </>
        }
        text={r.text}
        blank={Array.isArray(r.value) ? "none" : "inherit"}
        disabled={fixed}
        instead={listed ? axis(r, i) : null}
        onCommit={(v) => update(i, { text: v })}
      />
    );
  };
  const more = rows.filter((r) => drawn(r) && behind.includes(r.key)).length;

  return stands(() => (
    <div className="config-editor">
      {rows.map((r, i) => drawn(r) && !behind.includes(r.key) && row(r, i))}
      {more > 0 && (
        <details className="fold config-more">
          <summary>{more} more settings</summary>
          <div className="config-editor">{rows.map((r, i) => drawn(r) && behind.includes(r.key) && row(r, i))}</div>
        </details>
      )}

      {!pipeline?.is_single_node && ticked && tuning && tuning.lockable > 0 ? (
        <div className="config-row config-node-row">
          <span className="config-label">Tuning</span>
          <HoverCard
            content={
              paramsLocked
                ? "Every free-valued setting of this node is held at the start’s. Press to let the optimizer tune them."
                : "The optimizer may tune the open settings above. Press to hold them at the start’s."
            }
          >
            <button
              type="button"
              className={cx("config-lock", paramsLocked && "is-locked")}
              onClick={toggleParamsLock}
              aria-pressed={paramsLocked}
            >
              {paramsLocked ? <><IconLock /> Settings locked</> : <><IconLockOpen /> Settings open</>}
            </button>
          </HoverCard>
        </div>
      ) : null}
      {ticked ? (
        <details className="config-hint">
          <summary>How axes work</summary>
          Press a setting to drop its list. The first value is where this candidate starts: press another to move it
          there. <IconLock /> is held, <IconLockOpen /> tunable; ☑ is what the optimizer may pick once it is open, and
          one value left locks it.
        </details>
      ) : null}
    </div>
  ));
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
      : "No search moves this setting. Tick what a person may choose when they fork.";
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
    ["efforts", caps.reasoning_efforts === null ? "not stated" : caps.reasoning_efforts.join(", ") || "none"],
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
  const by = row.movable_by.map((a) => MOVABLE_AGENT_LABELS[a]).join(", ");
  return (
    <HoverCard content={by ? `Searched by ${by}.` : lockReason(row, readOnly)} focusable>
      {by ? <IconLockOpen /> : <IconLock />}
    </HoverCard>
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
      : `${held} You can still set it on this fork (a hands-on edit).`;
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
      title={locked ? "Held at the start’s" : "Open to tuning"}
    >
      {locked ? <IconLock /> : <IconLockOpen />}
    </button>
  );
}
