import type { ArmReading, CellRow, NodePrompt, ServedArm } from "@/lib/api/types";

export interface ObserveConfig {
  // `OptSearchPoint.prompts`: per prompt node, its fields and shots.
  prompts: Record<string, NodePrompt>;
  config: Record<string, unknown>;
  // The header its reader names ("selected · C1.3"); never a join key.
  label: string;
}

// Keys are the served names, so a paste greps against `round_NNNN.json`; cells are ALL of them, never the render cap.
export function searchpointCopyChoices({
  cfg,
  reading,
  cells = [],
}: {
  cfg: ObserveConfig | null;
  reading: ArmReading | null;
  cells?: readonly CellRow[];
}): { key: string; label: string; data: unknown }[] {
  const label = reading?.arm.label;
  const spec = cfg
    ? {
        // Only a reading's served label greps against the round file; the decorated header rides `shown_as`.
        ...(label !== undefined ? { label } : { shown_as: cfg.label }),
        resolved_params: cfg.config,
        prompts: cfg.prompts,
      }
    : null;
  const scored = reading ? { ...(spec ?? { label }), scored: reading } : null;

  const choices: { key: string; label: string; data: unknown }[] = [];
  if (spec) choices.push({ key: "spec", label: "Searchpoint spec", data: spec });
  if (scored) choices.push({ key: "scored", label: "Spec + scores", data: scored });
  if (scored && cells.length > 0) {
    choices.push({
      key: "full",
      label: `Spec + scores + ${cells.length} cells`,
      data: { ...scored, cells },
    });
  }
  return choices;
}

// NOT the runnable string: the backend renders that per node, and nothing serves it.
export function searchpointText(cfg: ObserveConfig): string {
  const lines: string[] = [];
  for (const [node, p] of Object.entries(cfg.prompts)) {
    for (const [key, v] of Object.entries(p.fields)) {
      if (v.trim()) lines.push(`${node}.${key}:\n${v.trim()}\n`);
    }
    if (p.shots.length > 0) lines.push(`${node}.shots: ${p.shots.join(", ")}\n`);
  }
  if (lines.length === 0) lines.push("(this searchpoint carries no prompt fields)\n");
  lines.push(`pipeline config:\n${JSON.stringify(cfg.config, null, 2)}`);
  return lines.join("\n");
}

// A node asks for the prompt IT runs (absent = none); the whole searchpoint for every node's.
export function armObserveConfig(
  arm: ServedArm | null,
  label: string,
  nodeId?: string | null,
): ObserveConfig | null {
  if (!arm) return null;
  const prompts = arm.prompts ?? {};
  const own = nodeId ? prompts[nodeId] : undefined;
  return {
    prompts: nodeId ? (own ? { [nodeId]: own } : {}) : prompts,
    config: arm.resolved_params ?? {},
    label,
  };
}

