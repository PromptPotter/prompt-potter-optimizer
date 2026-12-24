import type {
  HierarchyTag,
  Figure,
} from "@/lib/api/types";

export type FigureKey = Figure["key"];

interface Tagged {
  tags: readonly HierarchyTag[];
}

export function hasTag(entry: Tagged | null, kind: HierarchyTag["kind"]): boolean {
  return entry?.tags.some((t) => t.kind === kind) ?? false;
}

export function tagValue(entry: Tagged | null, kind: HierarchyTag["kind"]): string | null {
  return entry?.tags.find((t) => t.kind === kind)?.value ?? null;
}

/** An entry's served figure of *key*; null where it serves none. */
export function figureOf(entry: { figures: readonly Figure[] } | null, key: FigureKey): Figure | null {
  return entry?.figures.find((row) => row.key === key) ?? null;
}

export function tagLabel(entry: Tagged | null, kind: HierarchyTag["kind"]): string | null {
  return entry?.tags.find((t) => t.kind === kind)?.label ?? null;
}
