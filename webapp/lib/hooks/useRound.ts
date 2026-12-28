import type { RoundView, ServedArm } from "@/lib/api/types";
import { read } from "../api";
import type { ReadResult } from "../read-cache";
import { useMomentAt } from "@/lib/state/workspace";
import { shownData, useRead } from "./useRead";

interface Round {
  // No file holds the round yet (`RoundView.unfiled`): its arms stream, and it has no verdict.
  unfiled: boolean;
  read: ReadResult<RoundView>;
  arms: ServedArm[];
}

const NO_ARMS: ServedArm[] = [];

// The round read alone, filed or in flight: the server merges the two into one series.
export function useRound(address: string | null, round: number | null): Round {
  const at = useMomentAt(address);
  const served = useRead(address && round != null ? read("cycle-round", { address, round_num: round, at }) : null);
  const doc = shownData(served);
  return { unfiled: doc?.unfiled ?? false, read: served, arms: doc?.candidates ?? NO_ARMS };
}
