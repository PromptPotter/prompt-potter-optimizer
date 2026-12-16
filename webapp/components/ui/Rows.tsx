import { createContext, useContext, useEffect, useId, useRef, useState, type CSSProperties, type FocusEvent, type KeyboardEvent, type ReactNode, type RefObject } from "react";
import { useVirtualizer } from "@tanstack/react-virtual";
import { cx } from "@/lib/cx";
import { encodeCyclePath } from "@/lib/ids";
import { useFlipped } from "@/lib/state/view-state";
import { useViewed } from "@/lib/state/workspace";
import { ownPress } from "./press";
import s from "./Rows.module.css";

// One row of any list, in the order served. `open` is set on a row that folds its children, and
// `press` on one a press acts on.
export interface RowItem {
  key: string;
  depth: number;
  kind: string;
  open?: boolean;
  press?: () => void;
}

// A list shorter than this mounts whole; a longer one mounts its window, each row measured as drawn.
const WINDOW_FROM_PX = 4000;
// `Rows.module.css`'s `--rows-row`, as the window estimates a row before it is measured.
const rowEstimate = () => (typeof matchMedia === "function" && matchMedia("(pointer: coarse)").matches ? 44 : 30);

// Where a list keeps its flipped rows: the subject its host names, else the viewed unit.
export function useRowFlips(subject: string | null | undefined) {
  const viewed = useViewed()?.path ?? null;
  return useFlipped(subject === undefined ? viewed && encodeCyclePath(viewed) : subject);
}

// What a skin spreads on a row's own element, whatever it draws there.
export interface RowAt {
  ref: ((el: Element | null) => void) | undefined;
  "data-index": number;
  "data-rows": string;
  tabIndex: 0 | -1;
  style: CSSProperties | undefined;
}

// The row the keys last reached, and the list that drew it: a list drawn inside a row of another
// (a tree's branch) shares the outermost's, so the whole of it is one tab stop.
interface Roving {
  reached: { key: string; rows: string } | null;
  reach: (to: { key: string; rows: string } | null) => void;
  root: RefObject<HTMLElement | null>;
}
const RovingScope = createContext<Roving | null>(null);

