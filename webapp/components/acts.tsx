// The sends more than one place offers: running a run, and checking a prompt on examples it never saw. Each asks the
// server's own admission what may be pressed and why not.

import { useState } from "react";
import { commands, mintCommandId } from "@/lib/api";
import { PASS_REFUSAL_INFO, REFUSED_WITH_WORDS, type PassAdmission } from "@/lib/api/types";
import { phaseWalks, refusalText } from "@/lib/derivations";
import { useCommand } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { useDash, useFiles, useRun, useTree } from "@/lib/run";

export function useRunControl() {
  const { address } = useRun();
  const { cycle } = useTree();
  const { dash } = useDash();
  const files = useFiles();
  const pause = useCommand<"pause">("run-control", address);
  const launch = useLaunch<"start-run">("run-control", address);
  // The address a pause was pressed on: a run finishes the answers it has out before it stops.
  const [pressed, setPressed] = useState<string | null>(null);
  const phase = cycle?.state.status.run_phase;
  const [was, setWas] = useState(phase);
  if (phase !== was) {
    setWas(phase);
    if (!phaseWalks(phase)) setPressed(null);
  }
  const admission = cycle?.state.admission ?? null;
  const offers = admission?.offers ?? null;
  const allowed = offers !== null && files(offers === "pause" ? "pause" : "start-run");
  const refused = admission?.refused_with ?? null;
  const pausing = pressed === address && pause.failure === null && offers === "pause";
  // Sent as served: a run that has parted from its record goes on as a fork.
  const start = (rounds?: number) => void launch.send("start-run", () => commands["start-run"]({ address, ...admission?.payload, ...(rounds === undefined ? {} : { step_rounds: rounds }) }));
  return {
    offers: allowed ? offers : null,
    label: admission?.label ?? "",
    busy: pausing || pause.pending !== null ? "Pausing" : launch.sending !== null || launch.waiting ? "Starting" : null,
    note: pausing ? (dash?.pausing_note ?? null) : null,
    refused: refused === null ? null : `${REFUSED_WITH_WORDS.refused_with}: ${refusalText(refused)}`,
    refusal: refusalText(admission?.refusal ?? null),
    // How a launch ended is the run's own last word where it serves one.
    failure: pause.failure ?? (launch.endedRefused && (refused ?? admission?.refusal ?? null) !== null ? null : launch.failure),
    press: () => {
      if (offers !== "pause") return start();
      setPressed(address);
      void pause.run("pause", () => commands.pause({ address }));
    },
    // One round, then a pause.
    step: allowed && offers !== null && offers !== "pause" ? () => start(1) : null,
  };
}

// A check that spends money, can be stopped, and answers once it is done.
export function usePass<K extends "held-out" | "verify-candidate">(kind: K, scope: string) {
  const cmd = useCommand<K>(kind, scope);
  const stop = useCommand<"cancel">(`${kind}-stop`, scope);
  const [acting, setActing] = useState<{ at: string; id: string } | null>(null);
  const [answered, setAnswered] = useState<{ at: string; answer: Awaited<ReturnType<(typeof commands)[K]>> } | null>(null);
  const mine = acting?.at === scope ? acting.id : null;
  return {
    sending: cmd.pending !== null,
    failure: cmd.failure ?? stop.failure,
    answer: answered?.at === scope ? answered.answer : null,
    send: (payload: Parameters<(typeof commands)[K]>[0]) => {
      const id = mintCommandId();
      setActing({ at: scope, id });
      setAnswered(null);
      const post = commands[kind] as (payload: Parameters<(typeof commands)[K]>[0], id: string) => ReturnType<(typeof commands)[K]>;
      void cmd
        .run<Awaited<ReturnType<(typeof commands)[K]>>>(
          kind,
          () => post(payload, id) as Promise<Awaited<ReturnType<(typeof commands)[K]>>>,
          (answer) => setAnswered({ at: scope, answer }),
        )
        .finally(() => setActing((a) => (a?.id === id ? null : a)));
    },
    // Null while none of this page's own is out.
    stop: mine === null ? null : () => void stop.run("cancel", () => commands.cancel({ command_id: mine })),
    stopping: stop.pending !== null,
  };
}

export const whyNot = (admission: PassAdmission | null | undefined): string | null => (admission?.refusal ? PASS_REFUSAL_INFO[admission.refusal] : null);

// The start and the pick on the examples kept back from the search.
export function useHeldOut() {
  const { campaign } = useRun();
  const bench = useTree().cycle?.facts.bench ?? null;
  const pass = usePass("held-out", campaign);
  return {
    ...pass,
    offered: bench?.offered === true && bench.refusal !== "read_only",
    grading: pass.sending || bench?.refusal === "in_flight",
    why: bench?.can_run ? null : whyNot(bench),
    count: bench && typeof bench.scored === "number" && typeof bench.expected === "number" ? `${bench.scored} of ${bench.expected}` : null,
    size: bench?.bench_size ?? null,
    grade: () => pass.send({ campaign_id: campaign }),
  };
}
