import {
  STEP_STATE_WORDS,
  type ArmAt,
  type Candidate,
  type CellRow,
  type RoundStep,
  type ServedArm,
  type ServedDashboard,
  type ServedRound,
} from "@/lib/api/types";
import { cycleIn, isPoint, roundOf } from "@/lib/address";
import type { Thing } from "@/lib/boxes";
import { fmtSecs } from "@/lib/format";
import { candidateName } from "./candidate-views";

// One arm of a round, in flight or filed: both reads serve the one `ServedArm` shape.
export function servedArm(arms: readonly ServedArm[], address: string | undefined): ServedArm | null {
  return arms.find((a) => a.address === address) ?? null;
}

const placeOf = (address: string): string => address.slice(address.indexOf("/"));

// The candidate at *address* on the line *dash* serves. A line holds one arm a place, so a fork's own
// address of an arm it inherited finds it where it ran.
export function candidateOn(dash: ServedDashboard | null, address: string | null): Candidate | null {
  return address === null ? null : (dash?.line.find((c) => placeOf(c.address) === placeOf(address)) ?? null);
}

// The lead of a failed cells read beside a copy: the copy offers no cells.
export const COPY_WITHOUT_CELLS = "Copies carry no answers:";

// Keys are the served names, so a paste greps against `round_NNNN.json`; cells are ALL of them, never the render cap.
export function searchpointCopyChoices(
  arm: ServedArm,
  cells: readonly CellRow[],
): { key: string; label: string; data: unknown }[] {
  const spec = armSpec(arm);
  const scored = { ...spec, scored: arm.reading };
  const full = { key: "full", label: `Setup + scores + ${cells.length} answers`, data: { ...scored, cells } };
  return [
    { key: "spec", label: "Setup", data: spec },
    { key: "scored", label: "Setup + scores", data: scored },
    ...(cells.length > 0 ? [full] : []),
    { key: "text", label: "Prompt + config as text", data: searchpointText(spec) },
  ];
}

// What an arm ran, as a copy carries it: `{}` where the arm is not announced or resolved yet.
export function armSpec({ reading, resolved_params, prompts }: ServedArm) {
  return { label: reading.arm.label, resolved_params: resolved_params ?? {}, prompts: prompts ?? {} };
}

// NOT the runnable string: the backend renders that per node, and nothing serves it.
function searchpointText({ resolved_params, prompts }: ReturnType<typeof armSpec>): string {
  const lines: string[] = [];
  for (const [node, p] of Object.entries(prompts)) {
    for (const [key, v] of Object.entries(p.fields)) {
      if (v.trim()) lines.push(`${node}.${key}:\n${v.trim()}\n`);
    }
    if (p.shots.length > 0) lines.push(`${node}.shots: ${p.shots.join(", ")}\n`);
  }
  if (lines.length === 0) lines.push("(this candidate carries no prompt fields)\n");
  lines.push(`pipeline config:\n${JSON.stringify(resolved_params, null, 2)}`);
  return lines.join("\n");
}

// The rounds a run went through, in order: last the one it stands in, in flight or cut short, where no file holds it.
export function roundsOf({ rounds, unfiled_round: unfiled }: ServedDashboard): number[] {
  const closed = rounds.map((r) => r.round);
  return unfiled === null || closed.includes(unfiled) ? closed : [...closed, unfiled];
}

// What the run's figures and chart mark: the point of it chosen, else the best so far and the round it stands in.
export interface Point {
  arm: ArmAt | null;
  // How it stands ("best · C1.3"), and whether that is the run's pick.
  title: string;
  best: boolean;
  // Its round as served, its verdict too; null for the one no file holds yet.
  reading: ServedRound | null;
  // The round whose node calls and steps are read.
  round: number | null;
  live: boolean;
}

// *dash* is the cycle *viewed*; a point of another run is none of its.
export function pointAt(dash: ServedDashboard | null, viewed: string | null, chosen: Thing | null): Point {
  const at = isPoint(chosen) && (cycleIn(chosen.of) === viewed || dash?.line.some((c) => c.address === chosen.of)) ? chosen.of : null;
  const closed = (round: number | null) => dash?.rounds.find((r) => r.round === round) ?? null;
  const unfiled = dash?.unfiled_round ?? null;
  const best = dash?.selected ?? null;
  const asked = at === null ? null : roundOf(at);
  // A round stands for the arm the selector read it off, so a held one still has one, or in flight for the newest; for its
  // first where it was read off none, as where each was stopped or refused.
  const own = asked === unfiled ? dash?.observed : closed(asked)?.leading;
  const armOf = (c: Candidate | null | undefined) => (c ? { ...c.reading.arm, address: c.address } : null);
  const ofRound = own?.round === asked ? own : armOf(dash?.line.find((c) => c.reading.arm.round === asked));
  const arm = at === null ? (best ?? dash?.observed ?? null) : (armOf(candidateOn(dash, at)) ?? ofRound);
  const round = asked ?? (dash && roundsOf(dash).at(-1)) ?? null;
  const leads = arm !== null && arm.key === best?.key;
  return {
    arm,
    title: arm === null ? "" : `${leads ? "best" : `round ${arm.round}`} · ${candidateName(arm)}`,
    best: leads,
    reading: closed(at === null ? (arm?.round ?? null) : asked),
    round,
    live: dash?.live === true && round === unfiled,
  };
}

// A round's steps, in the order it ran them: a closed one's, or the one's it stands in.
export function stepsOf(dash: ServedDashboard | null, round: number | null): readonly RoundStep[] {
  const now = dash?.current_round;
  return dash?.rounds.find((r) => r.round === round)?.steps ?? (now?.round === round ? now.steps : []);
}

// How a step stands, in the served word of its state, and the time it took.
export function stepStands({ state, seconds }: RoundStep): string {
  return [STEP_STATE_WORDS[state], seconds === null ? null : fmtSecs(seconds)].filter(Boolean).join(" · ");
}
