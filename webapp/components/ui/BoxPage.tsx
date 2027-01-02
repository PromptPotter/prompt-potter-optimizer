import {
  Activity,
  createContext,
  useCallback,
  useEffect,
  useEffectEvent,
  useMemo,
  useRef,
  useState,
  type ContextType,
  type CSSProperties,
  type KeyboardEvent,
  type PointerEvent as PointerPress,
  type ReactNode,
  type RefObject,
} from "react";
import type { BoxLeaf } from "@/lib/api/types";
import {
  boxId,
  fitted,
  isTied,
  laid,
  leavesOf,
  moved,
  resized,
  stands,
  type Aim,
  type BoxTree,
  type Laid,
  type Length,
  type Place,
  type Room,
  type Side,
} from "@/lib/boxes";
import { cx } from "@/lib/cx";
import { BusyPane } from "@/lib/state/busy";
import { followDrag } from "./drag";
import { IconGrip } from "./icons";
import { PaneColumn } from "./Pane";
import s from "./BoxPage.module.css";

// What a body asks of the page it stands on: whether a box stands there, whether that one shares its frame, each by its
// text, and whether boxes are moved there.
export const Standing = createContext<{ stands: (id: string) => boolean; tied: (id: string) => boolean; moves: boolean }>({
  stands: () => false,
  tied: () => false,
  moves: false,
});

// What a kind draws at one of its boxes: the head its pane wears, then the pane.
export type DrawBox = (box: Pick<BoxLeaf, "kind" | "of">) => Omit<NonNullable<ContextType<typeof PaneColumn>>, "grip"> & {
  body: ReactNode;
};

const KEY_STEP = 24;
// Within this of the page's edge means the edge, and this far inside a box means merge.
const EDGE = 26;
const MERGE = 0.27;
const ARROWS: Partial<Record<string, Side>> = { ArrowLeft: "left", ArrowRight: "right", ArrowUp: "top", ArrowDown: "bottom" };

const css = ({ share, gaps, tops }: Length): string => `calc(${share * 100}% + ${gaps} * var(--box-gap) + ${tops} * var(--tall-h, 12rem))`;
const at = ({ x, y, w, h }: Place): CSSProperties => ({ left: css(x), top: css(y), width: css(w), height: css(h) });
// The remote stands over the page's foot: a box that ends above it keeps no room for it, nor one right of it. What sizes
// itself (`data-tall`) scrolls in a box that has a height of its own.
const standsAt = (place: Place) =>
  ({
    ...at(place),
    ...((place.y.share + place.h.share < 0.999 || place.x.share > 0) && { "--pane-foot": "0px" }),
    ...(place.h.share > 0 && { "--box-own-h": "100%" }),
  }) as CSSProperties;

// The window the page stands in, and the box as tall as what it holds (`boxes.ts::Length.tops`), which says so by
// `data-tall`: its height is the page's to lay by.
function useRoom(page: RefObject<HTMLElement | null>, ids: string): Room | null {
  const [room, setRoom] = useState<Room | null>(null);
  useEffect(() => {
    const shown = page.current?.parentElement;
    if (!shown) return;
    const top = page.current!.querySelector<HTMLElement>("[data-tall]");
    const observer = new ResizeObserver((entries) => {
      const tall = top?.offsetHeight;
      if (tall !== undefined) page.current?.style.setProperty("--tall-h", `${tall}px`);
      const seen = entries.find(({ target }) => target === shown)?.contentRect;
      setRoom((was) => (seen ? { width: Math.floor(seen.width), height: Math.floor(seen.height), tall } : was && { ...was, tall }));
    });
    observer.observe(shown);
    if (top) observer.observe(top);
    return () => observer.disconnect();
  }, [page, ids]);
  return room;
}

const boxOf = (page: HTMLElement, id: string) => page.querySelector<HTMLElement>(`[data-box="${id}"]`);
// The room two or more boxes take together.
function around(page: HTMLElement, ids: readonly string[]): DOMRect {
  const rects = ids.flatMap((id) => boxOf(page, id)?.getBoundingClientRect() ?? []);
  const [left, top] = [Math.min(...rects.map((r) => r.left)), Math.min(...rects.map((r) => r.top))];
  return new DOMRect(left, top, Math.max(...rects.map((r) => r.right)) - left, Math.max(...rects.map((r) => r.bottom)) - top);
}

