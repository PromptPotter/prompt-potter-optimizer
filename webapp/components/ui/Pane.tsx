import { createContext, useContext, useId, type ReactNode } from "react";
import { cx } from "@/lib/cx";
import { readGap } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { Button } from "./Button";
import { IconClose } from "./icons";
import { SideDock, SideLayer, type Step } from "./SideLayer";
import { Empty, ReadState, Unasked } from "./states";
import { Toolbar } from "./Toolbar";
import s from "./Pane.module.css";

// The four ways a view reads its subject (`docs/specs/webapp-v2.md` § The end state).
export type Reading = "plot" | "rows" | "graph" | "document";

// The column a pane heads, handed down by the shell: a lone column's `onClose` is null.
export const PaneColumn = createContext<{
  title: string;
  reading: Reading;
  onClose: (() => void) | null;
} | null>(null);

// The same reading of the picked child subject, in the shell's side panel. Where there is none: beside the body in a
// wide column, under it in a narrow one, in its place in a phone's, where the column's close steps it back first.
export type PaneDetail = {
  // What it reads, by identity: another one, and one pressed again, stands on top.
  subject: unknown;
  label: string;
  actions?: ReactNode;
  step?: Step;
  onClose: () => void;
  children: ReactNode;
};

// `unasked` is what the body says while there is nothing to ask of.
type Read =
  | { read: ReadResult<unknown>; subject: string; unasked: string }
  | { read?: undefined; subject?: undefined; unasked?: undefined };

function Close({ label, onClose, className }: { label: string; onClose: () => void; className: string | undefined }) {
  return (
    <Button variant="ghost" className={cx(s.close, className)} aria-label={`Close ${label}`} onClick={onClose}>
      <IconClose />
    </Button>
  );
}

// A detail under its head: its name, actions, the steps to the rows beside it, its close.
export function Detail({ subject, label, actions, step, onClose, children }: PaneDetail) {
  return (
    <SideLayer subject={subject} label={label} step={step} onClose={onClose} className={s.detail}>
      <Toolbar className={s.detailHead}>
        <span className={s.detailTitle}>{label}</span>
        {actions}
        {step && (
          <>
            <Button
              variant="ghost"
              aria-label={`Before ${label} (k)`}
              disabled={!step.hasPrev}
              onClick={() => step.onStep(-1)}
            >
              ↑
            </Button>
            <Button
              variant="ghost"
              aria-label={`After ${label} (j)`}
              disabled={!step.hasNext}
              onClick={() => step.onStep(1)}
            >
              ↓
            </Button>
          </>
        )}
        <Close label={label} onClose={onClose} className={s.pastPhone} />
      </Toolbar>
      {children}
    </SideLayer>
  );
}

// The one frame of a view: under a column, its title, toolbar row, close and detail; elsewhere a block
// with no title or close. Until `read` has something to show, the body is that read's state.
export function Pane({
  toolbar,
  detail = null,
  className,
  children,
  ...stands
}: {
  toolbar?: ReactNode;
  detail?: PaneDetail | null;
  className?: string;
  children: ReactNode;
} & Read) {
  const column = useContext(PaneColumn);
  const titleId = useId();
  const inFlow = useContext(SideDock) === undefined ? detail : null;
  const gap = stands.read ? readGap(stands.read) : null;
  const body = gap ? (
    <ReadState
      read={gap}
      subject={stands.subject!}
      idle={<Unasked><Empty>{stands.unasked}</Empty></Unasked>}
    >
      {() => null}
    </ReadState>
  ) : (
    children
  );
  const columnClose = column?.onClose ?? null;
  return (
    <PaneColumn value={null}>
      {/* A column takes the focus of a press anywhere in it, so its keys reach the detail. */}
      <section
        className={cx(s.pane, column && s.column, inFlow && s.withDetail, className)}
        aria-labelledby={column ? titleId : undefined}
        tabIndex={column ? -1 : undefined}
      >
        {(column !== null || toolbar !== undefined || inFlow !== null) && (
          <Toolbar className={s.head}>
            {column && (
              <h2 id={titleId} className={s.title}>
                {column.title}
              </h2>
            )}
            {toolbar}
            {inFlow && <Close label={inFlow.label} onClose={inFlow.onClose} className={s.atPhone} />}
            {columnClose && (
              <Close label={column!.title} onClose={columnClose} className={inFlow ? s.pastPhone : undefined} />
            )}
          </Toolbar>
        )}
        <div className={s.split}>
          <div className={cx(s.body, column && "content")}>
            {column && column.reading !== "document" ? <div className="box-grid">{body}</div> : body}
          </div>
          {detail && <Detail {...detail} />}
        </div>
      </section>
    </PaneColumn>
  );
}
