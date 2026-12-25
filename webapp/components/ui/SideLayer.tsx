import {
  createContext,
  useContext,
  useEffect,
  useEffectEvent,
  useId,
  useLayoutEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { createPortal } from "react-dom";
import { cx } from "@/lib/cx";

// One thing opened in the side panel. `from` is the place it opened in: a column by its family, the layer it stands
// over, or null where the shell itself opened it.
export interface Layer {
  id: string;
  from: string | null;
}

// The shell's side panel, as the place that reads it stands: its element (null until it is there), its layers as they
// opened, the one it draws, and the `from` of what opens here. Undefined where there is none: a phone, a host's page.
export const SideDock = createContext<
  | {
      at: HTMLElement | null;
      layers: readonly Layer[];
      drawn: string | null;
      stand: (layer: Layer) => () => void;
      from: string | null;
    }
  | undefined
>(undefined);

export type Step = { hasPrev: boolean; hasNext: boolean; onStep: (shift: -1 | 1) => void };

function typing(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  return target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName);
}

// What a press opens beside where it was pressed: a layer of the side panel, or a section in the flow where there is
// none. It says itself that it stands, so one an `<Activity>` hides does not, and another `subject` stands anew, on
// top. The one drawn hears the page's keys (`j` and `k` step, Escape closes); in the flow, its own column's.
export function SideLayer({
  subject,
  label,
  step,
  onClose,
  className,
  children,
}: {
  subject: unknown;
  label: string;
  step?: Step | undefined;
  onClose: () => void;
  className?: string | undefined;
  children: ReactNode;
}) {
  const dock = useContext(SideDock);
  const id = useId();
  const [el, setEl] = useState<HTMLElement | null>(null);
  const opener = useRef<(Element & HTMLOrSVGElement) | null>(null);
  const stand = dock?.stand;
  const from = dock?.from ?? null;
  useLayoutEffect(() => stand?.({ id, from }), [stand, id, from, subject]);

  const inFlow = dock === undefined;
  const drawn = inFlow || dock.drawn === id;
  const hear = useEffectEvent((e: KeyboardEvent, around: Element) => {
    if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || typing(e.target)) return;
    if ((inFlow && !around.contains(e.target as Node)) || document.querySelector('[aria-modal="true"]')) return;
    if (e.key === "Escape") onClose();
    else if (e.key === "j" && step?.hasNext) step.onStep(1);
    else if (e.key === "k" && step?.hasPrev) step.onStep(-1);
    else return;
    e.preventDefault();
  });
  useEffect(() => {
    const around = el?.closest(inFlow ? ".view" : ".views-row");
    if (!drawn || !el || !around) return;
    // A press in the views gives it the focus and closing hands it back; one in the sidebar keeps its own, and so does
    // somebody typing. A pressed mark of a drawing is an SVG element.
    const at = document.activeElement as (Element & HTMLOrSVGElement) | null;
    if (at && around.contains(at) && !el.contains(at) && !typing(at)) {
      opener.current = at;
      // The row's snapping undoes a least scroll, so a column the panel cuts short goes to the row's start.
      const column = inFlow ? null : at.closest(".view");
      if (column && column.getBoundingClientRect().right > el.getBoundingClientRect().left + 1)
        column.scrollIntoView({ block: "nearest", inline: "start" });
      el.focus({ preventScroll: true });
    }
    // The window's, so a control that spends a key (an open menu's Escape) goes first.
    const onKey = (e: KeyboardEvent) => hear(e, around);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("keydown", onKey);
      const now = document.activeElement;
      // Covered by a newer layer it still stands, and that one takes the focus.
      if (el.isConnected || !(now === document.body || around.contains(now))) return;
      requestAnimationFrame(() => opener.current?.focus({ preventScroll: true }));
    };
  }, [drawn, el, inFlow]);

  const layer = (
    <section ref={setEl} className={cx(!inFlow && "side-layer", className)} aria-label={label} tabIndex={-1} hidden={!drawn}>
      <SideDock value={dock && { ...dock, from: id }}>{children}</SideDock>
    </section>
  );
  return inFlow ? layer : dock.at && createPortal(layer, dock.at);
}
