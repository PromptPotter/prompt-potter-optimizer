import type { ReactNode } from "react";
import type { Said as Served } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { shownData } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";

const GLYPH: Record<Served["tone"], string> = { quiet: "·", success: "✓", live: "●", attention: "◆", warn: "!", danger: "✕" };

interface Props {
  tone?: Served["tone"];
  label: ReactNode;
  value?: string | null;
  sub?: ReactNode;
  detail?: string | null;
  /** The next step, as buttons. */
  children?: ReactNode;
}

/** The one state line: what is so, in the server's words, and what to do about it. */
export function Said({ tone = "quiet", label, value, sub, detail, children }: Props) {
  return (
    <div className={cx("said", `tone-${tone}`)} role={tone === "danger" ? "alert" : "status"}>
      <span className="said-mark" aria-hidden="true">
        {GLYPH[tone]}
      </span>
      <div>
        <p>
          {label}
          {value ? <strong> {value}</strong> : null}
        </p>
        {sub ? <p className="quiet">{sub}</p> : null}
        {detail ? <p className="quiet">{detail}</p> : null}
        {children !== undefined && children !== null && children !== false && <div className="acts">{children}</div>}
      </div>
    </div>
  );
}

/** A send or a read that was refused, where it happened. */
export function Failure({
  failure,
  children,
}: {
  failure: { message: string; errorId?: string | null } | null;
  children?: ReactNode;
}) {
  if (failure === null) return null;
  return (
    <Said tone="danger" label={failure.message} detail={failure.errorId ? `Error id ${failure.errorId}` : null}>
      {children}
    </Said>
  );
}

/** What a read stands for: its body, or why there is none. A failed re-read keeps the last figures and says so. */
export function Reading<T>({
  read,
  what,
  children,
}: {
  read: ReadResult<T>;
  what: string;
  children: (body: T) => ReactNode;
}) {
  const body = shownData(read);
  if (body !== null)
    return (
      <>
        {read.status === "failed" && <Said tone="warn" label={read.failure.message} sub="These are the last figures it sent." />}
        {children(body)}
      </>
    );
  if (read.status === "failed") return <Failure failure={read.failure} />;
  return (
    <p className="waiting" role="status">
      Reading {what}…
    </p>
  );
}
