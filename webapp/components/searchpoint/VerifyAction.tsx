import { useState } from "react";
import { commands, type VerifyStrategy } from "@/lib/api/commands";
import {
  PASS_REFUSAL_INFO,
  VERIFY_STRATEGY_LABELS,
  VERIFY_WORDS,
  type Candidate,
  type CommandResponses,
} from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";
import { useStoppable } from "@/lib/hooks/useStoppable";
import { useCycleAt } from "@/lib/state/lineage";
import { filled } from "@/lib/format";
import {
  Button,
  Chip,
  CommitInput,
  FailureLine,
  HoverCard,
  IconMore,
  Menu,
  MenuRadioGroup,
  MenuSep,
} from "@/components/ui";

// The answer of a verify that bought nothing: every fresh cell was already measured.
type Saturated = Extract<CommandResponses["verify-candidate"], { kind: "verify_saturated" }>;

const STRATEGIES = wordKeys(VERIFY_STRATEGY_LABELS).map((value) => ({
  value,
  label: VERIFY_STRATEGY_LABELS[value],
}));

export function VerifyAction({ cycle: address, candidate, label }: { cycle: string; candidate: Candidate; label: string }) {
  // A press is the candidate's it was pressed on: another cycle or candidate paints none of it.
  const here = candidate.address;
  const pass = useStoppable("verify-candidate", address, here);
  const [strategy, setStrategy] = useState<VerifyStrategy>("random");
  const [samples, setSamples] = useState("");
  const [saturated, setSaturated] = useState<{ at: string; answer: Saturated } | null>(null);
  const said = saturated?.at === here ? saturated.answer : null;
  // The served admission of the cycle it files on, the one the command is refused by, its reader
  // joined (`read_only`: it reads the passes and presses none); null under a moment.
  const admission = useCycleAt(address)?.facts.verify ?? null;
  const offered = admission !== null && admission.refusal !== "read_only";

  const offer = candidate.verify_offer;
  const busy = pass.sending || candidate.verify?.state === "running";
  // Held as typed, so a count that is none keeps its mark past the menu, and no verify runs under another.
  const counted = samples === "" || /^[1-9]\d*$/.test(samples);

  const note = !offered
    ? null
    : said
      ? filled(VERIFY_WORDS.saturated, said)
      : admission.refusal
        ? PASS_REFUSAL_INFO[admission.refusal]
        : counted
          ? offer?.said
          : `“${samples}” is no count of cells: give a whole number in the options, or leave it blank.`;

  function run() {
    setSaturated(null);
    pass.press(
      (commandId) =>
        // `samples` omitted is the server's count (`held_out.py::derive_verify_samples`).
        commands["verify-candidate"](
          {
            address,
            candidate_id: candidate.reading.arm.key,
            strategy,
            ...(samples === "" ? {} : { samples: Number(samples) }),
          },
          commandId,
        ),
      (answer) => setSaturated("kind" in answer ? { at: here, answer } : null),
    );
  }

  return (
    <div className="verify-action">
      {offered ? <div className="verify-action-row">
        <Button onClick={run} disabled={busy || !counted || !admission.can_run || offer?.samples === 0}>
          {busy ? "Verifying…" : `Verify ${label}`}
        </Button>
        {pass.stop && (
          <HoverCard content="Stop at the next cell; what it measured is read and kept.">
            <Button onClick={pass.stop} disabled={pass.stopping.pending !== null}>
              Stop
            </Button>
          </HoverCard>
        )}
        <Menu
          align="left"
          renderTrigger={({ open, toggle }) => (
            <Chip
              icon
              on={open || strategy !== "random" || samples !== ""}
              expanded={open}
              ariaLabel="Verify options"
              title="Which cells a verify picks, and how many"
              onClick={toggle}
            >
              <IconMore />
            </Chip>
          )}
        >
          {() => (
            <>
              <MenuRadioGroup
                label="Fresh cells picked"
                value={strategy}
                options={STRATEGIES}
                onChange={setStrategy}
              />
              <MenuSep />
              <label className="verify-samples">
                <span>cells</span>
                <CommitInput
                  type="text"
                  inputMode="numeric"
                  value={samples}
                  placeholder={offer ? String(offer.samples) : undefined}
                  aria-label="Fresh cells to measure; blank takes the most offered"
                  aria-invalid={!counted}
                  onCommit={setSamples}
                />
              </label>
            </>
          )}
        </Menu>
      </div> : null}
      {note && <p className="verify-action-note">{note}</p>}
      <FailureLine failure={pass.failure} />
      <FailureLine failure={pass.stopping.failure} />
    </div>
  );
}
