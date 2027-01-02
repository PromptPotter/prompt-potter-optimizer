import type { Change, Element, ElementText, RunElements } from "@/lib/api/types";

export const elementId = ({ node, key }: Pick<Element, "node" | "key">): string => `${node}.${key}`;

// An element as one candidate has it; no text where it leaves one of its step's own empty, or a setting unset.
export interface HeldElement {
  element: Element;
  text: ElementText | null;
}

// What the candidate at *address* is made of, in the order its prompts render it.
export function heldBy(run: RunElements | null | undefined, address: string): HeldElement[] {
  return (run?.elements ?? []).flatMap((element) => {
    const text = element.texts.find((t) => t.held.includes(address)) ?? null;
    return text !== null || (element.always && element.kind !== "config") ? [{ element, text }] : [];
  });
}

// The steps *of* names, each once, in its order.
export const nodesOf = (of: readonly Pick<Element, "node">[]): string[] => [...new Set(of.map((e) => e.node))];

const counted = (n: number, one: string): string[] => (n === 0 ? [] : [`${n} ${one}${n === 1 ? "" : "s"}`]);

// "3 elements and 1 setting changed"; empty where nothing did.
export function changesSaid(changes: readonly Change[]): string {
  const settings = changes.filter((c) => c.kind === "config").length;
  const said = [...counted(changes.length - settings, "element"), ...counted(settings, "setting")];
  return said.length === 0 ? "" : `${said.join(" and ")} changed`;
}

// A text by its lines, or a typed one by its sentences, against what it was: the lines both hold, those gone and those new.
export function textChange(at: string, was: string, now: string, kind: Change["kind"] = "prompt"): Change {
  const [a, b] = [was, now].map((text) => text.split(/\n+|(?<=[.!?])\s+/).filter(Boolean)) as [string[], string[]];
  // How many lines are held in order from each pair of places on.
  const held = [...a, ""].map(() => [...b, ""].map(() => 0));
  for (let i = a.length - 1; i >= 0; i--)
    for (let j = b.length - 1; j >= 0; j--) held[i]![j] = a[i] === b[j] ? held[i + 1]![j + 1]! + 1 : Math.max(held[i + 1]![j]!, held[i]![j + 1]!);
  const lines: Change["lines"] = [];
  for (let i = 0, j = 0; i < a.length || j < b.length; ) {
    const same = i < a.length && a[i] === b[j];
    const gone = i < a.length && (j === b.length || held[i + 1]![j]! >= held[i]![j + 1]!);
    lines.push({ sign: same ? "same" : gone ? "gone" : "new", text: same || gone ? a[i]! : b[j]!, by: null });
    if (same || gone) i++;
    if (same || !gone) j++;
  }
  return { at, kind, lines };
}

// What a candidate has otherwise than another one, of its run or of any.
export function changesBetween(was: readonly HeldElement[], now: readonly HeldElement[]): Change[] {
  const [before, after] = [was, now].map((held) => new Map(held.map((h) => [elementId(h.element), h]))) as [Map<string, HeldElement>, Map<string, HeldElement>];
  return [...new Map([...after, ...before]).entries()].flatMap(([id, { element }]) => {
    const [from, to] = [before, after].map((held) => held.get(id)?.text?.text ?? "") as [string, string];
    return from === to ? [] : [textChange(id, from, to, element.kind)];
  });
}
