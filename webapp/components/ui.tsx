// One of each: icon, state line, number, act, list, chart, field, fold, gate. Every box is made of these.

import { Component, useEffect, useId, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import { buildIsStale } from "@/lib/api";
import type { Estimate, MeasuredLift, PairedReading, Refusal, Said, Tone } from "@/lib/api/types";
import { LIFT_SIDE_INFO } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { readPaired, refusalText } from "@/lib/derivations";
import { readGap } from "@/lib/hooks/useRead";
import { useDialogA11y } from "@/lib/hooks/useDialogA11y";
import { renderMarkdownSafe } from "@/lib/markdown";
import type { ReadResult } from "@/lib/read-cache";
import { STORAGE_KEYS } from "@/lib/storage-keys";
import { VENDOR_MARKS } from "./ui/vendor-marks.generated";

const ICONS = {
  home: "M10 3 4 8l6 5",
  fold: "m4 6 4 4 4-4",
  full: "M9.5 3H13v3.5M6.5 13H3V9.5M13 3 9 7M3 13l4-4",
  beside: "M2.5 3h11v10h-11zM9 3v10",
  away: "m4 4 8 8m0-8-8 8",
  send: "M8 13V3M4 7l4-4 4 4",
  file: "M4 2.5h5l3 3v8H4zM9 2.5v3h3",
  lock: "M4.5 7V5a3.5 3.5 0 0 1 7 0v2M3.5 7h9v6h-9z",
  open: "M4.5 7V5a3.5 3.5 0 0 1 6.8-1M3.5 7h9v6h-9z",
  go: "m6 4 4 4-4 4",
  up: "M8 13V3M4 7l4-4 4 4",
  you: "M8 8a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM3 13.5c.6-2.4 2.500-3.500 5-3.500s4.400 1.100 5 3.500",
  hold: "M5 2.500h6v11l-3-2.500-3 2.500z",
  news: "M2 6.500v3h2.500L10 13V3L4.500 6.500zM12 6a2.500 2.500 0 0 1 0 4",
} as const;

export function Icon({ name, on = false }: { name: keyof typeof ICONS; on?: boolean }) {
  return (
    <svg className="icon" viewBox="0 0 16 16" width="18" height="18" aria-hidden="true" fill={on ? "currentColor" : "none"} stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d={ICONS[name]} />
    </svg>
  );
}

export function IconButton({ icon, label, onPress, on }: { icon: keyof typeof ICONS; label: string; onPress: () => void; on?: boolean }) {
  return (
    <button type="button" className="icon-button" aria-label={label} title={label} aria-pressed={on} onClick={onPress}>
      <Icon name={icon} on={on === true} />
    </button>
  );
}

// A model's maker, drawn from the build's own marks.
export function Vendor({ vendor }: { vendor: string }) {
  const paths = VENDOR_MARKS[vendor]?.paths;
  return paths ? (
    <svg className="vendor" viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" fill="currentColor">
      {paths.map((d) => (
        <path key={d} d={d} />
      ))}
    </svg>
  ) : null;
}

// A tone is a shape before it is a colour.
const TONE_SHAPE: Record<Tone, ReactNode> = {
  quiet: <circle cx="5" cy="5" r="2" />,
  success: <path d="M1.500 5.500 4 8l4.500-6" fill="none" strokeWidth="1.800" />,
  live: <circle cx="5" cy="5" r="3.500" />,
  attention: <circle cx="5" cy="5" r="3" fill="none" strokeWidth="1.800" />,
  warn: <path d="M5 1.500 9 8.500H1z" fill="none" strokeWidth="1.500" />,
  danger: <path d="m2 2 6 6m0-6-6 6" strokeWidth="2" />,
};
export function Dot({ tone }: { tone: Tone }) {
  return (
    <svg className={cx("dot", `is-${tone}`)} viewBox="0 0 10 10" width="10" height="10" aria-hidden="true" fill="currentColor" stroke="currentColor" strokeLinecap="round" strokeLinejoin="round">
      {TONE_SHAPE[tone]}
    </svg>
  );
}

// The one state line: a served sentence with its tone, and what to do next under it.
export function Say({ said, children, loud = false }: { said: Partial<Said> & Pick<Said, "tone" | "label">; children?: ReactNode; loud?: boolean }) {
  const { tone, label, value, sub, detail } = said;
  return (
    <div className={cx("say", `is-${tone}`)} role={loud || tone === "danger" ? "alert" : undefined}>
      <Dot tone={tone} />
      <div>
        <p>
          {label}
          {value ? <b> {value}</b> : null}
        </p>
        {sub ? <p className="quiet">{sub}</p> : null}
        {detail ? <p className="quiet">{detail}</p> : null}
        {children ? <div className="acts">{children}</div> : null}
      </div>
    </div>
  );
}

export const Refused = ({ refusal }: { refusal: Refusal | null | undefined }) =>
  refusal ? <Say said={{ tone: "warn", label: refusalText(refusal) }} /> : null;
export const Failure = ({ failure }: { failure: { message: string } | null | undefined }) =>
  failure ? <Say loud said={{ tone: "danger", label: failure.message }} /> : null;
export const Quiet = ({ children }: { children: ReactNode }) => <p className="quiet">{children}</p>;

// What a read stands in for: nothing asked, on its way, or refused in the server's words, and over a body it kept a
// line that it could not be read again. Never an empty body.
export function Reading<T>({ read, what, children }: { read: ReadResult<T>; what: string; children: (data: T) => ReactNode }) {
  const gap = readGap(read);
  if (gap === null) {
    const data = read.status === "ready" ? read.data : read.status === "idle" ? null : read.kept;
    return (
      <>
        {read.status === "failed" ? <Say said={{ tone: "warn", label: read.failure.message }} /> : null}
        {children(data as T)}
      </>
    );
  }
  if (gap.status === "failed") return <Say loud said={{ tone: gap.failure.kind === "gone" ? "attention" : "danger", label: gap.failure.message }} />;
  return (
    <p className="quiet wait" role="status">
      Reading {what}
    </p>
  );
}

// A number: what it is, what it is of, how wide it could be.
export function Fig({ name, value, note, tone }: { name: ReactNode; value: ReactNode; note?: ReactNode; tone?: Tone | undefined }) {
  return (
    <div className="fig">
      <dt>{name}</dt>
      <dd className={cx(tone && `is-${tone}`)}>
        {value}
        {note ? <small>{note}</small> : null}
      </dd>
    </div>
  );
}
export const Figs = ({ children }: { children: ReactNode }) => <dl className="figs">{children}</dl>;

// A lift between two setups on one set of examples, or why there is none.
export function Lift({ pair, short = false }: { pair: PairedReading | null | undefined; short?: boolean }) {
  if (!pair) return null;
  const read = readPaired(pair);
  if (!read.read) return <span className="quiet">{short ? read.label : read.sentence}</span>;
  return (
    <span className={cx("lift", `is-${LIFT_SIDE_INFO[read.lift.side].tone}`)}>
      {read.lift.estimate.point}
      {!short && read.lift.estimate.band ? <small> {read.lift.estimate.band}</small> : null}
    </span>
  );
}
export const liftWords = (lift: MeasuredLift): string => LIFT_SIDE_INFO[lift.side].sentence;
export const level = (e: Estimate | null | undefined): string => e?.point ?? "?";

// A button that files one thing: what it says while it is out, and under it what came back. `ask` is said, and
// agreed to, before anything is sent that cannot be taken back.
export function Act({
  label,
  onPress,
  busy,
  off = null,
  ask,
  main = false,
  failure,
}: {
  label: ReactNode;
  onPress: () => void;
  // What it says while its send is out; false where none is.
  busy?: string | false | undefined;
  // Why it cannot be pressed now.
  off?: string | null | undefined;
  ask?: ReactNode;
  main?: boolean;
  failure?: { message: string } | null | undefined;
}) {
  const [asking, setAsking] = useState(false);
  const why = useId();
  const out = typeof busy === "string";
  if (asking && !out) {
    return (
      <div className="asking" role="group" aria-label="Before this is sent">
        <div>{ask}</div>
        <div className="acts">
          <button
            type="button"
            className="act is-main"
            // The press moved here from the button it replaced.
            ref={(b) => b?.focus()}
            onClick={() => {
              setAsking(false);
              onPress();
            }}
          >
            {label}
          </button>
          <button type="button" className="act" onClick={() => setAsking(false)}>
            Leave it
          </button>
        </div>
      </div>
    );
  }
  return (
    <>
      <button
        type="button"
        className={cx("act", main && "is-main")}
        disabled={out || !!off}
        aria-describedby={off ? why : undefined}
        aria-busy={out || undefined}
        onClick={ask ? () => setAsking(true) : onPress}
      >
        {out ? busy : label}
      </button>
      {off ? (
        <span id={why} className="quiet why">
          {off}
        </span>
      ) : null}
      <Failure failure={failure} />
    </>
  );
}

export interface Row {
  key: string;
  lead?: ReactNode;
  line: ReactNode;
  sub?: ReactNode;
  fig?: ReactNode;
  tone?: Tone | undefined;
  on?: boolean | undefined;
  onPress?: (() => void) | undefined;
}

// Past this many a list shows its head and one press shows the rest.
const HEAD = 12;
export function List({ rows, name, empty, head = HEAD }: { rows: readonly Row[]; name: string; empty?: string; head?: number }) {
  const [all, setAll] = useState(false);
  if (rows.length === 0) return empty ? <Quiet>{empty}</Quiet> : null;
  const shown = all || rows.length <= head + 2 ? rows : rows.slice(0, head);
  return (
    <>
      <ul className="list" aria-label={name}>
        {shown.map(({ key, lead, line, sub, fig, tone, on, onPress }) => {
          const inside = (
            <>
              {tone ? <Dot tone={tone} /> : null}
              {lead !== undefined ? <span className="lead">{lead}</span> : null}
              <span className="line">
                <span>{line}</span>
                {sub ? <small>{sub}</small> : null}
              </span>
              {fig !== undefined ? <span className="num">{fig}</span> : null}
            </>
          );
          return (
            <li key={key}>
              {onPress ? (
                <button type="button" className="row" aria-current={on || undefined} onClick={onPress}>
                  {inside}
                </button>
              ) : (
                <div className="row">{inside}</div>
              )}
            </li>
          );
        })}
      </ul>
      {shown.length < rows.length ? (
        <button type="button" className="act" onClick={() => setAll(true)}>
          All {rows.length}
        </button>
      ) : null}
    </>
  );
}

export interface Bar {
  key: string;
  // Null is unknown and draws no bar.
  value: number | null;
  lo?: number | null | undefined;
  hi?: number | null | undefined;
  // What a reader hears and reads for it, its number included.
  text: string;
  is?: "lead" | "start" | "live" | "cut" | undefined;
}
export interface BarGroup {
  key: string;
  label: string;
  bars: readonly Bar[];
}

// The one chart: values with their bands on one axis from zero, in groups. One tab stop; arrows or a tap pick a bar,
// whose words stand under it. `mark` is one level drawn across every group.
export function Bars({ groups, name, mark, picked, onPick, top }: { groups: readonly BarGroup[]; name: string; mark?: number | null; picked: string | null; onPick: (key: string) => void; top?: number }) {
  const flat = groups.flatMap((g) => g.bars);
  const max = top ?? Math.max(...flat.flatMap((b) => [b.value, b.hi]).filter((v): v is number => typeof v === "number"), mark ?? Number.MIN_VALUE, Number.MIN_VALUE);
  const at = flat.findIndex((b) => b.key === picked);
  const box = useRef<HTMLDivElement>(null);
  const count = flat.length;
  // A chart wider than its box opens on its newest end.
  useEffect(() => {
    const el = box.current;
    if (el) el.scrollLeft = el.scrollWidth;
  }, [count]);
  if (count === 0) return null;
  const pct = (v: number) => `${Math.min(100, Math.max(0, (100 * v) / max))}%`;
  const step = (e: KeyboardEvent) => {
    const to = { ArrowRight: at + 1, ArrowLeft: at < 0 ? count - 1 : at - 1, Home: 0, End: count - 1 }[e.key];
    const bar = to === undefined ? undefined : flat[to];
    if (!bar) return;
    e.preventDefault();
    onPick(bar.key);
  };
  return (
    <div
      className="bars"
      ref={box}
      role="slider"
      tabIndex={0}
      aria-label={name}
      aria-valuemin={0}
      aria-valuemax={count - 1}
      aria-valuenow={Math.max(0, at)}
      aria-valuetext={flat[at]?.text ?? "none picked"}
      onKeyDown={step}
    >
      <div className="bars-plot" style={{ "--n": count + groups.length } as React.CSSProperties}>
        {typeof mark === "number" ? <div className="bars-mark" style={{ "--at": Math.min(1, mark / max) } as React.CSSProperties} /> : null}
        {groups.map((g) => (
          <div key={g.key} className="bars-group" style={{ flexGrow: g.bars.length }}>
            <div className="bars-well">
              {g.bars.map((b) => (
                // The slider holds the keys; a pointer picks the bar itself.
                <div key={b.key} className={cx("bar", b.is && `is-${b.is}`, b.key === picked && "is-picked")} role="presentation" onClick={() => onPick(b.key)}>
                  {b.value === null ? <i className="bar-none" /> : <i className="bar-fill" style={{ height: pct(b.value) }} />}
                  {typeof b.lo === "number" && typeof b.hi === "number" ? <i className="bar-band" style={{ bottom: pct(b.lo), height: `calc(${pct(b.hi)} - ${pct(b.lo)})` }} /> : null}
                </div>
              ))}
            </div>
            <span className="bars-label">{g.label}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

// A field, laid anew when what it was read from moves. It commits as it is left or on Enter; what it refuses stays
// typed, marked, and is not sent.
export function Field({
  name,
  value,
  onCommit,
  kind = "text",
  choices = [],
  check,
  hint,
  rows = 0,
  off = false,
  ...input
}: {
  name: string;
  value: string;
  onCommit: (value: string) => void;
  kind?: "text" | "number" | "choice" | "tick" | "file" | "secret";
  choices?: readonly { value: string; label: string }[] | undefined;
  check?: ((value: string) => boolean) | undefined;
  hint?: ReactNode;
  rows?: number | undefined;
  off?: boolean | undefined;
  placeholder?: string | undefined;
  min?: number | undefined;
  max?: number | undefined;
  step?: number | string | undefined;
}) {
  const id = useId();
  const [draft, setDraft] = useState(value);
  const [was, setWas] = useState(value);
  if (value !== was) {
    setWas(value);
    setDraft(value);
  }
  const bad = draft !== value && check !== undefined && !check(draft);
  const commit = () => {
    if (draft !== value && !bad) onCommit(draft);
  };
  const common = { id, disabled: off, "aria-invalid": bad || undefined, "aria-describedby": hint ? `${id}h` : undefined };
  const label = <label htmlFor={id}>{name}</label>;
  const said = hint ? (
    <small id={`${id}h`} className="quiet">
      {hint}
    </small>
  ) : null;
  if (kind === "tick") {
    return (
      <div className="field is-tick">
        <input type="checkbox" {...common} checked={value === "true"} onChange={(e) => onCommit(String(e.target.checked))} />
        {label}
        {said}
      </div>
    );
  }
  return (
    <div className="field">
      {label}
      {kind === "choice" ? (
        <select {...common} value={value} onChange={(e) => onCommit(e.target.value)}>
          {choices.some((c) => c.value === value) ? null : <option value={value}>{value || "Pick one"}</option>}
          {choices.map((c) => (
            <option key={c.value} value={c.value}>
              {c.label}
            </option>
          ))}
        </select>
      ) : rows > 0 ? (
        <textarea {...common} rows={rows} placeholder={input.placeholder} value={draft} onChange={(e) => setDraft(e.target.value)} onBlur={commit} />
      ) : (
        <input
          {...common}
          {...input}
          type={kind === "secret" ? "password" : "text"}
          autoComplete="off"
          inputMode={kind === "number" ? "decimal" : undefined}
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onBlur={commit}
          onKeyDown={(e) => {
            if (e.key === "Enter") commit();
          }}
        />
      )}
      {said}
    </div>
  );
}

export function Fold({ name, children, open = false }: { name: ReactNode; children: ReactNode; open?: boolean }) {
  const [shown, setShown] = useState(open);
  return (
    <details className="fold" open={shown} onToggle={(e) => setShown(e.currentTarget.open)}>
      <summary>
        {name}
        <Icon name="fold" />
      </summary>
      {shown ? <div className="fold-body">{children}</div> : null}
    </details>
  );
}

export function Copy({ text, label = "Copy" }: { text: string | (() => Promise<string>); label?: string }) {
  const [state, setState] = useState<"rest" | "done" | "failed">("rest");
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(typeof text === "string" ? text : await text());
      setState("done");
    } catch {
      setState("failed");
    }
  };
  return (
    <button type="button" className="act" onClick={() => void copy()} aria-live="polite">
      {state === "done" ? "Copied" : state === "failed" ? "The browser refused the copy" : label}
    </button>
  );
}

export const Markdown = ({ text }: { text: string }) => <div className="prose" dangerouslySetInnerHTML={{ __html: renderMarkdownSafe(text) }} />;
export const Pre = ({ children }: { children: ReactNode }) => (
  // A scroller a keyboard can reach.
  // eslint-disable-next-line jsx-a11y/no-noninteractive-tabindex
  <pre className="pre" tabIndex={0}>
    {children}
  </pre>
);

// A text cut where a reader pauses: its lines, a long line into its sentences.
const pieces = (text: string): string[] => text.split("\n").flatMap((l) => l.split(/(?<=[.!?:;”"])\s+/)).filter((p) => p.trim() !== "");

// What changed from *was* to *now*, by the longest run of pieces both keep.
function diffOf(was: string, now: string): { text: string; is: "kept" | "gone" | "new" }[] {
  const [a, b] = [pieces(was), pieces(now)];
  const len = Array.from({ length: a.length + 1 }, () => new Array<number>(b.length + 1).fill(0));
  for (let i = a.length - 1; i >= 0; i--)
    for (let j = b.length - 1; j >= 0; j--) len[i]![j] = a[i] === b[j] ? len[i + 1]![j + 1]! + 1 : Math.max(len[i + 1]![j]!, len[i]![j + 1]!);
  const out: ReturnType<typeof diffOf> = [];
  let [i, j] = [0, 0];
  while (i < a.length || j < b.length) {
    if (i < a.length && j < b.length && a[i] === b[j]) {
      out.push({ text: a[i]!, is: "kept" });
      i++;
      j++;
    } else if (j >= b.length || (i < a.length && len[i + 1]![j]! >= len[i]![j + 1]!)) out.push({ text: a[i++]!, is: "gone" });
    else out.push({ text: b[j++]!, is: "new" });
  }
  return out;
}

// The words that changed, with the piece before and after each; the rest is one press away.
export function Diff({ was, now }: { was: string; now: string }) {
  const [all, setAll] = useState(false);
  if (was === now) return <p className="text">{now}</p>;
  const parts = diffOf(was, now);
  const near = (i: number) => all || [i - 1, i, i + 1].some((n) => parts[n] !== undefined && parts[n].is !== "kept");
  const left = parts.filter((_, i) => !near(i)).length;
  return (
    <div className="diff">
      {parts.map(({ text, is }, i) =>
        !near(i) ? (
          near(i + 1) || i === parts.length - 1 ? (
            <p key={i} className="quiet" aria-hidden="true">
              …
            </p>
          ) : null
        ) : is === "kept" ? (
          <p key={i}>{text}</p>
        ) : is === "new" ? (
          <ins key={i}>
            <span className="sr">Added: </span>
            {text}
          </ins>
        ) : (
          <del key={i}>
            <span className="sr">Removed: </span>
            {text}
          </del>
        ),
      )}
      {left > 0 ? (
        <button type="button" className="act" onClick={() => setAll(true)}>
          The whole text
        </button>
      ) : null}
    </div>
  );
}

// The one thing that stands in the way of the thread: consent, sign-in, an account switched off.
export function Gate({ title, onClose, children }: { title: string; onClose?: () => void; children: ReactNode }) {
  const card = useDialogA11y(true, onClose);
  const id = useId();
  return (
    <div className="gate">
      <div className="gate-card" role="dialog" aria-modal="true" aria-labelledby={id} ref={card} tabIndex={-1}>
        <h2 id={id}>{title}</h2>
        {children}
        {onClose ? (
          <button type="button" className="act" onClick={onClose}>
            Close
          </button>
        ) : null}
      </div>
    </div>
  );
}

const MISSING_CHUNK = /dynamically imported module|Importing a module script failed|Unable to preload CSS/i;
const RELOAD_GUARD_MS = 20_000;

// A page built for another version of the server reloads once, by a time and not a flag, so a later rebuild heals too.
function reloadOnce(): void {
  try {
    const last = Number(sessionStorage.getItem(STORAGE_KEYS.chunkReloadAt));
    if (Date.now() - last < RELOAD_GUARD_MS) return;
    sessionStorage.setItem(STORAGE_KEYS.chunkReloadAt, String(Date.now()));
  } catch {
    // Without a stamp a reload could loop: the button is left to the reader.
    return;
  }
  window.location.reload();
}

export class ErrorBoundary extends Component<{ children: ReactNode; what?: string }, { error: Error | null }> {
  override state: { error: Error | null } = { error: null };
  static getDerivedStateFromError(error: Error) {
    return { error };
  }
  override componentDidCatch(error: Error): void {
    console.error("render error", error);
    if (this.stale(error)) reloadOnce();
  }
  stale = (error: Error) => buildIsStale() || MISSING_CHUNK.test(`${error.name} ${error.message}`);
  override render(): ReactNode {
    const { error } = this.state;
    if (error === null) return this.props.children;
    return (
      <Say
        loud
        said={{
          tone: "danger",
          label: this.stale(error) ? "This page was built for another version of the server." : `${this.props.what ?? "This page"} could not be drawn.`,
          sub: "Your run is untouched.",
          detail: error.message,
        }}
      >
        <button type="button" className="act" onClick={() => window.location.reload()}>
          Reload
        </button>
      </Say>
    );
  }
}
