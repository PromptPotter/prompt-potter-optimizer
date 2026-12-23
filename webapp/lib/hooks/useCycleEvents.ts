import { useEffect, useState } from "react";
import { readUrl } from "@/lib/api";
import { API, door } from "@/lib/api/client";
import { openLiveStream } from "@/lib/live-stream";
import { useGoneAddress } from "@/lib/state/workspace";
import type { ActivityState, StampedEnvelope } from "@/lib/api/types";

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

  const goneAddress = useGoneAddress();
  const addressGone = goneAddress?.cause === "gone" && goneAddress.address === address;

  useEffect(() => {
    if (address === null || addressGone || !door.streams()) return;
    // The newest frame's cursor, sent back as read: a reopen asks only what came after it.
    let cursor: { since: string; landing: string } | null = null;
    return openLiveStream<StampedEnvelope>(
      () => API + readUrl("cycle-events", { address }, cursor ?? {}),
      { surface: "cycle-events", address },
      {
        connected: setConnected,
        frame: (env) => {
          // A frame queued across a reconnect would paint and linger: this feed never re-validates.
          if (env.address !== address) return;
          cursor = env.sequence === null ? null : { since: String(env.sequence), landing: env.landing };
          setActivity(env.activity);
        },
      },
    );
  }, [address, addressGone]);

  return { ...activity, connected };
}
