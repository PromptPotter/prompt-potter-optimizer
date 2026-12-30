import { useEffect, useState } from "react";
import { followCycle, useStream } from "@/lib/live-stream";
import type { ActivityState } from "@/lib/api/types";

interface CycleEventsState extends ActivityState {
  connected: boolean;
}

const NO_ACTIVITY: ActivityState = { status: null, notices: [], decision: null };

export function useCycleEvents(address: string | null): CycleEventsState {
  const [activity, setActivity] = useState<ActivityState>(NO_ACTIVITY);
  const open = useStream((s) => s.open);

  const [prevAddress, setPrevAddress] = useState(address);
  if (address !== prevAddress) {
    setPrevAddress(address);
    setActivity(NO_ACTIVITY);
  }

  useEffect(() => {
    if (address === null) return;
    return followCycle({ address, line: (env) => setActivity(env.activity) });
  }, [address]);

  return { ...activity, connected: address !== null && open };
}
