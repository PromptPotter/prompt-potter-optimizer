// A box's own size, for geometry that must fit it; a style alone stays in CSS.

import { useLayoutEffect, useState, type RefObject } from "react";

export function useBox(ref: RefObject<HTMLElement | null>): { width: number; height: number } {
  const [box, setBox] = useState({ width: 0, height: 0 });
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    const read = () =>
      setBox((was) => {
        const next = { width: el.clientWidth, height: el.clientHeight };
        return was.width === next.width && was.height === next.height ? was : next;
      });
    read();
    const observer = new ResizeObserver(read);
    observer.observe(el);
    return () => observer.disconnect();
  }, [ref]);
  return box;
}
