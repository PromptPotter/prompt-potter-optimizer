import { read } from "@/lib/api";
import { useDashboard } from "@/lib/state/dashboard";
import { readyData, useRead } from "./useRead";
import type { NodeBlock, RoundAudit } from "@/lib/api/types";
import type { ReadResult } from "@/lib/read-cache";

const EMPTY: Record<string, NodeBlock[]> = {};

interface RoundNodes {
  // Each node's calls in the round, in firing order.
  nodes: Record<string, NodeBlock[]>;
  // An empty map and an unfinished fetch otherwise both read "this node never fired"; idle while
  // the round shown is the dashboard's own.
  audit: ReadResult<RoundAudit | null>;
}

export function useRoundNodes(cycle: string, round: number): RoundNodes {
  const { dash } = useDashboard(cycle);
  const now = dash?.current_round;
  const showsCurrent = round === now?.round;
  const audit = useRead(showsCurrent ? null : read("cycle-round-audit", { address: cycle, round_num: round }));
  const nodes = (showsCurrent ? now.nodes : readyData(audit)?.nodes) ?? EMPTY;
  return { nodes, audit };
}
