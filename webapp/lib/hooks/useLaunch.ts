import { useEffect, useMemo, useState } from "react";
import { read } from "@/lib/api/reads";
import type { CommandReading } from "@/lib/api/types";
import { refusalText, withActs } from "@/lib/derivations";
import { useCommand, type CommandFailure } from "./useCommand";
import { readyData, useRead } from "./useRead";

// A launch as its command reads on the feed, its ack answering only its jobs: the cycle a job
// STARTed on, else how every job of it ended before one (refused in its own process, or withdrawn
// by an expiry or another tab's cancel).
export type FollowedLaunch =
  | { stage: "waiting" }
  | { stage: "started"; address: string }
  | { stage: "ended"; failure: CommandFailure };

const ENDED: ReadonlySet<CommandReading["status"]> = new Set(["completed", "failed", "cancelled"]);
const WAITING: FollowedLaunch = { stage: "waiting" };

/** The address a job STARTed on first (served null until it did), else the STATUS, then its job's END refusal. */
export function launchRead(reading: CommandReading | null): FollowedLaunch {
  if (!reading) return WAITING;
  const address = reading.standings.find((job) => job.address !== null)?.address;
  if (address) return { stage: "started", address };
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
  onStarted?: (address: string) => void,
) {
  const cmd = useCommand<V>(surface, scope);
  const [sent, setSent] = useState<{ scope: string | null; commandId: string } | null>(null);
  const following = sent !== null && sent.scope === scope ? sent.commandId : null;
  const reading = readyData(useRead(following !== null ? read("command", { command_id: following }) : null));
  const launch = useMemo(() => (following === null ? WAITING : launchRead(reading)), [following, reading]);
  const started = launch.stage === "started" ? launch.address : null;
  useEffect(() => {
    if (started) onStarted?.(started);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [started]);
  return {
    /** Every job of it has ended, one that STARTed included. */
    ended: reading !== null && ENDED.has(reading.status),
    /** Its POST in flight. */
    sending: cmd.pending,
    /** Acked, no job of it STARTed or ended yet. */
    waiting: following !== null && launch.stage === "waiting",
    /** Each of its jobs, by id: what `cancel-queued` withdraws while it waits in line. */
    jobs: reading?.standings.map((job) => job.job_id) ?? [],
    /** How each of its jobs stands, in its command's served words; null until that read answers. */
    said: reading?.said ?? null,
    launch,
    /** Whether `failure` is a job's END refusal, which its cycle's read serves too (`refused_with`, or the offer's
     *  `refusal` where that says the same). */
    endedRefused: cmd.failure === null && launch.stage === "ended",
    failure: cmd.failure ?? (launch.stage === "ended" ? launch.failure : null),
    clear: () => {
      cmd.clear();
      setSent(null);
    },
    send: <R extends { command_id: string; launches?: unknown[] }>(verb: V, post: () => Promise<R>, then?: (r: R) => void) => {
      setSent(null);
      return cmd.run(verb, post, (answered) => {
        then?.(answered);
        if (answered.launches?.length) setSent({ scope, commandId: answered.command_id });
      });
    },
  };
}
