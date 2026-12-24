import { ACT_WORDS, CAP_AXIS_INFO, type NextAct, type Refusal, type RunPhase, type Said, type StopReading, RUN_PHASE_INFO, STOP_REASON_INFO } from "@/lib/api/types";
import { isCapAxis } from "@/lib/run-limits";

// served: `RUN_PHASE_INFO` is `domain/phases.py`
export function phaseWalks(runPhase: RunPhase | null | undefined): boolean {
  return runPhase != null && RUN_PHASE_INFO[runPhase].walks;
}

/** An act past a refusal in the page's words: what pressing its kind does and the field it fills, or the file read. */
function actText(act: NextAct): string {
  if (act.reads) return `read ${act.reads}`;
  const leaf = act.field.split(".").at(-1) ?? "";
  const name = isCapAxis(leaf) ? CAP_AXIS_INFO[leaf].title.toLowerCase() : leaf.replaceAll("_", " ");
  const field = name && (act.value !== "" ? `${name} (${act.value})` : name);
  return [act.kind && ACT_WORDS[act.kind], field].filter(Boolean).join(": ");
}

/** *said*, then the acts past it in the browser's words. */
export function withActs(said: string, acts: readonly NextAct[]): string {
  const spelled = [...new Set(acts.map(actText))];
  return spelled.length > 0 ? `${said} Next: ${spelled.join("; ")}.`.trim() : said;
}

type RefusalSaid = Readonly<{
  message: Refusal["message"];
  next_acts: readonly NextAct[];
  notes: readonly string[];
}>;

/** A served refusal in the browser's words: its sentence, its acts, then its notes; null where
 * none stands. */
export function refusalText(refusal: RefusalSaid): string;
export function refusalText(refusal: RefusalSaid | null): string | null;
export function refusalText(refusal: RefusalSaid | null): string | null {
  if (refusal === null) return null;
  return [withActs(refusal.message, refusal.next_acts), ...refusal.notes].join(" ");
}

/** A stop as served, and its step under it; what may be pressed past it stands on the line. */
export function stopSaid(stop: StopReading, tone: Said["tone"]): Pick<Said, "tone" | "label" | "sub"> {
  return { tone, label: stop.said, sub: (stop.stop_reason === null ? refusalText(RUN_PHASE_INFO.paused.refusal) : STOP_REASON_INFO[stop.stop_reason].next_step) || null };
}
