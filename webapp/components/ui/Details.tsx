import { useState, type ReactNode } from "react";
import { useMediaQuery } from "@/lib/hooks/useMediaQuery";
import s from "./Details.module.css";

/** One labeled fact: the label names the field, the value is a served word or a `lib/format.ts` number. */
export interface DetailsFact {
  key: string;
  label: ReactNode;
  value: ReactNode;
}

// The phone breakpoint the CSS uses.
const PHONE = "(max-width: 880px)";

/** The one fold of a set of facts: open on a desktop, folded on a phone at mount; a person's toggle stands. */
export function Details({ summary, facts }: { summary: ReactNode; facts: readonly DetailsFact[] }) {
  const phone = useMediaQuery(PHONE);
  const [open, setOpen] = useState(!phone);
  return (
    <details className={s.details} open={open} onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary className={s.summary}>{summary}</summary>
      <dl className={s.facts}>
        {facts.map((f) => (
          <div key={f.key} className={s.fact}>
            <dt>{f.label}</dt>
            <dd>{f.value}</dd>
          </div>
        ))}
      </dl>
    </details>
  );
}
