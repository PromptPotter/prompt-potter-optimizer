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

type Holds = { facts: readonly DetailsFact[]; lazy?: never; open?: never } | { facts?: never; lazy: () => ReactNode; open?: boolean };

/** The one fold. A set of facts is open on a desktop and folded on a phone at mount; a `lazy` body is drawn, and
 * reads, only once it is opened. A person's toggle stands. */
export function Details({ summary, facts, lazy, open: opens = false }: { summary: ReactNode } & Holds) {
  const phone = useMediaQuery(PHONE);
  const [open, setOpen] = useState(lazy ? opens : !phone);
  return (
    <details className={s.details} open={open} onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary className={s.summary}>{summary}</summary>
      {lazy ? (
        open && <div className={s.body}>{lazy()}</div>
      ) : (
        <dl className={s.facts}>
          {facts.map((f) => (
            <div key={f.key} className={s.fact}>
              <dt>{f.label}</dt>
              <dd>{f.value}</dd>
            </div>
          ))}
        </dl>
      )}
    </details>
  );
}
