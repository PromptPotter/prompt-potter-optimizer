// Ids and a label only, never a measurement: a selection outlives the poll it was picked on.
export interface SelectedCandidate {
  round: number;
  // The served `reading.arm.key`: every join's, and the individual a command addresses.
  arm: string;
  label: string;
}
