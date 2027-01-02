import type { ComponentProps, ReactNode } from "react";
import { cx } from "@/lib/cx";
import { Chip } from "./Chip";
import { IconMore } from "./icons";
import { Popover } from "./Popover";
import s from "./Toolbar.module.css";

export function Toolbar({ className, ...props }: ComponentProps<"div">) {
  return <div {...props} className={cx(s.bar, className)} />;
}

export function ToolbarSpacer() {
  return <span className={s.spacer} aria-hidden="true" />;
}

// A header's trailing actions: in the row in a wide column, behind one ⋯ in a narrow one, so the header stays one row. A
// press inside closes the ⋯. The column's width is CSS's alone (a container query).
export function ToolbarFold({ label, actions }: { label: string; actions: ReactNode }) {
  return (
    <>
      <span className={s.phoneOnly}>
        <Popover
          align="right"
          renderTrigger={({ open, toggle }) => (
            <Chip icon on={open} expanded={open} ariaLabel={label} onClick={toggle}>
              <IconMore />
            </Chip>
          )}
        >
          {({ close }) => (
            // On the way up, once the pick's own handler ran: a close on the way down unmounts the pick before it fires.
            <div role="presentation" className={s.folded} onClick={(e) => (e.target as Element).closest("button, a") && close()}>
              {actions}
            </div>
          )}
        </Popover>
      </span>
      <span className={s.inline}>{actions}</span>
    </>
  );
}
