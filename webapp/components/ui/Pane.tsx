import type { ReactNode } from "react";
import { cx } from "@/lib/cx";
import { readGap } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { Empty, ReadState, Unasked } from "./states";
import { Toolbar } from "./Toolbar";
import s from "./Pane.module.css";

type Read =
  | { read: ReadResult<unknown>; subject: string; idle?: ReactNode }
  | { read?: undefined; subject?: undefined; idle?: undefined };

// What a window's body or a fold holds: its row of controls, then its content, or its read's state until there
// is something to show. The frame round it is the window's (`desk/Desk`).
export function Pane({ toolbar, className, children, ...stands }: { toolbar?: ReactNode; className?: string; children: ReactNode } & Read) {
  const gap = stands.read ? readGap(stands.read) : null;
  return (
    <div className={cx(s.pane, className)}>
      {toolbar !== undefined && <Toolbar className={s.head}>{toolbar}</Toolbar>}
      {gap ? (
        <ReadState read={gap} subject={stands.subject!} idle={<Unasked>{stands.idle ?? <Empty>No run is open.</Empty>}</Unasked>}>
          {() => null}
        </ReadState>
      ) : (
        children
      )}
    </div>
  );
}
