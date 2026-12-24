import { useState, type ReactNode } from "react";
import { Button, Choice, Facts, Field, Fold, Line, Lines, Reading, Said, Section, Select, Tick } from "@/components/ui";
import { libraryRead } from "@/lib/api";
import {
  LAYER_SET_BY,
  MOVABLE_AGENT_LABELS,
  NODE_KIND_INFO,
  PROMPT_FIELD_INFO,
  type CapabilityMenu,
  type LibrarySnippet,
  type ModelCapability,
  type NodeConfigParam,
  type OptimizerSetup,
  type ParamIntent,
  type PipelineView,
} from "@/lib/api/types";
import { useRead } from "@/lib/hooks/useRead";
import { cx } from "@/lib/cx";
import type { SheetId } from "@/lib/nav";
import { PLACEHOLDER, value, words } from "@/lib/format";
import { intentOf, knobRange, knobText, parseKnob, retyped, shapeAdd, shapeFields, shapeWith, type Shape } from "@/lib/knob";

/** A pipeline as the path an example takes: its steps one under another, what runs beside the path set in, the way
 *  back to the top drawn where it repeats. The step at work now is lit. */
export function Path({
  view,
  active,
  to,
  onPress,
  about,
  ends,
}: {
  view: PipelineView;
  active?: string | null | undefined;
  to?: ((node: string) => readonly [SheetId, string]) | undefined;
  onPress?: ((node: string) => void) | undefined;
  about?: (node: string) => { sub?: ReactNode; value?: ReactNode };
  /** What goes in and what comes out, in the reader's words. */
  ends: readonly [string, string];
}) {
  const steps = [...view.nodes].sort((a, b) => a.rank - b.rank || a.tier - b.tier);
  const loop = view.cycle.length > 0;
  return (
    <div className="path">
      <Lines label="The steps, in order">
        {steps.map((n) => {
          if (n.kind === "io")
            return <Line key={n.id} mark={<i className="stop" />} title={<span className="quiet">{n.id === "input" ? ends[0] : loop ? "Then again from the top, until a limit is reached" : ends[1]}</span>} />;
          const said = about?.(n.id);
          return (
            <Line
              key={n.id}
              mark={<i className={cx("stop", n.kind, active === n.id && "at", n.tier > 0 && "aside")} />}
              title={words(n.id)}
              sub={said?.sub ?? (n.description || NODE_KIND_INFO[n.kind].role)}
              value={active === n.id ? "now" : said?.value}
              to={to?.(n.id)}
              onPress={onPress && (() => onPress(n.id))}
            />
          );
        })}
      </Lines>
    </div>
  );
}

function ModelFacts({ caps }: { caps: ModelCapability }) {
  return (
    <Facts
      rows={[
        caps.display_name !== "" && ["Model", caps.display_name],
        caps.input_usd_per_mtok_text !== null && ["Price for a million tokens", `${caps.input_usd_per_mtok_text} in, ${caps.output_usd_per_mtok_text ?? "?"} out`],
        caps.context_length_text !== null && ["Reads at most", caps.context_length_text],
        caps.max_output_tokens_text !== null && ["Writes at most", caps.max_output_tokens_text],
        ["Efforts it takes", caps.reasoning_efforts === null ? caps.reasoning_note : caps.reasoning_efforts.join(", ") || "none"],
        caps.refused_efforts.length > 0 && ["Efforts it refused", caps.refused_efforts.join(", ")],
        caps.indistinct_efforts !== null && caps.indistinct_efforts.length > 0 && ["Efforts that change nothing", caps.indistinct_efforts.join(", ")],
      ]}
    />
  );
}

interface KnobProps {
  param: NodeConfigParam;
  /** What the editor holds in place of the served value. */
  now?: unknown;
  intent?: ParamIntent | undefined;
  /** The node's other settings, for what the picked model makes of this one. */
  caps?: ModelCapability | undefined;
  onValue?: ((value: unknown) => void) | undefined;
  onIntent?: ((intent: ParamIntent) => void) | undefined;
  onReset?: (() => void) | undefined;
}

/** One setting: its name and value on a line; opened, what it is for, who set it, how to change it, and what the
 *  search may do with it. */
