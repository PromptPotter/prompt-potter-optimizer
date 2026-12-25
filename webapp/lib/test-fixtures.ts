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
