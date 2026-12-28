import { sampleSet } from "../address";

export function sameSampleSet(a: number[] | null, b: number[]): boolean {
  if (!a || a.length !== b.length) return false;
  const sa = new Set(a);
  return b.every((x) => sa.has(x));
}

// *ids* join the set, or leave it where it holds them all, less what the other rounds picked (*kept*) hold of them.
export function toggleInSet(set: number[], ids: number[], kept: number[] = []): number[] {
  if (!ids.every((id) => set.includes(id))) return sampleSet([...set, ...ids]);
  const rest = set.filter((id) => !ids.includes(id));
  const left = sampleSet([...rest, ...kept]);
  return left.length < set.length ? left : rest;
}