export function Knob({ param: p, now = p.value, intent = intentOf(p), caps, onValue, onIntent, onReset }: KnobProps) {
  const shown = knobText(now);
  const changed = JSON.stringify(p.value) !== JSON.stringify(p.declared) && p.declared !== null;
  const ignored = caps?.unsupported_params?.includes(p.key) === true;
  const listed = p.kind === "model" || p.kind === "enum";
  const values = [...new Set([...(shown ? [shown] : []), ...p.axis.map((a) => a.value), ...p.options, ...intent.allowed])];
  const settable = onValue !== undefined && p.pickable !== "none";
  const offered = p.pickable === "permitted" ? values.filter((v) => v === shown || p.permitted.includes(v)) : values;
  return (
    <Fold
      title={
        <span className="knob">
          <span>
            {words(p.key)}
            {p.summary !== "" && <span className="line-sub">{p.summary}</span>}
          </span>
          <strong className="num">{p.kind === "nested" && shown.length > 24 ? "…" : shown === "" ? PLACEHOLDER : value(now)}</strong>
        </span>
      }
    >
      {p.description !== "" && p.description !== p.summary && <p>{p.description}</p>}
      {ignored && <Said tone="warn" label={`${caps.display_name || caps.model} ignores this setting.`} />}
      {settable &&
        (p.kind === "bool" ? (
          <Tick label="On" checked={now === true} onTick={onValue} />
        ) : listed && !offered.includes("") ? (
          <Select label="Value" value={shown} options={[...(shown === "" ? [{ value: "", label: "not set" }] : []), ...offered.map((v) => ({ value: v, label: v }))]} onPick={(v) => onValue(v)} />
        ) : (
          <Field
            label="Value"
            value={shown}
            hint={[knobRange(p), p.nullable && "empty turns it off"].filter(Boolean).join("; ")}
            {...(p.kind === "nested" ? { rows: 4 } : {})}
            check={(t) => (parseKnob(p, t) === undefined ? "It cannot hold that." : null)}
            onCommit={(t) => onValue(parseKnob(p, t))}
          />
        ))}
      {!settable && p.kind === "nested" && <p className="plain mono">{shown}</p>}
      {onIntent && listed && values.length > 0 && (
        <div>
          <p className="quiet">The search may pick</p>
          <Choice
            label={`What the search may pick for ${p.key}`}
            options={values.map((v) => ({ value: v, label: v }))}
            value={new Set(intent.allowed)}
            onPick={(v) => {
              const allowed = intent.allowed.includes(v) ? intent.allowed.filter((a) => a !== v) : [...intent.allowed, v];
              if (allowed.length > 0) onIntent({ ...intent, allowed });
            }}
          />
          <Field
            label="One more it may pick"
            value=""
            clears
            placeholder={p.kind === "model" ? "a model's id" : "a value"}
            onCommit={(v) => v.trim() !== "" && !intent.allowed.includes(v.trim()) && onIntent({ ...intent, allowed: [...intent.allowed, v.trim()] })}
          />
        </div>
      )}
      {onIntent && p.lockable && !listed && (
        <Tick label="The search may change this" checked={intent.open} onTick={(on) => onIntent({ ...intent, open: on })} />
      )}
      {p.kind === "model" && caps && <ModelFacts caps={caps} />}
      <p className="quiet">
        {[
          p.movable_by.length > 0 && `Searched by ${p.movable_by.map((a) => MOVABLE_AGENT_LABELS[a]).join(" and ")}.`,
          p.never_axis === "cost_lever" && "The search never touches it: it decides what an answer costs, not how good it is.",
          p.never_axis === "schema_owned" && "The search never touches it: it is the shape the answer must have.",
          p.held && "This campaign closed it to the search; a new one can open it.",
          LAYER_SET_BY[p.source] && `Set ${LAYER_SET_BY[p.source]}.`,
          changed && `Unless changed: ${value(p.declared)}.`,
        ]
          .filter(Boolean)
          .join(" ") || "Nothing searches this."}
      </p>
      {onReset && changed && <Button onClick={onReset}>Back to {value(p.declared)}</Button>}
    </Fold>
  );
}

interface KnobsProps {
  params: readonly NodeConfigParam[];
  menu?: CapabilityMenu | undefined;
  held?: Record<string, unknown> | undefined;
  intents?: readonly ParamIntent[] | undefined;
  onValue?: ((key: string, value: unknown) => void) | undefined;
  onIntent?: ((intent: ParamIntent) => void) | undefined;
  onReset?: ((key: string) => void) | undefined;
}

