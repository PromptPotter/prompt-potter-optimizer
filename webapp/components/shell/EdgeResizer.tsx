import type { KeyboardEvent, PointerEvent } from "react";

const STEP = 16;

// The edge the sidebar and the side panel are dragged by; `side` is the one of the window it widens from. The arrows
// move it from where it stands, never from the width kept: a panel kept for a wider window stands narrower.
export function EdgeResizer({
  side,
  label,
  width,
  setWidth,
  min,
  max,
}: {
  side: "left" | "right";
  label: string;
  // Null until it is dragged once.
  width: number | null;
  setWidth: (w: number) => void;
  min: number;
  max: number;
}) {
  const to = (x: number) =>
    setWidth(Math.min(max, Math.max(min, side === "left" ? x : document.documentElement.clientWidth - x)));

  const onPointerDown = (e: PointerEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.currentTarget.setPointerCapture(e.pointerId);
  };
  const onPointerMove = (e: PointerEvent<HTMLDivElement>) => {
    if (e.currentTarget.hasPointerCapture(e.pointerId)) to(e.clientX);
  };
  const onKeyDown = (e: KeyboardEvent<HTMLDivElement>) => {
    const way = e.key === "ArrowLeft" ? -1 : e.key === "ArrowRight" ? 1 : 0;
    if (way === 0) return;
    const { left, right } = e.currentTarget.getBoundingClientRect();
    to(Math.floor((left + right) / 2) + way * STEP);
    e.preventDefault();
  };

  return (
    // eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions -- a focusable separator is the ARIA window-splitter widget
    <div
      className="edge-resizer"
      role="separator"
      aria-orientation="vertical"
      aria-label={label}
      aria-valuenow={width ?? undefined}
      aria-valuemin={min}
      aria-valuemax={max}
      tabIndex={0}
      onPointerDown={onPointerDown}
      onPointerMove={onPointerMove}
      onKeyDown={onKeyDown}
    />
  );
}
