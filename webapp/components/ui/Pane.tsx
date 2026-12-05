import { createContext, useContext, useEffect, useId, useRef, type ReactNode } from "react";
import { cx } from "@/lib/cx";
import { readGap } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { Button } from "./Button";
import { IconClose } from "./icons";
import { ReadState } from "./states";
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

// The same reading of the picked child subject. Its close is the pane's one close, so it steps back
// before the column goes.
export type PaneDetail = {
  label: string;
  actions?: ReactNode;
  step?: { hasPrev: boolean; hasNext: boolean; onStep: (shift: -1 | 1) => void };
  onClose: () => void;
  children: ReactNode;
};

type Read = { read: ReadResult<unknown>; subject: string } | { read?: undefined; subject?: undefined };

function typing(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  return target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName);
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
  const live = useRef(detail);
  useEffect(() => {
    live.current = detail;
  });
  useEffect(() => {
    const el = own.current;
    if (!el) return;
    const onKey = (e: KeyboardEvent) => {
      const d = live.current;
      if (!d || e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || typing(e.target)) return;
      if (e.key === "Escape") d.onClose();
      else if (e.key === "j" && d.step?.hasNext) d.step.onStep(1);
      else if (e.key === "k" && d.step?.hasPrev) d.step.onStep(-1);
      else return;
      e.preventDefault();
    };
    el.addEventListener("keydown", onKey);
    return () => el.removeEventListener("keydown", onKey);
  }, []);
  // An opened detail takes the focus: a narrow column hides the row that opened it, and its keys with it.
  const opened = useRef<HTMLElement>(null);
  const isOpen = detail !== null;
  useEffect(() => {
    if (isOpen) opened.current?.focus({ preventScroll: true });
  }, [isOpen]);

  const gap = stands.read ? readGap(stands.read) : null;
  const body = gap ? (
    <ReadState read={gap} subject={stands.subject!}>
      {() => null}
    </ReadState>
  ) : (
    children
  );
  const close = detail
    ? { label: detail.label, onClose: detail.onClose }
    : column?.onClose
      ? { label: column.title, onClose: column.onClose }
      : null;
  return (
    <PaneColumn value={null}>
      <section
        ref={own}
        className={cx(s.pane, column && s.column, detail && s.withDetail, className)}
        aria-labelledby={column ? titleId : undefined}
      >
        {(column !== null || toolbar !== undefined || close !== null) && (
          <Toolbar className={s.head}>
            {column && (
              <h2 id={titleId} className={s.title}>
                {column.title}
              </h2>
            )}
            {toolbar}
            {close && (
              <Button variant="ghost" className={s.close} aria-label={`Close ${close.label}`} onClick={close.onClose}>
                <IconClose />
              </Button>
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
                      aria-label="Previous row (k)"
                      disabled={!detail.step.hasPrev}
                      onClick={() => detail.step?.onStep(-1)}
                    >
                      ↑
                    </Button>
                    <Button
                      variant="ghost"
                      aria-label="Next row (j)"
                      disabled={!detail.step.hasNext}
                      onClick={() => detail.step?.onStep(1)}
                    >
                      ↓
                    </Button>
                  </>
                )}
              </Toolbar>
              {detail.children}
            </section>
          )}
        </div>
      </section>
    </PaneColumn>
  );
}