// The boxes on the reader's screen: one off it keeps its state and reads nothing (`<Activity>`), and asks for what moved
// once it is back. Stacked, it holds the height it had, or the page would jump. Null is every one, as until the observer
// first answers; stacked, until then the first alone.
function useOnScreen(page: RefObject<HTMLElement | null>, ids: string, stacked: boolean): ReadonlySet<string> | null {
  const [seen, setSeen] = useState<ReadonlySet<string> | null>(() => (stacked ? new Set(ids.split(" ").slice(0, 1)) : null));
  useEffect(() => {
    if (!page.current) return;
    const io = new IntersectionObserver((entries) => {
      setSeen((was) => {
        const next = new Set(was);
        for (const { target, isIntersecting, boundingClientRect } of entries) {
          const box = target as HTMLElement;
          if (isIntersecting) next.add(box.dataset.box!);
          else if (next.delete(box.dataset.box!)) box.style.setProperty("--held-h", `${boundingClientRect.height}px`);
        }
        return next;
      });
    });
    for (const box of page.current.querySelectorAll("[data-box]")) io.observe(box);
    return () => io.disconnect();
  }, [page, ids]);
  return seen;
}

// A tree of boxes drawn as the page's width holds it: every box a sibling of the next, placed by its share, so a moved one
// keeps its state and its scroll; the frames under them, a line or a gap between two. A move is one of what is drawn.
// Stacked, one column as tall as what it holds, where nothing is moved; `foot` stands under it. `still`, the boxes stand
// where everybody's do, and a grip shows on its head's hover alone.
export function BoxPage({
  tree: kept,
  draw,
  order,
  onMove,
  stacked,
  still = false,
  foot,
}: {
  tree: BoxTree;
  draw: DrawBox;
  // The boxes' order in the document, by kind, whatever moved: a node moved there would lose its scroll and its focus.
  order: readonly string[];
  onMove: (tree: BoxTree) => void;
  stacked: boolean;
  still?: boolean;
  foot?: ReactNode;
}) {
  const page = useRef<HTMLDivElement>(null);
  const room = useRoom(page, leavesOf(kept).map(boxId).join(" "));
  const fit = useCallback((tree: BoxTree) => (stacked || !room?.height ? tree : fitted(tree, room)), [stacked, room]);
  const tree = useMemo(() => fit(kept), [fit, kept]);
  const { boxes, frames, gaps } = useMemo(() => laid(tree), [tree]);
  const inOrder = ({ box: a }: { box: BoxLeaf }, { box: b }: { box: BoxLeaf }): number =>
    order.indexOf(a.kind) - order.indexOf(b.kind) || a.of.localeCompare(b.of, undefined, { numeric: true });
  const drawn = stacked ? boxes : boxes.toSorted(inOrder);
  const ids = drawn.map(({ box }) => boxId(box)).join(" ");
  const onScreen = useOnScreen(page, ids, stacked);
  const standing = useMemo(() => ({ stands: (id: string) => stands(tree, id), tied: (id: string) => isTied(tree, id), moves: !stacked }), [tree, stacked]);
  return (
    <Standing value={standing}>
      <div className={cx(s.scroll, stacked && "stacked", !stacked && frames.length === 1 && s.lone, still && s.still)}>
        <div className={s.page} ref={page} style={stacked || !room ? undefined : { minHeight: tree.size * room.height }}>
          {!stacked && frames.map(({ key, place }) => <div key={key} className={s.frame} style={at(place)} />)}
          {drawn.map(({ box, place }) => (
            <Box key={boxId(box)} box={box} place={stacked ? null : place} draw={draw} shows={onScreen === null || onScreen.has(boxId(box))} />
          ))}
          {!stacked &&
            room &&
            gaps.map((gap) => (
              <Gap
                key={[...gap.path, gap.i].join(".")}
                gap={gap}
                page={page}
                over={(tree.size - 1) * room.height}
                onShare={(share, by) => onMove(resized(tree, gap.path, gap.i, share, by / room.height))}
              />
            ))}
          {!stacked && <Mover page={page} tree={tree} fit={fit} draw={draw} onMove={onMove} />}
          {foot}
        </div>
      </div>
    </Standing>
  );
}

