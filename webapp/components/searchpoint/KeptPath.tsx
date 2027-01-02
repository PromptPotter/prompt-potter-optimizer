import { Fragment } from "react";
import { EstimateText, HoverCard } from "@/components/ui";
import type { Candidate } from "@/lib/api/types";
import { candidateName, CROWN, liftOf } from "@/lib/derivations";
import { sideTone } from "@/lib/format";
import { choose } from "@/lib/state/workspace";

// How the prompt got here: the start and each one kept, by what it gained over the one before, then the one being read
// where it was not kept. Pressed, each is read in its turn.
export function KeptPath({ line, at, best }: { line: readonly Candidate[]; at: string; best: string | null }) {
  const steps = line.filter(({ address, reading }) => reading.arm.round === 0 || reading.election.crown !== null || address === at);
  if (steps.length < 2) return null;
  return (
    <nav className="kept-path" aria-label="How the prompt got here">
      {steps.map(({ address, reading }, i) => {
        const lift = liftOf(reading.vs_reference);
        const passed = reading.arm.round > 0 && reading.election.held && reading.election.crown === null;
        return (
          <Fragment key={address}>
            {i > 0 && <span aria-hidden="true">→</span>}
            <button type="button" className="quiet-btn" aria-pressed={address === at} onClick={() => choose({ kind: "candidate", of: address })}>
              {candidateName({ ...reading.arm, address })}
              {address === best && ` ${CROWN}`}
            </button>
            {lift && (
              <HoverCard content={<>Over the best one before it, on the same questions: <EstimateText estimate={lift.estimate} />, {lift.verdict}.</>} focusable>
                <span className={sideTone(lift.side)}>{lift.estimate.point}</span>
              </HoverCard>
            )}
            {passed && <span className="text-dim-xs">not kept</span>}
          </Fragment>
        );
      })}
    </nav>
  );
}
