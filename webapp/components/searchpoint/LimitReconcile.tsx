import { useState } from "react";
import type { RunLimitOverrides } from "@/lib/api";
import { CAP_AXIS_INFO, type Refusal } from "@/lib/api/types";
import { budgetAxis } from "@/lib/derivations";
import { capRefusal, numberInput, parseCapIn, type CapBounds } from "@/lib/run-limits";
import { CommitInput } from "@/components/ui";
import { setIn } from "@/components/ingest/SchemaFields";
import { useDashboard } from "@/lib/state/dashboard";

const ROUNDS = CAP_AXIS_INFO.rounds;
const WALL_CLOCK = CAP_AXIS_INFO.wall_clock_s;
const MONEY = ["usd", "tokens"] as const;

export function LimitReconcile({
  address,
  limits,
  refusal,
  onChange,
}: {
  address: string;
  limits: RunLimitOverrides;
  // The offer's: one that finds the campaign's ceiling held is passed by naming a higher one here.
  refusal: Refusal | null;
  onChange: (limits: RunLimitOverrides) => void;
}) {
  const { dash } = useDashboard(address);
  // Each box as typed, so a press beside it meets the offer for what it shows.
  const [typed, setTyped] = useState<Record<string, string>>({});
  const left = dash?.fork_remainder ?? null;
  const rl = dash?.run_limits ?? null;
  const declared = rl?.optimizer ?? [];
  const caps = dash?.cap_lines ?? [];
  const capped = rl != null && (budgetAxis(rl.budget, "usd") != null || budgetAxis(rl.budget, "tokens") != null);
  const parentWallClock = rl ? budgetAxis(rl.budget, "wall_clock_s") : null;
  const asked = MONEY.filter(
    (axis) =>
      limits.budget?.[axis] != null ||
      (refusal?.code === "campaign_ceiling_held" && refusal.next_acts.some((act) => act.field === `budget.${axis}`)),
  );
  const wall = dash?.caps.caps.find((c) => c.axis === "wall_clock_s")?.lines[0];

  const ph = (v: number | "unbounded" | null | undefined) => String(v ?? "inherit");
  // Blank names nothing, so the axis inherits the parent's.
  const box = (path: string[], label: string, placeholder: string, spec: CapBounds & { scale: number }) => (
    <CommitInput
      {...numberInput(spec)}
      className="limit-input"
      value={typed[label] ?? ""}
      asTyped
      refusal={capRefusal(spec)}
      placeholder={placeholder}
      aria-label={`Fork ${label}`}
      onCommit={(text) => {
        const cap = parseCapIn(text, spec);
        setTyped((boxes) => ({ ...boxes, [label]: text }));
        onChange(setIn(limits, path, "value" in cap ? cap.value : null));
      }}
    />
  );

  return (
    <div className="limit-reconcile">
      <span className="text-title-xs">Reconcile run limits</span>

      <label className="limit-row">
        <span className="text-dim-sm">{ROUNDS.title}</span>
        {box(["budget", "rounds"], ROUNDS.title.toLowerCase(), ph(left?.rounds), ROUNDS)}
        <small className="limit-note">
          {left?.parent_rounds != null
            ? `${left.rounds_closed} of ${left.parent_rounds} used — blank runs the rest from R1`
            : "parent uncapped — set a cap for the fork"}
        </small>
      </label>

      <label className="limit-row">
        <span className="text-dim-sm">{WALL_CLOCK.title}</span>
        {box(
          ["budget", "wall_clock_s"],
          `${WALL_CLOCK.title.toLowerCase()} in ${WALL_CLOCK.unit}`,
          ph(parentWallClock === null ? null : parentWallClock / WALL_CLOCK.scale),
          WALL_CLOCK,
        )}
        <small className="limit-note">
          {wall != null && parentWallClock != null
            ? `parent cap ${wall.label} per launch; blank inherits`
            : `${WALL_CLOCK.unit} per launch; a remote cell still open at the edge is cut — blank inherits`}
        </small>
      </label>

      {(asked.length > 0 ? asked : MONEY.slice(0, 1)).map((axis) => (
        <div key={axis} className="limit-row">
          <span className="text-dim-sm">{CAP_AXIS_INFO[axis].title}</span>
          {asked.includes(axis) &&
            box(
              ["budget", axis],
              `${CAP_AXIS_INFO[axis].title.toLowerCase()} in ${CAP_AXIS_INFO[axis].unit}`,
              ph(rl && budgetAxis(rl.budget, axis)),
              CAP_AXIS_INFO[axis],
            )}
          <small className="limit-note">
            {!capped
              ? "the campaign is uncapped — set its cap on the run's controls"
              : `${caps.length ? caps.join(" · ") : "the campaign's cap"} — beside a run in flight, what you name is this fork's own budget on top of it`}
          </small>
        </div>
      ))}

      {declared.length > 0 ? (
        <details className="limit-advanced">
          <summary>Advanced — the optimizer&apos;s own limits</summary>
          <div className="limit-advanced-body">
            {declared.map((l) => (
              <label key={`${l.node}.${l.knob}`} className="limit-row">
                <span className="text-dim-sm">{l.label}</span>
                {box(
                  ["nodes", l.node, "config", l.knob],
                  l.label,
                  ph(l.value),
                  l.integer ? { integer: true, scale: 1 } : { maximum: 1, scale: 1 },
                )}
              </label>
            ))}
            <small className="limit-note">Blank inherits the parent&apos;s value.</small>
          </div>
        </details>
      ) : (
        <small className="limit-note">
          This optimizer declares no run limits of its own; its knobs are on the Optimizer page.
        </small>
      )}

      <small className="limit-reconcile-foot">The fork numbers rounds from 1.</small>
    </div>
  );
}
