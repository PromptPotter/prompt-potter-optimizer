import type {
  ServedDashboard,
  ArmName,
  Candidate,
  CellRow,
  RunStanding,
  ServedArm,
  ServedRound,
} from "@/lib/api/types";
import { OBSERVE_STATES, type ObserveState } from "@/lib/address";

const OBSERVE_LABELS: Record<ObserveState, string> = {
  best: "Best",
  latest: "Most recent",
  round: "Round",
};

// One arm of a round, in flight or filed: both reads serve the one `ServedArm` shape.
export function servedArm(arms: readonly ServedArm[], key: string | null): ServedArm | null {
  if (!key) return null;
  return arms.find((a) => a.reading.arm.key === key) ?? null;
}

const placeOf = (address: string): string => address.slice(address.indexOf("/"));

// The candidate at *address* on the line *dash* serves. A line holds one arm a place, so a fork's own
// address of an arm it inherited finds it where it ran.
export function candidateOn(dash: ServedDashboard | null, address: string | null): Candidate | null {
  return address === null ? null : (dash?.line.find((c) => placeOf(c.address) === placeOf(address)) ?? null);
}

// The lead of a failed cells read beside a copy: the copy offers no cells.
export const COPY_WITHOUT_CELLS = "Copies carry no cells:";

// Keys are the served names, so a paste greps against `round_NNNN.json`; cells are ALL of them, never the render cap.
export function searchpointCopyChoices(
  arm: ServedArm,
  cells: readonly CellRow[],
): { key: string; label: string; data: unknown }[] {
  const spec = armSpec(arm);
  const scored = { ...spec, scored: arm.reading };
  const full = { key: "full", label: `Spec + scores + ${cells.length} cells`, data: { ...scored, cells } };
  return [
    { key: "spec", label: "Searchpoint spec", data: spec },
    { key: "scored", label: "Spec + scores", data: scored },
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
  if (lines.length === 0) lines.push("(this searchpoint carries no prompt fields)\n");
  lines.push(`pipeline config:\n${JSON.stringify(resolved_params, null, 2)}`);
  return lines.join("\n");
}

export interface ObserveSelection {
  round: number | null;
  observe: ObserveState | null;
}

export interface ObserveSubject {
  state: ObserveState;
  options: { value: ObserveState; label: string }[];
  point: Candidate | null;
  // How the point stands ("best · C1.3").
  title: string;
  // The round as served, its verdict too, so a card names one round; null for the one no file
  // holds yet (`round_axis.unfiled`).
  reading: ServedRound | null;
  round: number | null;
  live: boolean;
}

function subjectTitle(state: ObserveState, target: ArmName, inFlight: boolean): string {
  switch (state) {
    case "round":
      return `round ${target.round} · ${target.label}`;
    case "best":
      return `${target.round === 0 ? "origin" : "best"} · ${target.label}`;
    case "latest":
      return inFlight ? `live — ${target.label}` : `latest · ${target.label}`;
  }
}

function closedRound(dash: ServedDashboard | null, round: number): ServedRound | null {
  if (!dash || round === dash.round_axis.unfiled) return null;
  return dash.rounds.find((x) => x.round === round) ?? null;
}

// *dash* and *standing* are the viewed cycle's.
export function resolveObserveSubject(
  dash: ServedDashboard | null,
  standing: RunStanding | null,
  selection: ObserveSelection,
): ObserveSubject {
  // Served `round_axis.live` is the round in flight: null once no producer appends or it closed.
  const latest = dash?.observed ?? null;
  const liveRound = dash?.round_axis.live ?? null;
  const inFlight = latest !== null && latest.round === liveRound;
  const targets: Record<ObserveState, ArmName | null> = {
    best: standing?.selection ?? null,
    latest,
    // Served `leading` is the arm the selector read the round off, so a held round still has one.
    round: dash?.rounds.find((x) => x.round === selection.round)?.leading ?? null,
  };
  const asked = selection.observe && targets[selection.observe] ? selection.observe : null;
  const followsLive = !asked && !targets.round;
  const state: ObserveState =
    asked ?? (targets.round ? "round" : inFlight ? "latest" : targets.best ? "best" : "latest");
  const target = targets[state];
  const round = followsLive && liveRound != null ? liveRound : (target?.round ?? null);
  const reading = target ? closedRound(dash, target.round) : null;
  return {
    state,
    // An unavailable state is DROPPED, never disabled; the order is `OBSERVE_STATES`'.
    options: OBSERVE_STATES.filter((s) => targets[s]).map((s) => ({
      value: s,
      label: s === "round" && selection.round != null ? `Round ${selection.round}` : OBSERVE_LABELS[s],
    })),
    point: (target && dash?.line.find(({ reading: { arm } }) => arm.round === target.round && arm.key === target.key)) ?? null,
    title: target ? subjectTitle(state, target, inFlight) : "",
    reading,
    round,
    live: round != null && round === liveRound,
  };
}
