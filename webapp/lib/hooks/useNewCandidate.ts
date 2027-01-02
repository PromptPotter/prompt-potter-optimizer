import type { ArmAt, Element, RunElements } from "@/lib/api/types";
import { elementId, heldBy, nodesOf } from "@/lib/derivations";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useTaken, type Taken } from "@/lib/state/new-candidate";
import { useViewed } from "@/lib/state/workspace";
import { useElements } from "./useElements";
import { useFiles } from "./useFiles";

// One element of it: the best's text and its own, null where that one is without it.
export interface NewElement extends Pick<Taken, "node" | "key"> {
  always: boolean;
  // The candidate the best's text came with.
  came: string | null;
  was: string | null;
  taken: Taken | null;
}

// A text of an element a person may take into it: where it would land, whether it is there, and why it cannot be.
export interface Offer {
  one: Taken;
  cycle: string;
  // The name of the best, whose text it would replace.
  over: string;
  on: boolean;
  refused: string | null;
}

export interface NewCandidate {
  cycle: string;
  run: RunElements;
  // What it begins as.
  best: ArmAt;
  held: readonly NewElement[];
  taken: readonly Taken[];
  offer: (one: Taken, kind: Element["kind"]) => Offer;
}

// The candidate being put together on the viewed run, worked out once by what draws its elements; null where its reader
// starts none from it, or it has no best yet.
export function useNewCandidate(): NewCandidate | null {
  const cycle = useViewed()?.address ?? null;
  const best = useViewedDashboard().dash?.selected ?? null;
  const run = useElements(cycle === null ? [] : [cycle]).get(cycle ?? "") ?? null;
  const files = useFiles(cycle)("open-fork-draft");
  const taken = useTaken(cycle);
  if (cycle === null || best === null || run === null || !files) return null;

  const begins = heldBy(run, best.address).filter((h) => h.element.kind === "prompt");
  const own = begins.map(({ element: { node, key, always }, text }): NewElement => {
    const one = taken.find((t) => elementId(t) === elementId({ node, key })) ?? null;
    return { node, key, always, came: text?.came ?? null, was: text?.text ?? null, taken: one };
  });
  const refused = (one: Taken, kind: Element["kind"]): string | null => {
    const has = own.find((e) => elementId(e) === elementId(one));
    if (kind === "config") return "A setting is changed in the draft that opens.";
    if (kind === "shots") return `The draft keeps the worked examples of ${best.label}.`;
    if (!nodesOf([...run.elements, ...run.adds.map((node) => ({ node }))]).includes(one.node)) return `This run has no step ${one.node}.`;
    if (has === undefined && !run.adds.includes(one.node)) return `${one.node} takes no element but its own.`;
    if (has?.always && one.text === null) return "Every prompt of this step has it: it is never taken out.";
    return (has?.was ?? null) === one.text ? `${best.label}, which it begins as, has this text.` : null;
  };
  const added = taken.filter((t) => !own.some((e) => elementId(e) === elementId(t)));
  return {
    cycle,
    run,
    best,
    taken,
    held: [...own, ...added.map((t): NewElement => ({ node: t.node, key: t.key, always: false, came: null, was: null, taken: t }))],
    offer: (one, kind) => ({
      one,
      cycle,
      over: best.label,
      on: taken.some((t) => elementId(t) === elementId(one) && t.text === one.text),
      refused: refused(one, kind),
    }),
  };
}
