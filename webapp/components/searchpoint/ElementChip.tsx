import type { CSSProperties, ReactNode } from "react";
import { HoverCard, IconPin } from "@/components/ui";
import { cx } from "@/lib/cx";
import { promptFieldLabel, type HeldElement } from "@/lib/derivations";
import type { InkOf } from "@/lib/hooks/useLeaderEvidence";
import type { Offer } from "@/lib/hooks/useNewCandidate";
import { Takeable } from "./Takeable";
import s from "./elements.module.css";

const inked = (ink: string | null) => (ink === null ? undefined : ({ "--ink": ink } as CSSProperties));

// An element in small: its name on the colour of the candidate its text came with, `note` in that colour, and what
// else its host does with it beside them.
export function ElementChip({
  label,
  ink,
  note,
  offer = null,
  open,
  gone,
  onPress,
  children,
}: {
  label: string;
  // Null where it holds no text.
  ink: string | null;
  note?: string | undefined;
  offer?: Offer | null;
  open?: boolean;
  gone?: boolean;
  onPress: () => void;
  children?: ReactNode;
}) {
  return (
    <Takeable offer={offer} className={cx(s.chip, ink === null && s.empty)} style={inked(ink)}>
      <button type="button" className={cx("quiet-btn", s.name, gone && s.gone)} aria-expanded={open} onClick={onPress}>
        {label}
        {note && <span className={s.from}>{note}</span>}
      </button>
      {children}
    </Takeable>
  );
}

// An element every prompt of its step has.
export const AlwaysMark = () => (
  <HoverCard content="Every prompt of this step has it: its text changes, it is never taken out." focusable>
    <span className={s.mark} role="img" aria-label="Always there">
      <IconPin />
    </span>
  </HoverCard>
);

// What one candidate is made of as one small box an element: full where its text came in with this candidate, pale where
// it was there before, an outline where it has none.
export function ElementStrip({ held, at, inkOf, nameOf }: { held: readonly HeldElement[]; at: string; inkOf: InkOf; nameOf: (address: string) => string }) {
  const said = held.map(({ element: { node, key }, text }) => ({ id: `${node}.${key}`, name: promptFieldLabel(key), ink: text && inkOf(text.came), own: text?.came === at, from: text ? `from ${nameOf(text.came)}` : "empty" }));
  return (
    <HoverCard
      focusable
      content={
        <ul className={s.legend}>
          {said.map(({ id, name, ink, own, from }) => (
            <li key={id}>
              <span className={cx(s.cell, own && s.own, ink === null && s.empty)} style={inked(ink)} aria-hidden="true" />
              {name}
              <span className="text-dim">{from}</span>
            </li>
          ))}
        </ul>
      }
    >
      <span className={s.strip} role="img" aria-label={said.map(({ name, from }) => `${name} ${from}`).join(", ")}>
        {said.map(({ id, ink, own }) => (
          <span key={id} className={cx(s.cell, own && s.own, ink === null && s.empty)} style={inked(ink)} />
        ))}
      </span>
    </HoverCard>
  );
}
