// Two texts told as one: the words both hold, those only the new one has, those only the old one had.
export interface DiffPart {
  text: string;
  side: "same" | "new" | "old";
}

const words = (text: string): string[] => text.match(/\s*\S+/g) ?? [];
const bare = (word: string) => word.trim();

// The longest run of words both keep, in order; a prompt is hundreds of words, so the plain table will do.
export function wordDiff(before: string, after: string): DiffPart[] {
  const a = words(before);
  const b = words(after);
  const long = Array.from({ length: a.length + 1 }, () => new Uint16Array(b.length + 1));
  for (let i = a.length - 1; i >= 0; i--)
    for (let j = b.length - 1; j >= 0; j--)
      long[i]![j] = bare(a[i]!) === bare(b[j]!) ? long[i + 1]![j + 1]! + 1 : Math.max(long[i + 1]![j]!, long[i]![j + 1]!);
  const out: DiffPart[] = [];
  const put = (text: string, side: DiffPart["side"]) => {
    const last = out.at(-1);
    if (last?.side === side) last.text += text;
    else out.push({ text, side });
  };
  let i = 0;
  let j = 0;
  while (i < a.length || j < b.length) {
    if (i < a.length && j < b.length && bare(a[i]!) === bare(b[j]!)) {
      put(b[j++]!, "same");
      i++;
    } else if (j < b.length && (i === a.length || long[i]![j + 1]! >= long[i + 1]![j]!)) put(b[j++]!, "new");
    else put(a[i++]!, "old");
  }
  return out;
}
