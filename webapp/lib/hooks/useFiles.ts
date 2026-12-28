import { read } from "@/lib/api/reads";
import type { Filable } from "@/lib/api/types";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { usePlaceAt, useLineageTree } from "@/lib/state/lineage";

// What an act files on: a cycle's address (its own campaign's tree, at any depth, answers who reads it,
// the exhibit's follower included) or the account itself (`"account"`, `/auth/me`).
export type ActSubject = string | null;

// Whether the reader files a kind; `inside` is what an inner run says of one only its place refuses.
export type Files = ((kind: Filable) => boolean) & { inside: (kind: Filable) => string | null };

// The one door to the reader's kinds (`command_kinds.py::filable`), for an act no read offers:
// read off the read that answered the subject the act files on, never the viewed cycle's.
export function useFiles(on: ActSubject): Files {
  const account = on === "account";
  const { campaign } = usePlaceAt(account ? null : on);
  const me = shownData(useRead(account ? read("me") : null));
  const tree = shownData(useLineageTree(campaign ?? "", campaign !== null));
  const reader = account ? me : tree?.facts.deep;
  const files = (kind: Filable) => reader?.filable.includes(kind) ?? false;
  const inside = (kind: Filable) => tree?.facts.deep?.refused_inside[kind] ?? null;
  return Object.assign(files, { inside });
}
