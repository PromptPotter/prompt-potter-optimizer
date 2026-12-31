// The one drawing of a served change (`domain/change.py::Change`): a text as its - and + lines, a value as
// old, arrow, new. The sign is text, so a copy and a screen reader carry it; the colour only helps.
import type { Change, WrittenBy } from "@/lib/api/types";
import { AuthorMark } from "./AuthorMark";
import { cx } from "@/lib/cx";
import { promptFieldLabel } from "@/lib/derivations";
import s from "./Changed.module.css";

type Line = Change["lines"][number];

const SIGN = { same: " ", gone: "-", new: "+" } as const;
// The longest run drawn open; what is new is never folded.
const OPEN = { same: 2, gone: 8, new: Infinity } as const;

function Row({ sign, text, by }: Line) {
  const Tag = sign === "gone" ? "del" : sign === "new" ? "ins" : "span";
  return (
    <Tag className={cx(s.row, s[sign], by && s.signed)}>
      <span>{`${SIGN[sign]} ${text}`}</span>
      {by && <AuthorMark by={by} />}
    </Tag>
  );
}

function runsOf(lines: readonly Line[]): Line[][] {
  const runs: Line[][] = [];
  for (const line of lines) {
    const last = runs.at(-1);
    if (last?.[0]?.sign === line.sign) last.push(line);
    else runs.push([line]);
  }
  return runs;
}

export function ChangedValue({ was, now }: Record<"was" | "now", string | undefined>) {
  const unset = <span className={s.unset}>not set</span>;
  return (
    <span className={s.value}>
      {was ? <del>{was}</del> : unset}
      <span aria-hidden="true"> → </span>
      {now ? <ins>{now}</ins> : unset}
    </span>
  );
}

// `signed` draws each new line's own author, where they differ within the block.
function Changed({ change: { kind, lines }, signed }: { change: Change; signed: boolean }) {
  if (lines.every((l) => l.sign === "same")) return <p className="text-dim-sm">Only its spacing changed.</p>;
  const [gone, come] = (["gone", "new"] as const).map((sign) => lines.filter((l) => l.sign === sign));
  if (kind === "config" && gone!.length <= 1 && come!.length <= 1 && gone!.length + come!.length === lines.length) {
    return (
      <p className={s.lead}>
        <ChangedValue was={gone![0]?.text} now={come![0]?.text} />
      </p>
    );
  }
  return (
    <div className={s.card}>
      {runsOf(lines).map((run, i) => {
        const { sign } = run[0]!;
        const rows = run.map((line, j) => <Row key={j} {...line} by={signed ? line.by : null} />);
        return run.length <= OPEN[sign] ? (
          rows
        ) : (
          <details key={i} className="fold">
            <summary className={cx(s.row, s[sign])}>
              {SIGN[sign]} … {run.length} lines {sign === "same" ? "unchanged" : "taken out"}
            </summary>
            {rows}
          </details>
        );
      })}
    </div>
  );
}

/** A text being typed, as the one run of sentences it moves: nothing is served of it until it is sent. */
export function typedChange(at: string, was: string, now: string): Change {
  const [a, b] = [was, now].map((text) => text.split(/\n+|(?<=[.!?])\s+/).filter(Boolean)) as [string[], string[]];
  const alike = (x: string[], y: string[]) => [...x, null].findIndex((text, i) => text !== y[i]);
  const head = alike(a, b);
  const tail = alike(a.slice(head).reverse(), b.slice(head).reverse());
  const run = (sign: Line["sign"], texts: string[]) => texts.map((text) => ({ sign, text, by: null }));
  const moved = [...run("gone", a.slice(head, a.length - tail)), ...run("new", b.slice(head, b.length - tail))];
  return { at, kind: "prompt", lines: [...run("same", a.slice(0, head)), ...moved, ...run("same", a.slice(a.length - tail))] };
}

const nodeOf = (at: string) => at.slice(0, at.lastIndexOf("."));

// `written` is who wrote the whole of it, so of each block whose lines name nobody.
export function ChangeList({ changes, written }: { changes: readonly Change[]; written?: WrittenBy | null | undefined }) {
  const spans = new Set(changes.map((c) => nodeOf(c.at))).size > 1;
  return (
    <>
      {changes.map((change) => {
        const node = nodeOf(change.at);
        const key = change.at.slice(node.length + 1);
        const [first, ...others] = change.lines.filter((l) => l.sign === "new").map((l) => l.by);
        const signed = others.some((by) => by?.said !== first?.said);
        const by = first ?? written;
        return (
          <div key={change.at} className="stack-4">
            <span className="text-dim-sm">
              {spans && `${node} · `}
              <strong>{change.kind === "config" ? key : promptFieldLabel(key)}</strong>{" "}
              {!signed && by && <AuthorMark by={by} />}
            </span>
            <Changed change={change} signed={signed} />
          </div>
        );
      })}
    </>
  );
}
