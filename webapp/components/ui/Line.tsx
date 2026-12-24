import type { ReactNode } from "react";
import { cx } from "@/lib/cx";
import { useAddress, type SheetId } from "@/lib/nav";
import { useOpen } from "./Sheet";

export function Lines({ label, children }: { label?: string; children: ReactNode }) {
  return (
    <ul className="lines" aria-label={label}>
      {children}
    </ul>
  );
}

interface Props {
  mark?: ReactNode;
  title: ReactNode;
  sub?: ReactNode;
  value?: ReactNode;
  /** Under the words, the line's whole width: a strip, a track, a field. */
  under?: ReactNode;
  /** A control of its own, beside the press. */
  side?: ReactNode;
  to?: readonly [SheetId, (string | null)?] | undefined;
  /** Another subject's page. */
  href?: string | undefined;
  onPress?: (() => void) | undefined;
  /** Out of the race: still readable, no longer asking for the eye. */
  faded?: boolean;
  disabled?: boolean;
}

/** The one row of the one list: mark, sentence, number. It opens a sheet, acts, or only says. */
export function Line({ mark, title, sub, value, under, side, to, href, onPress, faded, disabled }: Props) {
  const open = useOpen();
  const { sheets } = useAddress();
  // The sheet beside shows this one.
  const on = to?.[1] !== undefined && sheets.some((s) => s.id === to[0] && s.key === to[1]);
  const body = (
    <>
      {mark !== undefined && <span className="line-mark">{mark}</span>}
      <span className="line-words">
        <span className="line-title">{title}</span>
        {sub !== undefined && sub !== null && sub !== "" && <span className="line-sub">{sub}</span>}
      </span>
      {value !== undefined && value !== null && <span className="line-value">{value}</span>}
      {under !== undefined && under !== null && <span className="line-under">{under}</span>}
    </>
  );
  const look = cx("line", on && "on", faded === true && "faded");
  return (
    <li>
      {to ? (
        <a className={look} {...open(to[0], to[1] ?? null)} aria-current={on ? "true" : undefined}>
          {body}
        </a>
      ) : href !== undefined ? (
        <a className={look} href={href}>
          {body}
        </a>
      ) : onPress ? (
        <button type="button" className={look} onClick={onPress} disabled={disabled}>
          {body}
        </button>
      ) : (
        <div className={look}>{body}</div>
      )}
      {side}
    </li>
  );
}

/** Depth in place: the exact term, the band, the raw value. */
export function Fold({ title, children, open }: { title: ReactNode; children: ReactNode; open?: boolean }) {
  return (
    <details className="fold" open={open}>
      <summary>{title}</summary>
      <div className="fold-in">{children}</div>
    </details>
  );
}

export function Section({ title, aside, children }: { title: ReactNode; aside?: ReactNode; children: ReactNode }) {
  return (
    <section>
      <h3>
        {title}
        {aside !== undefined && <span className="h-aside">{aside}</span>}
      </h3>
      {children}
    </section>
  );
}

/** Facts as pairs, read down. A value not served is left out by its caller or said as unknown, never drawn as zero. */
export function Facts({ rows }: { rows: readonly (readonly [ReactNode, ReactNode] | null | undefined | false | "")[] }) {
  return (
    <dl className="facts">
      {rows.map(
        (row, i) =>
          row && (
            <div key={i}>
              <dt>{row[0]}</dt>
              <dd>{row[1]}</dd>
            </div>
          ),
      )}
    </dl>
  );
}
