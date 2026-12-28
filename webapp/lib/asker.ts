// Puts its box back to what runs; true where the box itself says *why*.
type Undo = (why: string) => boolean;

let standing: Undo | null = null;

/** Who asks the write filed now, read as it is filed: told of a refusal, which stands beside Start where none says it. */
export const asker = () => standing;

/** *act*, asked by a box that takes a refusal back through *undo*, then by the box around it. */
export function askedBy(undo: Undo, act: () => void): void {
  const outer = standing;
  standing = (why) => [undo(why), outer?.(why)].includes(true);
  try {
    act();
  } finally {
    standing = outer;
  }
}
