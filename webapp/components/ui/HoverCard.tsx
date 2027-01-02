import { useCallback, useEffect, useRef, type CSSProperties, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { HOVER_CLOSE_GRACE_MS } from "@/lib/cadence";
import { cx } from "@/lib/cx";
import { EDGE, room, useAnchored, vertical } from "./overlay";
import { ownPress } from "./press";
import s from "./HoverCard.module.css";

const GAP = 8;
// Narrower than this beside its trigger on both sides (a phone), the card spans the viewport under
// or over the trigger instead: a phone's card beside a trigger cuts a four-column table (`SpendBuckets`).
const BESIDE_MIN = 360;

// Trigger geometry only — nothing measures the card, so late-arriving content can't strand it.
const anchor = (r: DOMRect): CSSProperties => {
  const vw = window.innerWidth;
  const toRight = vw - r.right - GAP - EDGE;
  const toLeft = r.left - GAP - EDGE;
  if (Math.max(toRight, toLeft) < BESIDE_MIN) {
    const v = vertical(r, GAP);
    return { position: "fixed", left: EDGE, ...v.at, ...room(vw - 2 * EDGE, v.h) };
  }
  const v = vertical(r, 0, true);
  return {
    position: "fixed",
    ...v.at,
    ...(toRight >= toLeft ? { left: r.right + GAP } : { right: vw - r.left + GAP }),
    ...room(Math.max(toRight, toLeft), v.h),
  };
};

export function HoverCard({
  content,
  className,
  layout = "inline",
  focusable = false,
  children,
}: {
  content: ReactNode;
  className?: string;
  // `control`: the frame stands alone as a tap target, never inside running text.
  layout?: "inline" | "block" | "control";
  // The trigger takes focus itself, for children that hold no control of their own.
  focusable?: boolean;
  children: ReactNode;
}) {
  const { trigger, setTrigger, at, show: place, close } = useAnchored(anchor);
  const cardRef = useRef<HTMLDivElement>(null);
  const timer = useRef(0);
  const pressed = useRef(false);
  // A control it holds was pressed: what it said is read, until the pointer comes again.
  const spent = useRef(false);
  const open = at !== null;

  const within = useCallback(
    (n: Node | null) => !!n && (!!trigger.current?.contains(n) || !!cardRef.current?.contains(n)),
    [trigger],
  );

  const show = useCallback(() => {
    window.clearTimeout(timer.current);
    place();
  }, [place]);

  // Hover is a mouse that MOVED over a half: content shifting under a resting pointer fires
  // `pointerenter` and no `pointermove`, and a card opened then covers what the pointer rests on.
  const moved = (e: { pointerType: string }) => {
    if (e.pointerType !== "mouse" || spent.current) return;
    if (open) window.clearTimeout(timer.current);
    else show();
  };

  // Never immediate: a pointer crossing the GAP is over neither half for a moment.
  const hide = useCallback(() => {
    timer.current = window.setTimeout(close, HOVER_CLOSE_GRACE_MS);
  }, [close]);

  // A held button is a drag-select in flight, so the release below closes it instead of this.
  const leave = useCallback(
    (e: { buttons: number }) => {
      if (e.buttons === 0) hide();
    },
    [hide],
  );

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      e.preventDefault();
      close();
    };
    const onUp = (e: PointerEvent) => {
      if (!within(e.target as Node)) hide();
    };
    document.addEventListener("keydown", onKey);
    document.addEventListener("pointerup", onUp);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("pointerup", onUp);
    };
  }, [open, close, hide, within]);

  useEffect(() => () => window.clearTimeout(timer.current), []);

  const Wrap = layout === "block" ? "div" : "span";
  return (
    <Wrap
      ref={setTrigger}
      className={s[layout]}
      tabIndex={focusable ? 0 : undefined}
      // Hover is a mouse's: a touch browser's compat mouse events after a tap open nothing.
      onPointerMove={moved}
      onPointerLeave={(e) => {
        spent.current = false;
        if (e.pointerType === "mouse") leave(e);
      }}
      // Focus a press gave is the press's: the release below decides, as iOS focuses a tapped span
      // only sometimes. A press lasts to its click, since a touch browser focuses after the release.
      // Any other focus on it is the keyboard's, and opens it; one in a portal it holds (a menu) is that portal's.
      onPointerDown={() => {
        pressed.current = true;
      }}
      onPointerUp={(e) => {
        if (e.pointerType !== "mouse" && ownPress(e.currentTarget, e.target)) show();
      }}
      onPointerCancel={() => {
        pressed.current = false;
      }}
      onClickCapture={(e) => {
        pressed.current = false;
        if (focusable || !trigger.current?.contains(e.target as Node)) return;
        spent.current = true;
        close();
      }}
      onFocus={(e) => {
        if (!pressed.current && within(e.target)) show();
      }}
      onBlur={(e) => {
        if (!within(e.relatedTarget)) hide();
      }}
    >
      {children}
      {at &&
        createPortal(
          <div
            ref={cardRef}
            className={cx(s.card, className)}
            role="note"
            style={at}
            onPointerMove={moved}
            onPointerLeave={(e) => {
              if (e.pointerType === "mouse") leave(e);
            }}
          >
            {content}
          </div>,
          document.body,
        )}
    </Wrap>
  );
}