function Box({ box: { kind, of }, place, draw, shows }: { box: BoxLeaf; place: Place | null; draw: DrawBox; shows: boolean }) {
  const id = boxId({ kind, of });
  const moves = place !== null;
  const { body, column } = useMemo(() => {
    const { body: drawn, ...head } = draw({ kind, of });
    const grip = (
      <button type="button" className={s.grip} data-grip="" aria-label={`Move ${head.title}: drag it, or press an arrow`}>
        <IconGrip />
      </button>
    );
    return { body: drawn, column: moves ? { ...head, grip } : { ...head, menu: undefined } };
  }, [draw, kind, of, moves]);
  return (
    <BusyPane data-box={id} data-reading={column.reading} data-off={shows ? undefined : ""} className={cx("view", moves && s.box)} style={place ? standsAt(place) : undefined}>
      <Activity mode={shows ? "visible" : "hidden"}>
        <PaneColumn value={column}>{body}</PaneColumn>
      </Activity>
    </BusyPane>
  );
}

// Between two boxes: the line of one frame or the gap between two, dragged or stepped by the arrows. Drawn down, it takes
// from the box under it what that can spare; past that the page grows, *over* the window by so many px, and the boxes
// below move down as they stand. Drawn up, the page first loses what it had grown.
function Gap({
  gap: { dir, tied, before, after, least, share, place },
  page,
  over,
  onShare,
}: {
  gap: Laid["gaps"][number];
  page: RefObject<HTMLElement | null>;
  over: number;
  onShare: (share: number, by: number) => void;
}) {
  const row = dir === "row";
  // What both take, less the gap itself, and where the first one starts.
  const room = (el: HTMLElement) => {
    const own = el.getBoundingClientRect();
    const both = around(page.current!, [...before, ...after]);
    const gap = tied ? 0 : row ? own.width : own.height;
    return { from: (row ? both.left : both.top) + gap / 2, size: (row ? both.width : both.height) - gap };
  };
  const to = (size: number, px: number) => {
    const [low, under] = least;
    const first = Math.max(Math.min(low, size / 2), row ? Math.min(px, size - under) : px);
    const more = first - share * size;
    const spare = over >= 1 ? 0 : Math.max(0, (1 - share) * size - under);
    const by = row ? 0 : more > 0 ? Math.max(0, more - spare) : -Math.min(over, -more);
    onShare(first / (size + by), by);
  };
  const onPointerMove = (e: PointerPress<HTMLDivElement>) => {
    if (!e.currentTarget.hasPointerCapture(e.pointerId)) return;
    const { from, size } = room(e.currentTarget);
    to(size, (row ? e.clientX : e.clientY) - from);
  };
  const onKeyDown = (e: KeyboardEvent<HTMLDivElement>) => {
    const way = e.key === (row ? "ArrowLeft" : "ArrowUp") ? -1 : e.key === (row ? "ArrowRight" : "ArrowDown") ? 1 : 0;
    if (way === 0) return;
    const { size } = room(e.currentTarget);
    to(size, share * size + way * KEY_STEP);
    e.preventDefault();
  };
  return (
    // eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions -- a focusable separator is the ARIA window-splitter widget
    <div
      className={cx(s.gap, tied && s.tied)}
      style={at(place)}
      role="separator"
      aria-orientation={row ? "vertical" : "horizontal"}
      aria-label="Resize the boxes beside it"
      aria-valuenow={Math.round(share * 100)}
      tabIndex={0}
      onPointerDown={(e) => {
        e.preventDefault();
        e.currentTarget.setPointerCapture(e.pointerId);
      }}
      onPointerMove={onPointerMove}
      onKeyDown={onKeyDown}
    />
  );
}

const SAYS: Record<Side | "in", string> = { left: "Left of", right: "Right of", top: "Above", bottom: "Under", in: "In one frame with" };
const ALONE: Record<Side, string> = { left: "Its own column, left", right: "Its own column, right", top: "Its own row, above", bottom: "Its own row, under" };

interface Move {
  aim: Aim;
  next: BoxTree;
}