// The one core of every list of rows: its scroller, its window, its roving index and its keys. A
// skin flattens what it was served into `items` and draws each one `children` is asked for.
export function Rows<I extends RowItem>({
  items,
  activeKey = null,
  flip,
  role,
  ariaLabel,
  className,
  maxHeight,
  head,
  empty,
  children,
}: {
  items: readonly I[];
  // Scrolled into the window: a stepped-to row outside it would be active and unseen.
  activeKey?: string | null;
  flip: ((key: string) => void) | null;
  // "group" is a branch, drawn inside a row of the list it belongs to.
  role: "rowgroup" | "tree" | "group";
  ariaLabel?: string | undefined;
  className?: string | undefined;
  maxHeight?: string | undefined;
  // Drawn above the rows, inside the scroller.
  head?: ReactNode;
  empty: ReactNode;
  children: (item: I, at: RowAt) => ReactNode;
}) {
  const scrollRef = useRef<HTMLDivElement>(null);
  const bodyRef = useRef<HTMLDivElement>(null);
  const id = useId();
  const outer = useContext(RovingScope);
  const windowed = outer === null && items.length * rowEstimate() > WINDOW_FROM_PX;
  const virtual = useVirtualizer({
    count: items.length,
    getScrollElement: () => scrollRef.current,
    estimateSize: rowEstimate,
    overscan: 12,
    enabled: windowed,
  });

  const activeIndex = activeKey === null ? -1 : items.findIndex((it) => it.key === activeKey);
  useEffect(() => {
    if (activeIndex < 0) return;
    if (windowed) return void virtual.scrollToIndex(activeIndex, { align: "auto" });
    const scroller = scrollRef.current;
    const body = bodyRef.current;
    const el = body?.querySelector<HTMLElement>(`[data-index="${activeIndex}"]`);
    if (!scroller || !body || !el) return;
    // The sticky head covers the scroller's top by the body's own offset.
    const bottom = body.offsetTop + el.offsetTop + el.offsetHeight;
    if (el.offsetTop < scroller.scrollTop) scroller.scrollTop = el.offsetTop;
    else if (bottom > scroller.scrollTop + scroller.clientHeight) scroller.scrollTop = bottom - scroller.clientHeight;
  }, [windowed, activeIndex, virtual]);

  // One tab stop, on every list, so the keys reach a scroller too: the row the arrows last
  // reached, else the active one, else the first.
  const [own, setOwn] = useState<Roving["reached"]>(null);
  const reached = outer ? outer.reached : own;
  const reach = outer ? outer.reach : setOwn;
  const mine = reached?.rows === id;
  const reachedIndex = mine ? items.findIndex((it) => it.key === reached.key) : -1;
  // A branch holds the stop only while its own row is the reached one.
  const stop = reachedIndex >= 0 || outer !== null || reached !== null ? reachedIndex : Math.max(activeIndex, 0);
  // The reached row left the list (its data moved, or its branch closed): the stop returns to the default.
  const held = useRef(false);
  useEffect(() => {
    held.current = mine;
    if (mine && reachedIndex < 0) reach(null);
  });
  useEffect(() => () => void (held.current && reach(null)), [reach]);
  const toFocus = useRef<number | null>(null);
  useEffect(() => {
    if (toFocus.current === null) return;
    const el = bodyRef.current?.querySelector<HTMLElement>(`[data-index="${toFocus.current}"]`);
    if (!el) return;
    toFocus.current = null;
    el.focus();
  });

  // A row of this list alone: a branch's rows answer to the branch. `own` is false on a control inside it.
  const rowAt = (target: EventTarget): { el: HTMLElement; index: number; own: boolean } | null => {
    const el = target instanceof HTMLElement ? target.closest<HTMLElement>("[data-index]") : null;
    return el && el.dataset.rows === id ? { el, index: Number(el.dataset.index), own: ownPress(el, target) } : null;
  };

  const onKeyDown = (e: KeyboardEvent<HTMLDivElement>) => {
    const at = rowAt(e.target);
    const item = at && items[at.index];
    if (!at || !item || e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
    // The arrows have no meaning on a button, so one inside a row moves the row.
    if (!at.own && !(e.target instanceof HTMLElement && e.target.closest("button"))) return;
    const move = (by: number | "first" | "last") => {
      if (windowed) {
        const to = by === "first" ? 0 : by === "last" ? items.length - 1 : at.index + by;
        const next = items[Math.min(items.length - 1, Math.max(0, to))]!;
        toFocus.current = items.indexOf(next);
        virtual.scrollToIndex(toFocus.current, { align: "auto" });
        return reach({ key: next.key, rows: id });
      }
      // Every row drawn under the outermost list, branches and all, in the order drawn.
      const drawn = [...((outer ? outer.root.current : bodyRef.current)?.querySelectorAll<HTMLElement>("[data-index]") ?? [])];
      const to = by === "first" ? 0 : by === "last" ? drawn.length - 1 : drawn.indexOf(at.el) + by;
      drawn[Math.min(drawn.length - 1, Math.max(0, to))]?.focus();
    };
    if (e.key === "ArrowDown") move(1);
    else if (e.key === "ArrowUp") move(-1);
    else if (e.key === "Home") move("first");
    else if (e.key === "End") move("last");
    else if (e.key === "ArrowRight" && item.open === false) flip?.(item.key);
    else if (e.key === "ArrowLeft" && item.open === true) flip?.(item.key);
    // A button presses itself on Enter and Space; any other row is pressed here.
    else if ((e.key === "Enter" || e.key === " ") && at.own && at.el.tagName !== "BUTTON" && item.press) item.press();
    else return;
    e.preventDefault();
  };

  const onFocus = (e: FocusEvent<HTMLDivElement>) => {
    const at = rowAt(e.target);
    const key = at && items[at.index]?.key;
    if (key !== null && key !== undefined && !(mine && reached.key === key)) reach({ key, rows: id });
  };

  const placed: { index: number; start: number | null }[] = windowed
    ? virtual.getVirtualItems().map((v) => ({ index: v.index, start: v.start }))
    : items.map((_, index) => ({ index, start: null }));

  const body =
    items.length === 0 ? (
      empty
    ) : (
      <div
        ref={bodyRef}
        role={role}
        aria-label={ariaLabel}
        className={cx(s.body, !windowed && s.flow, className)}
        style={windowed ? { height: virtual.getTotalSize() } : undefined}
        onKeyDown={onKeyDown}
        onFocus={onFocus}
      >
        {placed.map(({ index, start }) => {
          const item = items[index];
          return item
            ? children(item, {
                ref: windowed ? virtual.measureElement : undefined,
                "data-index": index,
                "data-rows": id,
                tabIndex: index === stop ? 0 : -1,
                style: start === null ? undefined : { transform: `translateY(${start}px)` },
              })
            : null;
        })}
      </div>
    );
  if (outer) return body;
  return (
    <RovingScope.Provider value={{ reached, reach, root: bodyRef }}>
      <div ref={scrollRef} className={s.scroll} style={{ maxHeight }}>
        {head}
        {body}
      </div>
    </RovingScope.Provider>
  );
}

export const rowsItem = s.item;
