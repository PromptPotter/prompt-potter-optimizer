import { read } from "@/lib/api";
import type { Filable } from "@/lib/api/types";
import { shownData, useRead } from "@/lib/hooks/useRead";

// Whether the reader files a kind on the account itself, off the account's own read (`command_kinds.py::filable`).
export function useAccountFiles(): (kind: Filable) => boolean {
  const me = shownData(useRead(read("me")));
  return (kind) => me?.filable.includes(kind) ?? false;
}
