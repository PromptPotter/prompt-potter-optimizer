import { useEffect, useState } from "react";
import { followCycle } from "@/lib/live-stream";
import type { ActivityState } from "@/lib/api/types";

interface CycleEventsState extends ActivityState {
  connected: boolean;
}

const NO_ACTIVITY: ActivityState = { status: null, notices: [], decision: null };

export function useCycleEvents(address: string | null): CycleEventsState {
  const [activity, setActivity] = useState<ActivityState>(NO_ACTIVITY);
  const [connected, setConnected] = useState(false);

  const [prevAddress, setPrevAddress] = useState(address);
  if (address !== prevAddress) {
    setPrevAddress(address);
    setActivity(NO_ACTIVITY);
    setConnected(false);
  }

  useEffect(() => {
    if (address === null) return;
    return followCycle({ address, connected: setConnected, line: (env) => setActivity(env.activity) });
  }, [address]);

  return { ...activity, connected };
}
