import { createContext, useContext, useEffect, useId, useRef, type KeyboardEvent, type ReactNode } from "react";
import { cx } from "@/lib/cx";
import { readGap } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { Button } from "./Button";
import { IconClose } from "./icons";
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

// The same reading of the picked child subject: beside the body in a wide column, under it in a
// narrow one, in its place on a phone, where the column's close steps it back first.
export type PaneDetail = {
  label: string;
  actions?: ReactNode;
  step?: { hasPrev: boolean; hasNext: boolean; onStep: (shift: -1 | 1) => void };
  onClose: () => void;
  children: ReactNode;
};

type Read =
  | { read: ReadResult<unknown>; subject: string; idle?: ReactNode }
  | { read?: undefined; subject?: undefined; idle?: undefined };

const NOTHING_VIEWED = "No run is viewed yet.";

function typing(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  return target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName);
}

function Close({ label, onClose, className }: { label: string; onClose: () => void; className: string | undefined }) {
  return (
    <Button variant="ghost" className={cx(s.close, className)} aria-label={`Close ${label}`} onClick={onClose}>
      <IconClose />
    </Button>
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
  const own = useRef<HTMLElement>(null);
  const opened = useRef<HTMLElement>(null);
  const isOpen = detail !== null;
  // A detail opened from inside this pane takes the focus and hands it back on close, as a phone hides
  // the row that opened it; one opened from elsewhere leaves the focus where it is.
  useEffect(() => {
    const el = own.current;
    const opener = document.activeElement;
    if (!isOpen || !el || !(opener instanceof HTMLElement) || !el.contains(opener)) return;
    opened.current?.focus({ preventScroll: true });
    return () => {
      const at = document.activeElement;
      if (at === document.body || el.contains(at)) opener.focus({ preventScroll: true });
    };
  }, [isOpen]);

  // React's own event, so a control inside that spends a key (an open menu's Escape) goes first.
  const onKeyDown = (e: KeyboardEvent<HTMLElement>) => {
    if (!detail || e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || typing(e.target)) return;
    if (e.key === "Escape") detail.onClose();
    else if (e.key === "j" && detail.step?.hasNext) detail.step.onStep(1);
    else if (e.key === "k" && detail.step?.hasPrev) detail.step.onStep(-1);
    else return;
    e.preventDefault();
  };

  const gap = stands.read ? readGap(stands.read) : null;
  const body = gap ? (
    <ReadState
      read={gap}
      subject={stands.subject!}
      idle={<Unasked>{stands.idle ?? <Empty>{NOTHING_VIEWED}</Empty>}</Unasked>}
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
      {/* eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions -- the frame hears its detail's keys; its controls stay the controls */}
      <section
        ref={own}
        className={cx(s.pane, column && s.column, detail && s.withDetail, className)}
        aria-labelledby={column ? titleId : undefined}
        tabIndex={column ? -1 : undefined}
        onKeyDown={onKeyDown}
      >
        {(column !== null || toolbar !== undefined || detail !== null) && (
          <Toolbar className={s.head}>
            {column && (
              <h2 id={titleId} className={s.title}>
                {column.title}
              </h2>
            )}
            {toolbar}
            {detail && <Close label={detail.label} onClose={detail.onClose} className={s.atPhone} />}
            {columnClose && (
              <Close label={column!.title} onClose={columnClose} className={detail ? s.pastPhone : undefined} />
            )}
          </Toolbar>
        )}
        <div className={s.split}>
          <div className={cx(s.body, column && "content")}>
            {column && column.reading !== "document" ? <div className="box-grid">{body}</div> : body}
          </div>
          {detail && (
            <section ref={opened} className={s.detail} aria-label={detail.label} tabIndex={-1}>
              <Toolbar className={s.detailHead}>
                <span className={s.detailTitle}>{detail.label}</span>
                {detail.actions}
                {detail.step && (
                  <>
                    <Button
                      variant="ghost"
                      aria-label={`Before ${detail.label} (k)`}
                      disabled={!detail.step.hasPrev}
                      onClick={() => detail.step?.onStep(-1)}
                    >
                      ↑
                    </Button>
                    <Button
                      variant="ghost"
                      aria-label={`After ${detail.label} (j)`}
                      disabled={!detail.step.hasNext}
                      onClick={() => detail.step?.onStep(1)}
                    >
                      ↓
                    </Button>
                  </>
                )}
                <Close label={detail.label} onClose={detail.onClose} className={s.pastPhone} />
              </Toolbar>
              {detail.children}
            </section>
          )}
        </div>
      </section>
    </PaneColumn>
  );
}
