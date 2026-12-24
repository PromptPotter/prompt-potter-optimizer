// A text that grew: which version each sentence of it came with. Layout over served texts; it scores nothing.

export interface Passage {
  text: string;
  // The step of the line that wrote it; 0 is the start's own.
  since: number;
}
export interface Cut {
  text: string;
  since: number;
  // The step that dropped it.
  gone: number;
}
export interface Grown {
  now: Passage[];
  cut: Cut[];
}

/** A text's sentences, each with the space after it, so joined they are the text again. */
export const sentences = (text: string): string[] => text.match(/[^.!?\n]+(?:[.!?]+["”’')\]]*(?=\s|$)|[.!?]+)*[^\S\n]*\n*|[.!?\n]+\s*/g) ?? [];

// The longest common run of two lists, as pairs of indexes.
function common(a: readonly string[], b: readonly string[]): [number, number][] {
  const len = a.map(() => new Array<number>(b.length + 1).fill(0)).concat([new Array<number>(b.length + 1).fill(0)]);
  for (let i = a.length - 1; i >= 0; i--)
    for (let j = b.length - 1; j >= 0; j--)
      len[i]![j] = a[i]!.trim() === b[j]!.trim() ? 1 + len[i + 1]![j + 1]! : Math.max(len[i + 1]![j]!, len[i]![j + 1]!);
  const pairs: [number, number][] = [];
  for (let i = 0, j = 0; i < a.length && j < b.length; ) {
    if (a[i]!.trim() === b[j]!.trim()) pairs.push([i++, j++]);
    else if (len[i + 1]![j]! >= len[i]![j + 1]!) i++;
    else j++;
  }
  return pairs;
}

/** The last of *steps* passage by passage, each under the step it first stood in. */
export function grown(steps: readonly string[]): Grown {
  let now: Passage[] = sentences(steps[0] ?? "").map((text) => ({ text, since: 0 }));
  let cut: Cut[] = [];
  steps.slice(1).forEach((text, i) => {
    const step = i + 1;
    const next = sentences(text);
    const kept = new Map(common(now.map((p) => p.text), next).map(([from, to]) => [to, from]));
    const stays = new Set(kept.values());
    cut = [...cut, ...now.filter((_, k) => !stays.has(k)).map((p) => ({ ...p, gone: step }))];
    now = next.map((t, k) => {
      const from = kept.get(k);
      return { text: t, since: from === undefined ? step : now[from]!.since };
    });
  });
  // A sentence taken out and put back is no cut.
  const stands = new Set(now.map((p) => p.text.trim()));
  return { now, cut: cut.filter((c) => c.text.trim() !== "" && !stands.has(c.text.trim())) };
}