/** Every setting of one step but its words. */
export function Knobs({ params, menu, held = {}, intents = [], onValue, onIntent, onReset }: KnobsProps) {
  const at = (p: NodeConfigParam | undefined) => (p === undefined ? "" : knobText(p.key in held ? held[p.key] : p.value));
  const model = params.find((p) => p.kind === "model");
  const caps = menu?.[at(params.find((p) => p.role === "provider"))]?.[at(model)];
  // The model first, then what the search may move, then the rest: the same order on every step.
  const rank = (p: NodeConfigParam) => (p.kind === "model" ? 0 : p.role === "effort" ? 1 : p.movable_by.length > 0 ? 2 : 3);
  const rows = params.filter((p) => p.kind !== "prompt").sort((a, b) => rank(a) - rank(b));
  if (rows.length === 0) return <p className="quiet">It has no settings.</p>;
  return (
    <div className="knobs">
      {rows.map((p) => (
        <Knob
          key={p.key}
          param={p}
          caps={caps}
          intent={intents.find((i) => i.key === p.key)}
          {...(p.key in held ? { now: held[p.key] } : {})}
          onValue={onValue && ((v) => onValue(p.key, v))}
          onIntent={onIntent}
          onReset={onReset && (() => onReset(p.key))}
        />
      ))}
    </div>
  );
}

function Borrow({ field, onTake }: { field: string; onTake: (text: string) => void }) {
  const read = useRead(libraryRead());
  const [find, setFind] = useState("");
  return (
    <Reading read={read} what="the phrases">
      {(lib) => {
        const needle = find.trim().toLowerCase();
        const hits = (s: LibrarySnippet) =>
          (s.suits as string[]).includes(field) && (needle === "" || `${s.text} ${s.tags.join(" ")}`.toLowerCase().includes(needle));
        const found = lib.snippets.filter(hits);
        const from = (s: LibrarySnippet) => {
          const p = s.provenance;
          if (p.kind === "authored") return `by ${p.author}`;
          const src = lib.sources.find((x) => x.id === p.source);
          return src ? `${src.first_author} ${src.year}, ${src.short_title}` : p.source;
        };
        return (
          <>
            <Field label="Find" value={find} onType={setFind} onCommit={setFind} placeholder="a word in it" />
            <Lines label="Phrases that worked elsewhere">
              {found.slice(0, 40).map((s) => (
                <Line key={s.id} title={s.text} sub={from(s)} value="add" onPress={() => onTake(s.text)} />
              ))}
            </Lines>
            {found.length === 0 && <p className="quiet">None fits here.</p>}
            {lib.refused.map((r, i) => (
              <Said key={i} tone="warn" label={r.message} />
            ))}
          </>
        );
      }}
    </Reading>
  );
}

/** One step's prompt, part by part: the parts it has as fields, the rest behind one press, phrases to borrow under
 *  each, and whether the search may rewrite it. */
export function Words({
  fields,
  was,
  params = [],
  intents = [],
  onField,
  onIntent,
}: {
  fields: Record<string, string>;
  was?: Record<string, string> | undefined;
  params?: readonly NodeConfigParam[] | undefined;
  intents?: readonly ParamIntent[] | undefined;
  onField: (field: string, text: string) => void;
  onIntent?: ((intent: ParamIntent) => void) | undefined;
}) {
  const [added, setAdded] = useState<readonly string[]>([]);
  const known = Object.entries(PROMPT_FIELD_INFO).filter(([, i]) => i.rows !== null);
  const shown = known.filter(([f]) => fields[f] || was?.[f] || added.includes(f));
  const rest = known.filter(([f]) => !shown.some(([s]) => s === f));
  return (
    <div className="stack">
      {shown.map(([f, info]) => {
        const param = params.find((p) => p.key === f);
        const intent = intents.find((i) => i.key === f) ?? (param && intentOf(param));
        const text = fields[f] ?? "";
        return (
          <div key={f}>
            <Field
              label={info.label}
              rows={info.rows ?? 2}
              value={text}
              hint={was && was[f] !== undefined && was[f] !== text ? "Changed by you." : info.hint}
              onCommit={(t) => onField(f, t)}
            />
            <Fold title={intent?.open === false ? "Locked: the search leaves it alone" : onIntent && intent ? "Borrow a phrase, or lock it" : "Borrow a phrase"}>
              {onIntent && intent && <Tick label="The search may rewrite it" checked={intent.open} onTick={(open) => onIntent({ ...intent, open })} />}
              <Borrow field={f} onTake={(t) => onField(f, [text, t].filter(Boolean).join("\n"))} />
            </Fold>
          </div>
        );
      })}
      {rest.length > 0 && (
        <div>
          <p className="quiet">Add a part</p>
          <Choice label="Add a part" options={rest.map(([f, i]) => ({ value: f, label: i.label }))} value={null} onPick={(f) => setAdded([...added, f])} />
        </div>
      )}
    </div>
  );
}

