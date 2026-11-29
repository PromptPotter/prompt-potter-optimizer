import type { AccountKey } from "@/lib/api/types";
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
