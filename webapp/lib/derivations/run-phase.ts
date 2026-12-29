import {
  type HierarchyState,
  type NextAct,
  type StopReading,
  RUN_PHASE_INFO,
  STOP_REASON_INFO,
} from "@/lib/api/types";
import { refusalText, withActs } from "@/lib/api/errors";

/** A stop as served, then its step and the acts past it the cycle's admission offers its reader
 * (served `stop_acts`) — a pause asked and not yet reached, where the run stops. */
export function stopNote(stop: StopReading, acts: readonly NextAct[]): string {
  if (stop.stop_reason === null) {
    return `${stop.said} — ${refusalText(RUN_PHASE_INFO.pausing.refusal) ?? ""}`;
  }
  const next = withActs(STOP_REASON_INFO[stop.stop_reason].next_step, acts);
  return next ? `${stop.said} — ${next}` : stop.said;
}

/** What the run's stop said and what the operator does now; empty where it has not stopped. */
export function runNextStep(state: HierarchyState): string {
  return state.stop === null ? "" : stopNote(state.stop, state.admission.stop_acts);
}
