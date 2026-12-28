// A null `health` probe means not probed yet ("probing"), never down.

import { type BackendHealthResponse, BACKEND_REACHABILITY_INFO } from "@/lib/api/types";

interface ConnectorReachability {
  reachable: boolean;
  stateCls: "live" | "offline" | "idle";
  stateLabel: string;
}

export function connectorReachability(health: BackendHealthResponse | null): ConnectorReachability {
  const reachable = health?.status === "live";
  return {
    reachable,
    stateCls: reachable ? "live" : health ? "offline" : "idle",
    stateLabel: health ? BACKEND_REACHABILITY_INFO[health.status].label : "probing…",
  };
}
