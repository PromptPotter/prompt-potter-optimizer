// The two passes that grade beyond the race: one candidate on examples it has never seen, and the run's best on
// the held-out ones. Both cost money, both can be stopped, and both say why they cannot be asked for.

import { useState } from "react";
import { commands, mintCommandId, type VerifyStrategy } from "@/lib/api/commands";
import { PASS_REFUSAL_INFO, READING_STATE_INFO, VERIFY_STRATEGY_LABELS, VERIFY_WORDS, type CommandResponses } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";
import { filled, unitCount } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useVerify } from "@/lib/hooks/useVerify";
import { useCycleAt, useViewedCycle } from "@/lib/state/lineage";
import { useViewed } from "@/lib/state/workspace";
import type { Column } from "@/components/picture/columns";
import { Act, Button, CommitInput, FailureLine, Fold, Num, Rows, Segments } from "@/components/ui";
import { Pair } from "./parts";

type Saturated = Extract<CommandResponses["verify-candidate"], { kind: "verify_saturated" }>;

// A pass being asked for, under the id its Stop names; another subject paints none of it.
function usePass(scope: string | null, here: string) {
  const stop = useCommand<"cancel">("cancel", scope);
  const [acting, setActing] = useState<{ at: string; id: string } | null>(null);
  const id = acting?.at === here ? acting.id : null;
  return {
    begin: () => {
      const next = mintCommandId();
      setActing({ at: here, id: next });
      return next;
    },
    end: (ended: string) => setActing((a) => (a?.id === ended ? null : a)),
    stop: id && (
      <>
        <Button disabled={stop.pending !== null} onClick={() => void stop.run("cancel", () => commands.cancel({ command_id: id }))}>
          Stop, keep what is measured
        </Button>
        <FailureLine failure={stop.failure} />
      </>
    ),
  };
}

export function Verify({ address, column }: { address: string; column: Column }) {
  const cmd = useCommand<"verify-candidate">("verify-candidate", address);
  const here = `${address}\n${column.arm}`;
  const pass = usePass(address, here);
  const [strategy, setStrategy] = useState<VerifyStrategy>("random");
  const [samples, setSamples] = useState("");
  const [saturated, setSaturated] = useState<{ at: string; answer: Saturated } | null>(null);
  const said = saturated?.at === here ? saturated.answer : null;
  const { readings, passes, unit } = useVerify(address);
  const facts = useCycleAt(address)?.facts;
  // The cycle's own admission, the one the command is refused by; `read_only` reads the passes and asks for none.
  const admission = facts?.verify ?? null;
  const offered = admission !== null && admission.refusal !== "read_only";
  const reading = readings.get(column.arm) ?? null;
  const last = passes.get(column.arm) ?? null;
  const flying = last?.state === "running" ? last : null;
  const busy = cmd.pending !== null || flying !== null;
  const counted = samples === "" || /^[1-9]\d*$/.test(samples);
  if (!offered && !reading && !last) return null;

  const run = () => {
    setSaturated(null);
    const id = pass.begin();
    void cmd
      .run(
        "verify-candidate",
        () =>
          // No count is the server's own (`held_out.py::derive_verify_samples`).
          commands["verify-candidate"]({ address, candidate_id: column.arm, strategy, ...(samples === "" ? {} : { samples: Number(samples) }) }, id),
        (answer) => setSaturated("kind" in answer ? { at: here, answer } : null),
      )
      .finally(() => pass.end(id));
  };

  return (
    <Fold
      title="Does it hold on examples it has never seen?"
      glance={busy ? "checking…" : reading ? (reading.held === null ? "checked" : reading.held ? "it held" : "it dropped") : ""}
      open={busy}
    >
      {reading && unit && (
        <>
          <Rows
            items={[
              { key: "was", label: "On the examples of its round", value: <Num of={reading.recorded.fitness} /> },
              { key: "now", label: `On ${unitCount(reading.fresh.n, unit)} it had never seen`, value: <Num of={reading.fresh.fitness} />, note: `Picked: ${VERIFY_STRATEGY_LABELS[reading.strategy]}` },
              { key: "rwas", label: "The same, under the run's formula", value: <><Num of={reading.recorded.composite} bare /> → <Num of={reading.fresh.composite} bare /></> },
            ]}
          />
          <Pair pair={reading.vs_origin} from="for the start" />
        </>
      )}
      {busy && (
        <p role="status">
          {flying && unit ? `Measuring ${unitCount(flying.rows, unit)}: ${flying.scored} in.` : "Measuring…"} The run&apos;s own rounds do not move.
        </p>
      )}
      {!busy && said && <p>{filled(VERIFY_WORDS.saturated, said)}</p>}
      {!busy && last?.failed_as != null && <p className="note-failure">The last check failed: {READING_STATE_INFO[last.failed_as].sentence}</p>}
      {offered && (
        <>
          <Segments label="Which examples to pick" value={strategy} options={wordKeys(VERIFY_STRATEGY_LABELS).map((value) => ({ value, label: VERIFY_STRATEGY_LABELS[value] }))} onChange={setStrategy} />
          <label className="field">
            <span>How many</span>
            <CommitInput type="text" inputMode="numeric" value={samples} placeholder="decided by the round budget" aria-invalid={!counted} onCommit={setSamples} />
          </label>
          <Act
            onClick={run}
            disabled={busy || !admission.can_run}
            why={admission.refusal ? PASS_REFUSAL_INFO[admission.refusal] : counted ? null : `“${samples}” is no count: give a whole number, or leave it empty.`}
          >
            {busy ? "Checking…" : `Check ${column.label}`}
          </Act>
          {pass.stop}
          <FailureLine failure={cmd.failure} />
        </>
      )}
    </Fold>
  );
}

export function GradeBench() {
  const viewed = useViewed();
  const status = useViewedCycle()?.facts.bench ?? null;
  const scope = viewed?.address ?? null;
  const cmd = useCommand<"held-out">("held-out", scope);
  const pass = usePass(scope, scope ?? "");
  if (!viewed || !status?.offered) return null;
  const grading = cmd.pending !== null || status.refusal === "in_flight";
  const campaign = viewed.rootCampaign;
  const grade = () => {
    if (campaign === null) return;
    const id = pass.begin();
    void cmd.run("held-out", () => commands["held-out"]({ campaign_id: campaign }, id)).finally(() => pass.end(id));
  };
  return (
    <>
      <Act disabled={grading || campaign === null || !status.can_run} onClick={grade} why={status.refusal === null ? null : PASS_REFUSAL_INFO[status.refusal]}>
        {grading ? "Grading…" : `Grade it on ${status.bench_size} held-out examples`}
      </Act>
      {pass.stop}
      <FailureLine failure={cmd.failure} />
    </>
  );
}
