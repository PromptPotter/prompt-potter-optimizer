import { CYCLE_PATH_HOP_SEP, CYCLE_PATH_UNIT_SEP, ID_COMPONENT_RE } from "@/lib/api/types";

// A cycle_id is unique only within its campaign, so pickers key on the pair.
const UNIT_SEP = CYCLE_PATH_UNIT_SEP;

function unitKey(campaignId: string, cycleId: string): string {
  return `${campaignId}${UNIT_SEP}${cycleId}`;
}

// Not the generated `CycleHop`: persisted in view memory and the hash, so it must survive a server rename.
interface PathHop {
  campaignId: string;
  cycleId: string;
}
export type CyclePath = PathHop[];

const HOP_SEP = CYCLE_PATH_HOP_SEP;

export function validIdComponent(s: string): boolean {
  return ID_COMPONENT_RE.test(s);
}

export function encodeCyclePath(path: CyclePath): string {
  return path.map((h) => unitKey(h.campaignId, h.cycleId)).join(HOP_SEP);
}

// The address of the campaign *path*'s leaf cycle sits in: its hops above, then its campaign id
// (`domain/cycle_paths.py::Subject.address`); bare at depth 1, null on an empty path.
export function campaignAddressOf(path: CyclePath): string | null {
  const leaf = path[path.length - 1];
  if (leaf === undefined) return null;
  return [...(path.length > 1 ? [encodeCyclePath(path.slice(0, -1))] : []), leaf.campaignId].join(HOP_SEP);
}

export function decodeCyclePath(s: string): CyclePath | null {
  if (!s) return null;
  const hops: CyclePath = [];
  for (const seg of s.split(HOP_SEP)) {
    const i = seg.indexOf(UNIT_SEP);
    if (i < 0) return null;
    const campaignId = seg.slice(0, i);
    const cycleId = seg.slice(i + UNIT_SEP.length);
    if (!validIdComponent(campaignId) || !validIdComponent(cycleId)) return null;
    hops.push({ campaignId, cycleId });
  }
  return hops.length ? hops : null;
}

// A hierarchy address below a cycle appends `/r{round}/{arm_key}`; the head is the cycle's path.
export function cycleAddressOf(address: string): string {
  const cut = address.indexOf("/");
  return cut < 0 ? address : address.slice(0, cut);
}

// Only for a cycle or anything under one: a campaign's address names no cycle.
export function pathOfAddress(address: string): CyclePath {
  const path = decodeCyclePath(cycleAddressOf(address));
  if (!path) throw new Error(`not a cycle address: ${address}`);
  return path;
}

// The top-level campaign an address files under in view memory, at any depth.
export function ownerOfAddress(address: string): string | null {
  const top = cycleAddressOf(address).split(HOP_SEP)[0] ?? "";
  const cut = top.indexOf(UNIT_SEP);
  const id = cut < 0 ? top : top.slice(0, cut);
  return validIdComponent(id) ? id : null;
}

export function pathRoot(path: CyclePath): PathHop {
  return path[0]!;
}

export function pathLeaf(path: CyclePath): PathHop {
  return path[path.length - 1]!;
}

// The `?descend=` query the dashboard route walks into `.inner/`; empty at depth 1.
export function encodeDescend(path: CyclePath): string {
  return encodeCyclePath(path.slice(1));
}
