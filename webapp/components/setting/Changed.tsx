// The one drawing of a served change (`domain/change.py::Change`): a text as its - and + lines, a value as
// old, arrow, new. The sign is text, so a copy and a screen reader carry it; the colour only helps.
import type { Change, WrittenBy } from "@/lib/api/types";
import { AuthorMark } from "./AuthorMark";
import { cx } from "@/lib/cx";
import { promptFieldLabel } from "@/lib/derivations";
import s from "./Changed.module.css";

type Line = Change["lines"][number];

const SIGN = { same: " ", gone: "-", new: "+" } as const;
// The longest run drawn open; what is new is never folded. Within the text it changed, that text stands whole.
const OPEN = { same: 2, gone: 8, new: Infinity } as const;
const OPEN_WITHIN = { same: Infinity, gone: 0, new: Infinity } as const;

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

// Who wrote its new lines, each once, in their order; none where they name nobody.
export const authorsOf = ({ lines }: Change): WrittenBy[] => [...new Map(lines.flatMap(({ by }) => (by ? [[by.said, by] as const] : []))).values()];

// Each new line is signed where several wrote them. `within` it is the changed text itself, in its host's box.
export function Changed({ change, within = false }: { change: Change; within?: boolean }) {
  const { kind, lines } = change;
  const signed = authorsOf(change).length > 1;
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
    <div className={cx(s.card, !within && s.framed)}>
      {runsOf(lines).map((run, i) => {
        const { sign } = run[0]!;
        const rows = run.map((line, j) => <Row key={j} {...line} by={signed ? line.by : null} />);
        return run.length <= (within ? OPEN_WITHIN : OPEN)[sign] ? (
          rows
        ) : (
          <details key={i} className="fold">
            <summary className={cx(s.row, s[sign])}>
              {SIGN[sign]} … {run.length === 1 ? "1 line" : `${run.length} lines`} {sign === "same" ? "unchanged" : "taken out"}
            </summary>
            {rows}
          </details>
        );
      })}
    </div>
  );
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
        const [first, ...others] = authorsOf(change);
        const by = others.length > 0 ? null : (first ?? written);
        return (
          <div key={change.at} className="stack-4">
            <span className="text-dim-sm">
              {spans && `${node} · `}
              <strong>{change.kind === "config" ? key : promptFieldLabel(key)}</strong>{" "}
              {by && <AuthorMark by={by} />}
            </span>
            <Changed change={change} />
          </div>
        );
      })}
    </>
  );
}
