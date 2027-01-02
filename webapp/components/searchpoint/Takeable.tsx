import { useEffect, useRef, useState, type CSSProperties, type PointerEvent, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { Button, followDrag, HoverCard, IconPlus } from "@/components/ui";
import { cx } from "@/lib/cx";
import { elementId, promptFieldLabel } from "@/lib/derivations";
import type { Offer } from "@/lib/hooks/useNewCandidate";
import { putBack, setDragged, take } from "@/lib/state/new-candidate";
import s from "./elements.module.css";

const NEW_CANDIDATE = "[data-new-candidate]";

// What is dragged there with a mouse or a pen; a finger scrolls, and presses `TakePress`.
export function Takeable({ offer, className, style, children }: { offer: Offer | null; className?: string | undefined; style?: CSSProperties | undefined; children: ReactNode }) {
  const [at, setAt] = useState<{ left: number; top: number } | null>(null);
  const follows = useRef<AbortController | null>(null);
  useEffect(
    () => () => {
      follows.current?.abort();
      setDragged(false);
    },
    [],
  );
  const one = offer?.refused === null ? offer.one : null;
  const onPointerDown = (e: PointerEvent) => {
    if (one === null || e.button !== 0 || e.pointerType === "touch") return;
    follows.current = followDrag(e, {
      move: ({ clientX, clientY }) => {
        setAt({ left: clientX, top: clientY });
        setDragged(true);
      },
      drop: ({ clientX, clientY }) => {
        if (document.elementFromPoint(clientX, clientY)?.closest(NEW_CANDIDATE)) take(offer!.cycle, one);
      },
      end: () => {
        setAt(null);
        setDragged(false);
      },
    });
  };
  return (
    <div className={cx(className, one && s.takeable)} style={style} onPointerDown={onPointerDown}>
      {children}
      {at &&
        one &&
        createPortal(
          <span className={cx(s.chip, s.ghost)} style={{ ...at, "--ink": one.ink } as CSSProperties}>
            {promptFieldLabel(one.key)}
          </span>,
          document.body,
        )}
    </div>
  );
}

// The same by a press: in, and pressed again back to the best's. Refused, it says why before the press.
export function TakePress({ offer: { one, cycle, over, on, refused } }: { offer: Offer }) {
  return (
    <HoverCard content={refused ?? (on ? `In the new candidate: press to go back to what ${over} has.` : "Into the new candidate")} layout="control" focusable={refused !== null}>
      <Button
        variant="ghost"
        aria-pressed={on}
        disabled={refused !== null}
        aria-label={`${promptFieldLabel(one.key)} of ${one.from} into the new candidate`}
        onClick={() => (on ? putBack(cycle, elementId(one)) : take(cycle, one))}
      >
        <IconPlus />
      </Button>
    </HoverCard>
  );
}
