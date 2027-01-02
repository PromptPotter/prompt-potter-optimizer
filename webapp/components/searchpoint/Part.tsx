import { useState, type ReactNode } from "react";
import { ToolbarSpacer } from "@/components/ui";
import { cx } from "@/lib/cx";
import type { Offer } from "@/lib/hooks/useNewCandidate";
import { Takeable } from "./Takeable";
import s from "./elements.module.css";

export interface PartProps {
  label: string;
  text?: string | null | undefined;
  beside?: ReactNode;
  // At the line's end, once a hand is over it.
  marks?: ReactNode;
  // Under the line, folded or not.
  under?: ReactNode;
  changed?: boolean;
  opens?: boolean;
  offer?: Offer | null;
  children?: ReactNode;
  // Under what it holds, once it is open.
  more?: ReactNode;
}

// THE line of anything that holds a text: an element of a prompt, a field of one being written, what a step answered. Its
// name, what is said *beside* it, how long it is; pressed, what it holds: its *children*, else its text.
export function Part({ label, text = null, beside, marks, under, changed = false, opens = false, offer = null, children, more }: PartProps) {
  const [set, setOpen] = useState<boolean | null>(null);
  const open = set ?? opens;
  return (
    <section className={s.box} aria-label={label}>
      <Takeable offer={offer} className={s.head}>
        <button type="button" className={cx("quiet-btn", s.name, s.fold, changed && s.changed)} aria-expanded={open} onClick={() => setOpen(!open)}>
          {label}
        </button>
        {beside}
        <ToolbarSpacer />
        {text && <span className={cx("text-dim-xs", s.long)}>{text.length.toLocaleString()} characters</span>}
        {marks && <span className={s.marks}>{marks}</span>}
      </Takeable>
      {under}
      {open && (children ?? (text && <pre className={s.text}>{text}</pre>))}
      {open && more}
    </section>
  );
}
