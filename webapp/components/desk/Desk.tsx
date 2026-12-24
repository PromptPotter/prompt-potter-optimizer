import { Activity, memo, useCallback, useEffect, useLayoutEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import { createPortal } from "react-dom";
import { Button, Icon, IconClose, Menu, MenuCheck, MenuItem, MenuSep } from "@/components/ui";
import { cx } from "@/lib/cx";
import * as desks from "@/lib/desk";
import { laid, winId, type Drop, type Edge, type Placed, type Rect, type Side, type Win } from "@/lib/desk";
import { useMediaQuery } from "@/lib/hooks/useMediaQuery";
import { useEntry } from "@/lib/hooks/useRegistry";
import { BusyPane } from "@/lib/state/busy";
import { PinnedTo, closeWindow, deskNow, pinWindow, setDesk, takeOut, toFront, useDesk, useFront, usePick, useSolo, useViewed } from "@/lib/state/workspace";
import { WinSlot } from "./WinHead";
import { WINDOWS, useWindowTitle } from "./windows";

export const PHONE = "(max-width: 760px)";
const CALM = "(prefers-reduced-motion: reduce)";
const EASE = "cubic-bezier(.2,.8,.2,1)";
// A press moves this far before it is a drag, so a grip still opens its menu.
const SLACK = 6;
const STEP = 4;

const css = ({ x, y, w, h }: Rect) => ({ left: `${x}%`, top: `${y}%`, width: `${w}%`, height: `${h}%` });
const boxOf = (id: string) => document.getElementById(`win-${id}`);

interface Drag {
  win: Win;
  drop: Drop;
  // The rectangle the drop would fill, in percent of the desk.
  at: Rect;
}

// Where a window let go at *p* (percent of the desk) would stand: a tab on another's heading, docked at its
// near edge, else floating.
function dropAt(windows: readonly Placed[], id: string, p: { x: number; y: number }, headH: number): Omit<Drag, "win"> {
  const over = windows.findLast((w) => w.shown && w.id !== id && !w.floats && p.x >= w.at.x && p.x <= w.at.x + w.at.w && p.y >= w.at.y && p.y <= w.at.y + w.at.h);
  if (over) {
    const { x, y, w, h } = over.at;
    if (p.y - y < headH) return { drop: { on: over.id, side: "tab" }, at: over.at };
    const near: [Side, number, Rect][] = [
      ["left", (p.x - x) / w, { x, y, w: w / 2, h }],
      ["right", (x + w - p.x) / w, { x: x + w / 2, y, w: w / 2, h }],
      ["above", (p.y - y) / h, { x, y, w, h: h / 2 }],
      ["below", (y + h - p.y) / h, { x, y: y + h / 2, w, h: h / 2 }],
    ];
    const [side, far, at] = near.reduce((a, b) => (b[1] < a[1] ? b : a));
    if (far < 0.24) return { drop: { on: over.id, side }, at };
  }
  const float = { x: Math.min(62, Math.max(0, p.x - 19)), y: Math.min(40, Math.max(0, p.y - 2)) };
  return { drop: { float }, at: { ...float, w: 38, h: 60 } };
}

// Every open window, drawn flat and keyed by itself, so none remounts, re-reads or flickers wherever it goes.
// A wide screen places them by the tree; a phone lays the same ones in a row, one a screen. `stacked` is a
// host's page, which grows with them.
export function Desk({ stacked = false }: { stacked?: boolean }) {
  const desk = useDesk();
  const front = useFront();
  const phone = useMediaQuery(PHONE) && !stacked;
  const [drag, setDrag] = useState<Drag | null>(null);
  const [full, setFull] = useState<string | null>(null);
  const [said, setSaid] = useState("");
  const el = useRef<HTMLDivElement>(null);
  const { windows, edges } = laid(desk);
  const order = desks.windowsOf(desk).map(winId);
  const wide = !phone && !stacked;
  useMoves(el, windows, wide && drag === null);
  useStrip(el, phone, front, order);

  const whole = full !== null && order.includes(full) ? full : null;
  useEffect(() => {
    if (whole === null) return;
    const onKey = (e: globalThis.KeyboardEvent) => e.key === "Escape" && !e.defaultPrevented && setFull(null);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [whole]);

  const say = useCallback((words: string) => setSaid(words), []);
  const here = Math.max(0, order.indexOf(front.id));
  return (
    <>
      <div ref={el} className={cx("desk", phone && "is-strip", stacked && "is-stack", drag && "is-dragging", whole && "is-full")}>
        {windows.map((w) => (
          <Window
            key={w.id}
            placed={w}
            // A phone keeps the neighbours of the one in front ready, so a swipe never meets a blank.
            on={stacked || (phone ? Math.abs(order.indexOf(w.id) - here) <= 1 : whole === null ? w.shown : w.id === whole)}
            inFront={w.id === front.id}
            alone={order.length === 1}
            full={w.id === whole}
            wide={wide}
            z={w.floats ? 10 + windows.indexOf(w) : 0}
            onFull={setFull}
            onDrag={setDrag}
            say={say}
          />
        ))}
        {wide && whole === null && edges.map((e) => <EdgeBar key={`${e.path.join("-")}:${e.i}`} edge={e} host={el} />)}
        {drag && <div className="desk-target" style={css(drag.at)} aria-hidden="true" />}
      </div>
      <p className="sr-only" role="status">
        {said}
      </p>
    </>
  );
}

// A window that lands somewhere else glides there: one transform, measured before the paint, none of its layout.
function useMoves(host: { current: HTMLDivElement | null }, windows: readonly Placed[], glides: boolean) {
  const was = useRef(new Map<string, Rect>());
  useLayoutEffect(() => {
    const box = host.current;
    const next = new Map(windows.map((w) => [w.id, w.at]));
    if (box && glides && !window.matchMedia(CALM).matches) {
      for (const { id, at, shown } of windows) {
        const old = was.current.get(id);
        const el = shown ? boxOf(id) : null;
        if (!el) continue;
        if (!old && was.current.size > 0) {
          el.animate([{ opacity: 0, transform: "scale(.985)" }, { opacity: 1, transform: "none" }], { duration: 160, easing: EASE });
        } else if (old && (Math.abs(old.x - at.x) > 1 || Math.abs(old.y - at.y) > 1)) {
          const dx = ((old.x - at.x) * box.clientWidth) / 100;
          const dy = ((old.y - at.y) * box.clientHeight) / 100;
          el.animate([{ transform: `translate(${dx}px,${dy}px)` }, { transform: "none" }], { duration: 220, easing: EASE });
        }
      }
    }
    was.current = next;
  });
}

// The phone's row follows the window in front, and the window a swipe rests on comes to the front.
function useStrip(host: { current: HTMLDivElement | null }, on: boolean, front: { id: string }, order: readonly string[]) {
  const ids = order.join(" ");
  useLayoutEffect(() => {
    const row = host.current;
    const win = boxOf(front.id);
    if (on && row && win && Math.abs(row.scrollLeft - win.offsetLeft) > 2) {
      row.scrollTo({ left: win.offsetLeft, behavior: window.matchMedia(CALM).matches ? "instant" : "smooth" });
    }
  }, [host, on, front, ids]);
  useEffect(() => {
    const row = host.current;
    if (!on || !row) return;
    let timer = 0;
    const rest = () => {
      const at = ids.split(" ")[Math.round(row.scrollLeft / row.clientWidth)];
      if (at) toFront(at);
    };
    const onScroll = () => {
      window.clearTimeout(timer);
      timer = window.setTimeout(rest, 120);
    };
    row.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      window.clearTimeout(timer);
      row.removeEventListener("scroll", onScroll);
    };
  }, [host, on, ids]);
}

const Body = memo(function Body({ win }: { win: Win }) {
  const body = WINDOWS[win.kind].body(win.key);
  return win.pin === null ? body : <PinnedTo address={win.pin}>{body}</PinnedTo>;
}, (a, b) => winId(a.win) === winId(b.win) && a.win.key === b.win.key);

function Window({ placed, on, inFront, alone, full, wide, z, onFull, onDrag, say }: {
  placed: Placed;
  on: boolean;
  inFront: boolean;
  alone: boolean;
  full: boolean;
  wide: boolean;
  z: number;
  onFull: (id: string | null) => void;
  onDrag: (d: Drag | null) => void;
  say: (words: string) => void;
}) {
  const { win, id, at, tabs, floats } = placed;
  const solo = useSolo();
  const [slot, setSlot] = useState<HTMLElement | null>(null);
  const grip = useGrip(placed, wide && !full, onDrag);
  const title = useWindowTitle()(win.kind);
  const out = () => !takeOut(win) && (setDesk(desks.place(desks.close(deskNow(), id), win, { float: { x: 30, y: 15 } }), id), say(`The browser opened no window, so ${title} floats here.`));
  return (
    <BusyPane
      id={`win-${id}`}
      className={cx("win", floats && "is-float", full && "is-whole", inFront && "is-front", !on && "is-off", `win-${win.kind}`)}
      style={wide ? (full ? { zIndex: 60 } : { ...css(at), zIndex: z }) : undefined}
      role="region"
      aria-label={title}
      onPointerDownCapture={() => toFront(id)}
      onFocusCapture={() => toFront(id)}
    >
      <header className="win-head" {...grip.handlers}>
        {!(alone && !wide) && (
          <GripMenu placed={placed} wide={wide} alone={alone} onOut={out} onFull={() => onFull(full ? null : id)} full={full} say={say} moved={grip.moved} />
        )}
        {tabs.length > 1 && wide && !full ? (
          <div className="win-tabs" role="tablist" aria-label="Windows here">
            {tabs.map((t) => (
              <button key={winId(t)} type="button" role="tab" aria-selected={winId(t) === id} className="win-tab" onClick={() => toFront(winId(t))}>
                {WINDOWS[t.kind].title}
                {t.pin !== null && <PinMark />}
              </button>
            ))}
          </div>
        ) : (
          <h2 className="win-title">
            {title}
            {win.pin !== null && <Pinned address={win.pin} />}
          </h2>
        )}
        <div className="win-slot" ref={setSlot} />
        {wide && !solo && (
          <Button variant="ghost" className="win-btn" aria-label={`Take ${title} out into its own window`} title="Take out" onClick={out}>
            <Icon size={15} strokeWidth={1.7}><path d="M13 5h6v6M19 5l-8 8M10 6H6a1 1 0 0 0-1 1v11a1 1 0 0 0 1 1h11a1 1 0 0 0 1-1v-4" /></Icon>
          </Button>
        )}
        {wide && !solo && (!alone || floats) && (
          <Button variant="ghost" className="win-btn" aria-label={full ? `Put ${title} back` : `${title} at full size`} aria-pressed={full} title={full ? "Back to its place (Esc)" : "Full size"} onClick={() => onFull(full ? null : id)}>
            <Icon size={15} strokeWidth={1.7}>{full ? <path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5" /> : <path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" />}</Icon>
          </Button>
        )}
        {!alone && (
          <Button variant="ghost" className="win-btn" aria-label={`Close ${title}`} title="Close" onClick={() => closeWindow(id)}>
            <IconClose />
          </Button>
        )}
      </header>
      <div className="win-body" id={`win-body-${id}`}>
        <WinSlot value={slot}>
          <Activity mode={on ? "visible" : "hidden"}>
            <Body win={win} />
          </Activity>
        </WinSlot>
      </div>
      {floats && wide && !full && <Corner placed={placed} />}
      {grip.ghost && createPortal(<div ref={grip.ghostRef} className="desk-ghost" aria-hidden="true">{title}</div>, document.body)}
    </BusyPane>
  );
}

const PinMark = () => (
  <Icon size={11} className="win-pin"><path d="M9 3h6l-1 6 4 4v2h-5v6l-1 1-1-1v-6H6v-2l4-4z" /></Icon>
);

// What a pinned window stays on, in the served words of its entry; a press lets it follow again.
function Pinned({ address }: { address: string }) {
  const label = useEntry(address)?.label;
  return <span className="win-pinned"><PinMark /> {label ?? "stays"}</span>;
}

const pointOf = (host: HTMLElement, e: { clientX: number; clientY: number }) => {
  const r = host.getBoundingClientRect();
  return { x: ((e.clientX - r.left) / r.width) * 100, y: ((e.clientY - r.top) / r.height) * 100, headH: (44 / r.height) * 100 };
};

// The heading is the handle: dragged, the window's name follows the pointer by transform, and the place it
// would take is shown; Escape leaves it where it was.
function useGrip(placed: Placed, on: boolean, onDrag: (d: Drag | null) => void) {
  const [ghost, setGhost] = useState(false);
  const ghostRef = useRef<HTMLDivElement>(null);
  const from = useRef<{ x: number; y: number; id: number } | null>(null);
  const at = useRef<Drag | null>(null);
  const moved = useRef(false);
  const end = useCallback((drop: boolean) => {
    const d = at.current;
    from.current = at.current = null;
    setGhost(false);
    onDrag(null);
    if (drop && d) setDesk(desks.place(deskNow(), d.win, d.drop), winId(d.win));
  }, [onDrag]);
  useEffect(() => {
    if (!ghost) return;
    const onKey = (e: globalThis.KeyboardEvent) => e.key === "Escape" && (e.preventDefault(), end(false));
    window.addEventListener("keydown", onKey, true);
    return () => window.removeEventListener("keydown", onKey, true);
  }, [ghost, end]);
  const handlers = !on ? {} : {
    onPointerDown: (e: PointerEvent<HTMLElement>) => {
      moved.current = false;
      if (e.button !== 0 || (e.target as Element).closest(".win-slot, .win-btn")) return;
      from.current = { x: e.clientX, y: e.clientY, id: e.pointerId };
    },
    onPointerMove: (e: PointerEvent<HTMLElement>) => {
      const f = from.current;
      const host = e.currentTarget.closest<HTMLElement>(".desk");
      if (!f || !host) return;
      if (!at.current && Math.hypot(e.clientX - f.x, e.clientY - f.y) < SLACK) return;
      if (!moved.current) {
        moved.current = true;
        e.currentTarget.setPointerCapture(f.id);
        setGhost(true);
      }
      if (ghostRef.current) ghostRef.current.style.transform = `translate(${e.clientX + 8}px,${e.clientY + 8}px)`;
      const p = pointOf(host, e);
      const next = { win: placed.win, ...dropAt(laid(deskNow()).windows, placed.id, p, p.headH) };
      const same = at.current && JSON.stringify(at.current.at) === JSON.stringify(next.at);
      at.current = next;
      if (!same) onDrag(next);
    },
    onPointerUp: () => (at.current ? end(true) : (from.current = null)),
    onPointerCancel: () => end(false),
  };
  return { handlers, ghost, ghostRef, moved };
}

const SIDES: readonly { side: Side; key: string }[] = [
  { side: "left", key: "ArrowLeft" },
  { side: "right", key: "ArrowRight" },
  { side: "above", key: "ArrowUp" },
  { side: "below", key: "ArrowDown" },
];

// The grip: pressed, every move as words; with the arrow keys it docks at that side of the next window, or
// moves a floating one.
function GripMenu({ placed, wide, alone, onOut, onFull, full, say, moved }: {
  placed: Placed;
  wide: boolean;
  alone: boolean;
  onOut: () => void;
  onFull: () => void;
  full: boolean;
  say: (words: string) => void;
  moved: { current: boolean };
}) {
  const { win, id, at, floats } = placed;
  const { title } = WINDOWS[win.kind];
  const solo = useSolo();
  const viewed = useViewed();
  const pick = usePick();
  const others = laid(deskNow()).windows.filter((w) => w.shown && !w.floats && w.id !== id);
  const dock = (on: Placed, side: Side | "tab") => {
    setDesk(desks.place(deskNow(), win, { on: on.id, side }), id);
    const where = side === "tab" ? "as a tab with" : side === "left" || side === "right" ? `${side} of` : side;
    say(`${title} is now ${where} ${WINDOWS[on.win.kind].title}.`);
  };
  const onKeyDown = (e: KeyboardEvent) => {
    const by = SIDES.find((s) => s.key === e.key);
    if (!by || !wide) return;
    e.preventDefault();
    if (floats) {
      const n = by.side === "left" || by.side === "above" ? -STEP : STEP;
      const across = by.side === "left" || by.side === "right";
      const to = e.shiftKey ? (across ? { w: at.w + n } : { h: at.h + n }) : across ? { x: at.x + n } : { y: at.y + n };
      setDesk(desks.sizeFloat(deskNow(), id, to), id);
    } else if (others[0]) dock(others[0], by.side);
  };
  return (
    <Menu
      align="left"
      renderTrigger={({ open, toggle }) => (
        <button
          type="button"
          className="win-grip"
          aria-label={`Move ${title}`}
          aria-haspopup="menu"
          aria-expanded={open}
          title="Drag to move; press for the choices"
          onKeyDown={onKeyDown}
          onClick={() => !moved.current && toggle()}
        >
          <Icon size={14} viewBox="0 0 16 16"><circle cx="5" cy="3.5" r="1.3" /><circle cx="11" cy="3.5" r="1.3" /><circle cx="5" cy="8" r="1.3" /><circle cx="11" cy="8" r="1.3" /><circle cx="5" cy="12.5" r="1.3" /><circle cx="11" cy="12.5" r="1.3" /></Icon>
        </button>
      )}
    >
      {({ close }) => {
        const act = (f: () => void) => () => (close(), f());
        const stays = pick?.address ?? viewed?.address ?? null;
        return (
          <>
            {WINDOWS[win.kind].pins && (win.pin !== null || stays !== null) && (
              <MenuCheck on={win.pin !== null} onClick={act(() => pinWindow(win, win.pin === null ? stays : null))}>
                {win.pin !== null ? "Stays here; press to follow again" : `Keep on ${pick ? "this candidate" : "this run"}`}
              </MenuCheck>
            )}
            {wide && others.flatMap((o) => [
              <MenuSep key={`${o.id}-sep`} />,
              ...SIDES.map(({ side }) => (
                <MenuItem key={`${o.id}-${side}`} onClick={act(() => dock(o, side))}>
                  {side === "left" || side === "right" ? `To the ${side} of` : side === "above" ? "Above" : "Below"} {WINDOWS[o.win.kind].title}
                </MenuItem>
              )),
              <MenuItem key={`${o.id}-tab`} onClick={act(() => dock(o, "tab"))}>As a tab with {WINDOWS[o.win.kind].title}</MenuItem>,
            ])}
            {wide && <MenuSep />}
            {wide && !floats && <MenuItem onClick={act(() => setDesk(desks.place(deskNow(), win, { float: { x: 30, y: 15 } }), id))}>Float</MenuItem>}
            {!solo && <MenuItem onClick={act(onOut)}>Take out into its own window</MenuItem>}
            {wide && !alone && <MenuItem onClick={act(onFull)}>{full ? "Back to its place" : "Full size"}</MenuItem>}
            {!alone && <MenuItem onClick={act(() => closeWindow(id))}>Close</MenuItem>}
          </>
        );
      }}
    </Menu>
  );
}

// The edge between two neighbours, dragged or moved by the arrow keys.
function EdgeBar({ edge, host }: { edge: Edge; host: { current: HTMLDivElement | null } }) {
  const { path, i, dir, at, of } = edge;
  const row = dir === "row";
  const from = useRef<number | null>(null);
  const move = (by: number) => setDesk(desks.moveEdge(deskNow(), path, i, by));
  return (
    // eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions -- a focusable separator is ARIA's own window splitter
    <div
      role="separator"
      aria-orientation={row ? "vertical" : "horizontal"}
      aria-label="Edge between two windows"
      aria-valuenow={Math.round(row ? at.x : at.y)}
      // eslint-disable-next-line jsx-a11y/no-noninteractive-tabindex -- as above
      tabIndex={0}
      className={cx("desk-edge", row ? "is-row" : "is-col")}
      style={css(at)}
      onKeyDown={(e) => {
        const by = e.key === (row ? "ArrowLeft" : "ArrowUp") ? -STEP : e.key === (row ? "ArrowRight" : "ArrowDown") ? STEP : 0;
        if (by) (e.preventDefault(), move(by));
      }}
      onPointerDown={(e) => {
        e.currentTarget.setPointerCapture(e.pointerId);
        from.current = row ? e.clientX : e.clientY;
      }}
      onPointerMove={(e) => {
        if (from.current === null || !host.current) return;
        const now = row ? e.clientX : e.clientY;
        const span = row ? (host.current.clientWidth * of.w) / 100 : (host.current.clientHeight * of.h) / 100;
        move(((now - from.current) / span) * 100);
        from.current = now;
      }}
      onPointerUp={() => (from.current = null)}
      onPointerCancel={() => (from.current = null)}
    />
  );
}

function Corner({ placed: { id, at } }: { placed: Placed }) {
  const on = useRef(false);
  return (
    <span
      className="win-corner"
      aria-hidden="true"
      onPointerDown={(e) => {
        e.currentTarget.setPointerCapture(e.pointerId);
        on.current = true;
      }}
      onPointerMove={(e) => {
        const host = e.currentTarget.closest<HTMLElement>(".desk");
        if (!on.current || !host) return;
        const p = pointOf(host, e);
        setDesk(desks.sizeFloat(deskNow(), id, { w: p.x - at.x, h: p.y - at.y }));
      }}
      onPointerUp={() => (on.current = false)}
    />
  );
}
