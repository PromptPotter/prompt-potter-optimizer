import { useEffect, useMemo, useState } from "react";
import { commandRead } from "@/lib/api/reads";
import type { CommandReading, CycleHop } from "@/lib/api/types";
import { refusalText, withActs } from "@/lib/derivations";
import { useCommand, type CommandFailure } from "./useCommand";
import { readyData, useRead } from "./useRead";

// A launch as its command reads on the feed, its ack answering only its jobs: the cycle a job
// STARTed on, else how every job of it ended before one (refused in its own process, or withdrawn
// by an expiry or another tab's cancel).
export type FollowedLaunch =
  | { stage: "waiting" }
  | { stage: "started"; hop: CycleHop }
  | { stage: "ended"; failure: CommandFailure };

const WAITING: FollowedLaunch = { stage: "waiting" };

/** The STATUS first, its job's END refusal second, the hop last: a job names a cycle before its
 * run starts (a resume's at its ask), so a hop alone says nothing of how its launch went. */
export function launchRead(reading: CommandReading | null): FollowedLaunch {
  if (!reading) return WAITING;
  const started = reading.standings.find((job) => job.started);
  const hop = reading.launches?.find((launch) => launch.job_id === started?.job_id)?.hop;
  if (hop) return { stage: "started", hop };
  if (reading.status !== "failed" && reading.status !== "cancelled") return WAITING;
  // The refusal as its job's END line filed it, its code and details with it; a launch that ended
  // on none (withdrawn with its command) says its served words.
  const refusal = reading.standings.find((job) => job.refusal !== null)?.refusal ?? null;
  const message = refusal ? refusalText(refusal) : withActs(reading.said, reading.next_acts);
  return {
    stage: "ended",
    failure: {
      kind: "refused",
      message,
      errorId: null,
      code: refusal?.code ?? null,
      details: refusal?.details ?? null,
    },
  };
}

/** THE send of a launch: its POST rides `useCommand`'s slot, and past its ack its command is
 * followed until a job of it STARTs (*onStarted*, on that job's cycle: a fork's child, a mint's
 * campaign) or every job ends before one. Either refusal, the POST's or a job's END line's, is the
 * one `failure` its pane renders. *scope* is the subject it was sent on: another subject's surface
 * follows nothing of it. */
export function useLaunch<V extends string>(
  surface: string,
  scope: string | null,
  onStarted?: (hop: CycleHop) => void,
) {
  const cmd = useCommand<V>(surface, scope);
  const [sent, setSent] = useState<{ scope: string | null; commandId: string } | null>(null);
  const following = sent !== null && sent.scope === scope ? sent.commandId : null;
  const reading = readyData(useRead(following !== null ? commandRead(following) : null));
  const launch = useMemo(() => (following === null ? WAITING : launchRead(reading)), [following, reading]);
  const started = launch.stage === "started" ? launch.hop : null;
  useEffect(() => {
    if (started) onStarted?.(started);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [started]);
  /** A launch this surface did not send (a reopened draft's Start), followed on *at*. */
  const follow = (commandId: string, at: string | null = scope) => setSent({ scope: at, commandId });
  return {
    /** Its POST in flight. */
    sending: cmd.pending,
    /** Acked, no job of it STARTed or ended yet. */
    waiting: following !== null && launch.stage === "waiting",
    following,
    launch,
    /** Whether `failure` is a job's END refusal, which its cycle's read serves too (`refused_with`, or the offer's
     *  `refusal` where that says the same). */
    endedRefused: cmd.failure === null && launch.stage === "ended",
    failure: cmd.failure ?? (launch.stage === "ended" ? launch.failure : null),
    send: (verb: V, post: () => Promise<{ command_id: string; launches: unknown[] }>) => {
      setSent(null);
      return cmd.run(verb, post, (answered) => {
        if (answered.launches.length > 0) follow(answered.command_id);
      });
    },
    follow,
    release: () => setSent(null),
  };
}
