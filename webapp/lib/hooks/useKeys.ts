import { useEffect, useEffectEvent } from "react";

const FIELD = "input,textarea,select,[contenteditable]";
// An empty field has nothing an Escape would be meant for.
const typing = ({ target, key }: KeyboardEvent): boolean =>
  target instanceof Element && target.closest(FIELD) !== null && !(key === "Escape" && "value" in target && target.value === "");

// What a key alone does, by the browser's name for it: none while somebody types or a dialog stands, and none another
// control has spent, as an open menu its Escape.
export function useKeys(keys: Partial<Record<string, () => void>>): void {
  const hear = useEffectEvent((e: KeyboardEvent) => {
    const act = keys[e.key];
    if (!act || e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || typing(e)) return;
    if (document.querySelector('[aria-modal="true"]')) return;
    e.preventDefault();
    act();
  });
  useEffect(() => {
    // The window's, so the control that holds the key goes first.
    const onKey = (e: KeyboardEvent) => hear(e);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);
}
