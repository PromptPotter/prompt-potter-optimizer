import { createContext, useContext, useId, type ReactNode } from "react";
import { cx } from "@/lib/cx";
import { readGap } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { Button } from "./Button";
import { IconClose } from "./icons";
import { MenuSep, MoreMenu } from "./Menu";
import { Empty, ReadState, Unasked } from "./states";
import { Toolbar } from "./Toolbar";
import s from "./Pane.module.css";

// The four ways a view reads its subject.
export type Reading = "plot" | "rows" | "graph" | "document";

// The column a pane heads, handed down by what stands it there: a page, a box (`BoxPage.tsx`), the panel.
export const PaneColumn = createContext<{
  // What a screen reader calls it, and its head where the pane says no `name` of its own.
  title: string;
  reading: Reading;
  // What a box is moved by, and what else can be done with the box: last in the pane's one ⋯.
  grip?: ReactNode;
  menu?: ReactNode;
  onClose: (() => void) | null;
} | null>(null);

// `unasked` is what the body says while there is nothing to ask of.
type Read =
  | { read: ReadResult<unknown>; subject: string; unasked: string }
  | { read?: undefined; subject?: undefined; unasked?: undefined };

// The one frame of a view: under a column, its name, toolbar, actions, ⋯ and close; elsewhere a block with its toolbar
// alone. Until `read` has something to show, the body is that read's state.
export function Pane({
  name,
  toolbar,
  actions,
  menu,
  className,
  children,
  ...stands
}: {
  name?: ReactNode;
  toolbar?: ReactNode;
  actions?: ReactNode;
  menu?: ReactNode;
  className?: string | undefined;
  children: ReactNode;
} & Read) {
  const column = useContext(PaneColumn);
  const titleId = useId();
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
  return (
    <PaneColumn value={null}>
      <section className={cx(s.pane, column && s.column, className)} aria-labelledby={column ? titleId : undefined}>
        {(column !== null || toolbar !== undefined) && (
          <Toolbar className={s.head} data-head={column?.grip && ""}>
            {column?.grip}
            <div className={s.controls}>
              {column && (
                <h2 id={titleId} className={s.title} aria-label={name ? undefined : column.title}>
                  {name ?? column.title}
                </h2>
              )}
              {toolbar}
            </div>
            {column && (
              <span className={s.actions}>
                {actions}
                {(menu || column.menu) && (
                  <MoreMenu of={column.title}>
                    {menu}
                    {menu && column.menu && <MenuSep />}
                    {column.menu}
                  </MoreMenu>
                )}
                {column.onClose && (
                  <Button variant="ghost" aria-label={`Close ${column.title}`} onClick={column.onClose}>
                    <IconClose />
                  </Button>
                )}
              </span>
            )}
          </Toolbar>
        )}
        <div className={cx(s.body, column && "content")}>{column && column.reading === "rows" ? <div className="box-grid">{body}</div> : body}</div>
      </section>
    </PaneColumn>
  );
}
