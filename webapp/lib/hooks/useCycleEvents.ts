import { useEffect, useState } from "react";
import { cyclePathUrl } from "@/lib/api";
import { openLiveStream } from "@/lib/live-stream";
import { encodeCyclePath, pathLeaf, type CyclePath } from "@/lib/ids";
import { useGoneAddress } from "@/lib/state/workspace";
import type { ActivityState, StampedEnvelope } from "@/lib/api/types";

interface CycleEventsState extends ActivityState {
  connected: boolean;
}

const NO_ACTIVITY: ActivityState = { status: null, notices: [], decision: null };

export function useCycleEvents(path: CyclePath | null): CycleEventsState {
  const [activity, setActivity] = useState<ActivityState>(NO_ACTIVITY);
  const [connected, setConnected] = useState(false);

  // The path as it stood when its `key` last moved: the effect is keyed on it, not the array's per-render identity.
  const key = path ? encodeCyclePath(path) : "";
  const [prevKey, setPrevKey] = useState(key);
  const [held, setHeld] = useState(path);
  if (key !== prevKey) {
    setPrevKey(key);
    setHeld(path);
    setActivity(NO_ACTIVITY);
    setConnected(false);
  }

  const goneAddress = useGoneAddress();
  const addressGone = goneAddress?.cause === "gone" && goneAddress.address === key;

  useEffect(() => {
    if (!held || addressGone) return;
    // A frame queued across a reconnect would paint and linger: this feed never re-validates.
    const expectedCycleId = pathLeaf(held).cycleId;
    // The newest frame's cursor, sent back as read: a reopen asks only what came after it.
    let cursor: { since: string; landing: string } | null = null;
    return openLiveStream<StampedEnvelope>(
      () => cyclePathUrl("cycle-events", held, {}, cursor ?? {}),
      { surface: "cycle-events", address: encodeCyclePath(held) },
      {
        connected: setConnected,
        frame: (env) => {
          if (env.cycle_id !== expectedCycleId) return;
          cursor = env.sequence === null ? null : { since: String(env.sequence), landing: env.landing };
          setActivity(env.activity);
        },
      },
    );
  }, [held, addressGone]);

  return { ...activity, connected };
}
