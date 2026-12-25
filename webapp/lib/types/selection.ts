// A searchpoint, by its cycle and its arm on the round that measured it. Ids and a label only, never a
// measurement: a selection outlives the read it was picked on.
export interface DocumentAt {
  address: string;
  round: number;
  // The served `reading.arm.key`: every join's, and the individual a command addresses.
  arm: string;
  label: string;
}
