// The candidate a person is putting together on a run: what differs from the best, which it begins as. The page's alone
// until its draft opens.

import type { Element } from "@/lib/api/types";
import { elementId } from "@/lib/derivations";
import { createModuleStore } from "./module-store";

export interface Taken extends Pick<Element, "node" | "key"> {
  // Null leaves the element out.
  text: string | null;
  // Where it was taken from, as a reader names it, and in which colour.
  from: string;
  ink: string;
}

const NOTHING: readonly Taken[] = [];
const store = createModuleStore<{ taken: Readonly<Record<string, readonly Taken[]>>; dragged: boolean }>({ taken: {}, dragged: false });

const lay = (cycle: string, next: (held: readonly Taken[]) => readonly Taken[]) => {
  const { taken } = store.get();
  store.set({ taken: { ...taken, [cycle]: next(taken[cycle] ?? NOTHING) } });
};

// One text an element: a second one takes the first one's place.
export const take = (cycle: string, one: Taken): void => lay(cycle, (held) => [...held.filter((t) => elementId(t) !== elementId(one)), one]);
export const putBack = (cycle: string, id: string): void => lay(cycle, (held) => held.filter((t) => elementId(t) !== id));
export const startOver = (cycle: string): void => lay(cycle, () => NOTHING);
export const useTaken = (cycle: string | null): readonly Taken[] => store.useStore((s) => (cycle === null ? NOTHING : (s.taken[cycle] ?? NOTHING)));

// An element is on its way: where it lands says so.
export const setDragged = (dragged: boolean): void => store.set({ dragged });
export const useDragged = (): boolean => store.useStore((s) => s.dragged);