// The box being moved: by its head or its grip, or by the arrows on the grip. It draws the place the box would take.
function Mover({ page, tree, fit, draw, onMove }: { page: RefObject<HTMLElement | null>; tree: BoxTree; fit: (tree: BoxTree) => BoxTree; draw: DrawBox; onMove: (tree: BoxTree) => void }) {
  const [held, setHeld] = useState<{ id: string; to: Move | null } | null>(null);

  const moveTo = (id: string, aim: Aim | null): Move | null => {
    const target = aim?.at && boxOf(page.current!, aim.at)?.getBoundingClientRect();
    const next = aim && moved(tree, id, aim, !target || target.width > 700);
    return next && { aim, next };
  };
  const aimAt = (x: number, y: number): Aim | null => {
    const all = page.current!.parentElement!.getBoundingClientRect();
    const edges = [["left", x - all.left], ["right", all.right - x], ["top", y - all.top], ["bottom", all.bottom - y]] as const;
    const edge = edges.find(([, off]) => off < EDGE);
    if (edge) return { at: null, side: edge[0] };
    for (const { box } of laid(tree).boxes) {
      const r = boxOf(page.current!, boxId(box))!.getBoundingClientRect();
      const sides = [["left", (x - r.left) / r.width], ["right", (r.right - x) / r.width], ["top", (y - r.top) / r.height], ["bottom", (r.bottom - y) / r.height]] as const;
      if (sides.some(([, off]) => off < 0)) continue;
      const [side, off] = sides.reduce((a, b) => (b[1] < a[1] ? b : a));
      return { at: boxId(box), side: off > MERGE ? "in" : side };
    }
    return null;
  };

  const step = useEffectEvent((e: globalThis.KeyboardEvent) => {
    const side = ARROWS[e.key];
    const id = (e.target as Element).closest("[data-grip]")?.closest<HTMLElement>("[data-box]")?.dataset.box;
    if (!side || !id) return;
    e.preventDefault();
    const to = moveTo(id, { at: neighbour(page.current!, tree, id, side), side });
    if (to) onMove(to.next);
  });
  const drag = useEffectEvent((id: string, e: PointerEvent) => setHeld({ id, to: moveTo(id, aimAt(e.clientX, e.clientY)) }));
  const drop = useEffectEvent((id: string, e: PointerEvent) => {
    const to = moveTo(id, aimAt(e.clientX, e.clientY));
    if (to) onMove(to.next);
  });
  useEffect(() => {
    let follows: AbortController | null = null;
    const el = page.current;
    const stands = new AbortController();
    el?.addEventListener("keydown", (e) => step(e), { signal: stands.signal });
    el?.addEventListener(
      "pointerdown",
      (e) => {
        const id = pressed(e);
        if (id !== null) follows = followDrag(e, { move: (to) => drag(id, to), drop: (to) => drop(id, to), end: () => setHeld(null) });
      },
      { signal: stands.signal },
    );
    return () => {
      stands.abort();
      follows?.abort();
    };
  }, [page]);

  if (!held) return null;
  const taken = held.to && laid(fit(held.to.next)).boxes.find(({ box }) => boxId(box) === held.id);
  const by = held.to?.aim.at == null ? null : leavesOf(tree).find((l) => boxId(l) === held.to!.aim.at);
  return (
    <div className={cx(s.preview, !taken && s.nowhere)} style={taken ? at(taken.place) : undefined} role="status">
      {held.to && (by ? `${SAYS[held.to.aim.side]} ${draw(by).title}` : held.to.aim.side !== "in" && ALONE[held.to.aim.side])}
    </div>
  );
}

// The box a press takes hold of, by its text: on its grip, or with a mouse on its head past the controls there.
function pressed(e: PointerEvent): string | null {
  const on = e.target as Element;
  const grip = on.closest("[data-grip]");
  if (e.button !== 0 || (!grip && (e.pointerType === "touch" || on.closest("button,a,input,select,textarea,[role]")))) return null;
  return on.closest("[data-head]")?.closest<HTMLElement>("[data-box]")?.dataset.box ?? null;
}

// The box nearest on that side that stands beside it, by its text; null is the page's edge.
function neighbour(page: HTMLElement, tree: BoxTree, id: string, side: Side): string | null {
  const row = side === "left" || side === "right";
  const span = (box: string) => {
    const r = boxOf(page, box)!.getBoundingClientRect();
    const [from, to] = row ? [r.left, r.right] : [r.top, r.bottom];
    const [low, high] = row ? [r.top, r.bottom] : [r.left, r.right];
    return { low, high, near: side === "left" || side === "top" ? -to : from, far: side === "left" || side === "top" ? -from : to };
  };
  const own = span(id);
  const beside = leavesOf(tree)
    .map((l) => ({ box: boxId(l), ...span(boxId(l)) }))
    .filter((b) => b.box !== id && b.near >= own.far - 1 && b.low < own.high - 1 && b.high > own.low + 1);
  return beside.toSorted((a, b) => a.near - b.near)[0]?.box ?? null;
}
