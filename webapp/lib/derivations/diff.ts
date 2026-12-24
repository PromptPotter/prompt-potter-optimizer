// What changed between two texts, in words: an edit reads in the text it changed, never beside it.

export interface DiffPart {
  kind: "same" | "ins" | "del";
  text: string;
}

const words = (text: string): string[] => text.match(/\s+|[^\s]+/g) ?? [];

// Past this many pairs the texts are compared line by line: a long prompt must not stall a frame.
const MOST = 2_000_000;

export function diffText(before: string, after: string): DiffPart[] {
  if (before === after) return after ? [{ kind: "same", text: after }] : [];
  let a = words(before);
  let b = words(after);
  if (a.length * b.length > MOST) [a, b] = [before.split(/(?<=\n)/), after.split(/(?<=\n)/)];
  let head = 0;
  while (head < a.length && head < b.length && a[head] === b[head]) head++;
  let tail = 0;
  while (tail < a.length - head && tail < b.length - head && a[a.length - 1 - tail] === b[b.length - 1 - tail]) tail++;
  const [x, y] = [a.slice(head, a.length - tail), b.slice(head, b.length - tail)];
  // The longest run of words both hold, back to front.
  const row = y.length + 1;
  const held = new Uint16Array((x.length + 1) * row);
  for (let i = x.length - 1; i >= 0; i--) {
    for (let j = y.length - 1; j >= 0; j--) {
      held[i * row + j] = x[i] === y[j] ? held[(i + 1) * row + j + 1]! + 1 : Math.max(held[(i + 1) * row + j]!, held[i * row + j + 1]!);
    }
  }
  const parts: DiffPart[] = [];
  const say = (kind: DiffPart["kind"], text: string) => {
    if (!text) return;
    const last = parts.at(-1);
    if (last?.kind === kind) last.text += text;
    else parts.push({ kind, text });
  };
  say("same", a.slice(0, head).join(""));
  let [i, j] = [0, 0];
  while (i < x.length || j < y.length) {
    if (i < x.length && j < y.length && x[i] === y[j]) {
      say("same", x[i]!);
      i++;
      j++;
    } else if (j >= y.length || (i < x.length && held[(i + 1) * row + j]! >= held[i * row + j + 1]!)) say("del", x[i++]!);
    else say("ins", y[j++]!);
  }
  say("same", a.slice(a.length - tail).join(""));
  return parts;
}
