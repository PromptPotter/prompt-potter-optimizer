// A drag starts past this.
const DRAG_FROM = 6;

interface Drag {
  move: (e: PointerEvent) => void;
  drop: (e: PointerEvent) => void;
  end: () => void;
}

// Follows a press from where it began: a drag once it has gone far enough, dropped where it is let go. Escape or a press
// the browser takes ends it with nothing dropped, as the caller's abort does where what is dragged leaves the page.
export function followDrag(from: Pick<PointerEvent, "clientX" | "clientY">, { move, drop, end }: Drag): AbortController {
  let on = false;
  const held = new AbortController();
  const over = () => {
    held.abort();
    end();
  };
  const hear = <K extends keyof WindowEventMap>(type: K, heard: (e: WindowEventMap[K]) => void) =>
    window.addEventListener(type, heard, { signal: held.signal, capture: true });
  hear("pointermove", (e) => {
    on ||= Math.hypot(e.clientX - from.clientX, e.clientY - from.clientY) > DRAG_FROM;
    if (on) move(e);
  });
  hear("pointerup", (e) => {
    if (on) drop(e);
    over();
  });
  hear("pointercancel", over);
  hear("keydown", (e) => {
    if (e.key !== "Escape") return;
    e.preventDefault();
    over();
  });
  return held;
}
