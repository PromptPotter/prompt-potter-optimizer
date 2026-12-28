import type { CandidatePick } from "@/lib/address";

// A searchpoint, by its cycle and its arm on the round that measured it. Ids and a label only, never a
// measurement: a selection outlives the read it was picked on.
export interface DocumentAt extends CandidatePick {
  address: string;
  label: string;
}
