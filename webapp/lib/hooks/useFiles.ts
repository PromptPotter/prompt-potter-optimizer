import type { Filable } from "@/lib/api/types";
import { shownData } from "@/lib/hooks/useRead";
import { usePlaceAt, useLineageTree } from "@/lib/state/lineage";

// Whether the reader files a kind; `inside` is what an inner run says of one only its place refuses.
export type Files = ((kind: Filable) => boolean) & { inside: (kind: Filable) => string | null };

// The one door to the reader's kinds on a cycle (`command_kinds.py::filable`), for an act no read offers: read off
// the cycle's own campaign's tree, at any depth, the exhibit's follower included, never the viewed cycle's.
export function useFiles(cycle: string | null): Files {
  const { campaign } = usePlaceAt(cycle);
  const deep = shownData(useLineageTree(campaign ?? "", campaign !== null))?.facts.deep;
  const files = (kind: Filable) => deep?.filable.includes(kind) ?? false;
  return Object.assign(files, { inside: (kind: Filable) => deep?.refused_inside[kind] ?? null });
}