/** The shape a step's answer must have: its fields, what each is for, and which are graded. */
export function AnswerShape({
  schema,
  answers,
  types,
  onChange,
}: {
  schema: Shape;
  answers?: readonly string[];
  types: readonly string[];
  onChange?: ((schema: Shape, answers?: string[]) => void) | undefined;
}) {
  const fields = shapeFields(schema);
  return (
    <div className="shape">
      {fields.map(([name, field]) => {
        const type = knobText(field.type) || "string";
        const says = typeof field.description === "string" ? field.description : "";
        const put = (to: Shape) => onChange?.(shapeWith(schema, name, [name, to]));
        const graded = answers?.includes(name) === true;
        return (
          <Fold
            key={name}
            title={
              <span className="knob">
                <span>
                  {name}
                  {says !== "" && <span className="line-sub">{says}</span>}
                </span>
                <strong>{graded ? "graded" : type}</strong>
              </span>
            }
          >
            {onChange && (
              <>
                <Field
                  label="Name"
                  value={name}
                  check={(t) => (t.trim() === "" || t.includes(".") || fields.some(([k]) => k === t.trim() && k !== name) ? "Another name: it is empty, holds a dot, or is taken." : null)}
                  onCommit={(t) => onChange(shapeWith(schema, name, [t.trim(), field]), answers?.map((a) => (a === name ? t.trim() : a)))}
                />
                <Field label="What the model writes here" value={says} onCommit={(t) => put({ ...field, description: t })} />
                <Select label="Kind" value={type} options={[...new Set([type, ...types])].map((t) => ({ value: t, label: t }))} onPick={(t) => put(retyped(field, t))} />
                {answers && (
                  <Tick
                    label="This is the answer that is graded"
                    checked={graded}
                    onTick={(on) => {
                      const next = fields.map(([k]) => k).filter((k) => (k === name ? on : answers.includes(k)));
                      if (next.length > 0) onChange(schema, next);
                    }}
                  />
                )}
                {fields.length > 1 && <Button onClick={() => onChange(shapeWith(schema, name, null))}>Take it out</Button>}
              </>
            )}
            {shapeFields(field).length > 0 && <AnswerShape schema={field} types={types} onChange={onChange && ((s) => put(s))} />}
          </Fold>
        );
      })}
      {onChange && <Button onClick={() => onChange(shapeAdd(schema))}>Add a field</Button>}
    </div>
  );
}

type PoolList = "active" | "packs";
const poolHeld = (p: OptimizerSetup["pools"][number], list: PoolList): string[] =>
  list === "active" ? p.active : p.packs.filter((x) => x.on).map((x) => x.name);

/** One item of a pool's list turned over, built on the pool the served draft holds at its turn in the queue. */
export function poolTurned(setup: OptimizerSetup, pool: string, list: PoolList, item: string): Record<string, { config: Record<string, unknown> }> {
  const now = setup.pools.find((p) => p.pool === pool);
  if (!now) return {};
  const was = poolHeld(now, list);
  return { [now.initializer]: { config: { [list]: was.includes(item) ? was.filter((x) => x !== item) : [...was, item] } } };
}

/** What an optimizer tries each round and what it may borrow for it. */
export function Tries({ setup, onTurn }: { setup: OptimizerSetup; onTurn?: (pool: string, list: PoolList, item: string) => void }) {
  return (
    <Section title={`${setup.arms_per_round} new versions a round`}>
      <p className="quiet">{setup.proposers.map((p) => p.makes).join(", ")}</p>
      {setup.pools
        .filter((p) => p.offered.length > 0 || p.packs.length > 0)
        .map((p) => {
          const lists = [
            { list: "packs" as const, items: p.packs.map((x) => ({ value: x.name, label: `${x.name} (${x.entries})` })) },
            { list: "active" as const, items: p.offered.map((x) => ({ value: x.path, label: x.label })) },
          ];
          return (
            <Fold key={p.pool} title={`It may borrow ${p.source === "packs" ? "proven phrases" : "your own examples"}`}>
              {lists.map(({ list, items }) =>
                items.length === 0 ? null : onTurn ? (
                  <Choice key={list} label={list} options={items} value={new Set(poolHeld(p, list))} onPick={(v) => onTurn(p.pool, list, v)} />
                ) : (
                  <p key={list} className="quiet">
                    {items.filter((i) => poolHeld(p, list).includes(i.value)).map((i) => i.label).join(", ") || "none"}
                  </p>
                ),
              )}
              {p.fills.map((f) => (
                <p key={f.part} className="quiet">
                  {f.entries} for {PROMPT_FIELD_INFO[f.part]?.label ?? f.part}
                  {f.most !== null && `, at most ${f.most} in one version`}
                </p>
              ))}
              {p.refused.map((r, i) => (
                <Said key={i} tone="warn" label={r.message} />
              ))}
            </Fold>
          );
        })}
    </Section>
  );
}
