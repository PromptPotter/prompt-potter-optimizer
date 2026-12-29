// The one drawing of a served change (`domain/change.py::Change`): a text as its - and + lines, a value as
// old, arrow, new. The sign is text, so a copy and a screen reader carry it; the colour only helps.
import type { Change } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import s from "./Changed.module.css";

type Line = Change["lines"][number];

const SIGN = { same: " ", gone: "-", new: "+" } as const;
// The longest run drawn open; what is new is never folded.
const OPEN = { same: 2, gone: 8, new: Infinity } as const;

function Row({ sign, text }: Line) {
  const Tag = sign === "gone" ? "del" : sign === "new" ? "ins" : "span";
  return <Tag className={cx(s.row, s[sign])}>{`${SIGN[sign]} ${text}`}</Tag>;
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

export function Changed({ change }: { change: Change }) {
  const { kind, lines } = change;
  if (lines.every((l) => l.sign === "same")) return <p className="text-dim-sm">Only its spacing changed.</p>;
  const [gone, come] = (["gone", "new"] as const).map((sign) => lines.filter((l) => l.sign === sign));
  if (kind === "config" && gone!.length <= 1 && come!.length <= 1 && gone!.length + come!.length === lines.length) {
    return (
      <p className={s.value}>
        {gone![0] ? <del>{gone![0].text}</del> : <span className={s.unset}>not set</span>}
        <span aria-hidden="true"> → </span>
        {come![0] ? <ins>{come![0].text}</ins> : <span className={s.unset}>not set</span>}
      </p>
    );
  }
  return (
    <div className={s.card}>
      {runsOf(lines).map((run, i) => {
        const { sign } = run[0]!;
        const rows = run.map((line, j) => <Row key={j} {...line} />);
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
