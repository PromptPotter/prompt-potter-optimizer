import type { AccountKey, InnerCampaignOutline, InnerCycleOutline } from "@/lib/api/types";
import { SERVED, type ServedValues } from "@/lib/served-values.generated";

export { SERVED };

// A test's fixture of a served type: the value the offline world's served run answered for it
// (`scripts/build_ts_types.py --served`), with the fields its case reads laid over it. A test sets
// what its case reads; it never derives a field the server derives.
export function fixture<K extends keyof ServedValues>(
  kind: K,
  over: Partial<ServedValues[K]> = {},
): ServedValues[K] {
  return { ...structuredClone(SERVED[kind]), ...over };
}

// No account in the offline world holds a provider key, so no served run answers one: the leg
// that would serve it is an account adding its own key (`set-api-key`), which no leg runs.
export function accountKey(provider: string, last4: string): AccountKey {
  return { provider, last4, added_at: "2026-01-01T00:00:00Z" };
}

// The offline world's served run is no L4 outer, so no read hangs an inner run: an outline is cut
// from the served entry its own address answers, as `hierarchy_subtree.py::_outline` cuts it.
export function innerCampaign(over: Partial<InnerCampaignOutline> = {}): InnerCampaignOutline {
  const { address, parent, label, span, state } = structuredClone(SERVED.HierarchyCampaign);
  return { address, parent, entry_kind: "inner_campaign", label, status: state.status, span, children: [], ...over };
}

export function innerCycle(over: Partial<InnerCycleOutline> = {}): InnerCycleOutline {
  const { address, parent, label, facts } = structuredClone(SERVED.HierarchyCycle);
  const { standing, spawn, rounds_closed } = facts;
  const deep = structuredClone(SERVED.CycleDeep);
  return { address, parent, entry_kind: "inner_cycle", label, facts: { standing, spawn, rounds_closed, deep }, children: [], ...over };
}
