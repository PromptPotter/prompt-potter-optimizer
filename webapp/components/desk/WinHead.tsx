import { createContext, useContext, type ReactNode } from "react";
import { createPortal } from "react-dom";

// The room a window's heading keeps for what its body has to say: its one result, and at most three controls.
export const WinSlot = createContext<HTMLElement | null>(null);

export function WinHead({ children }: { children: ReactNode }) {
  const slot = useContext(WinSlot);
  return slot && createPortal(children, slot);
}
