import { useState } from "react";
import type { RunLimitOverrides } from "@/lib/api";
import { CAP_AXIS_INFO, type CapAxis, type Refusal } from "@/lib/api/types";
import { budgetAxis } from "@/lib/derivations";
import { capSetting, type Setting, settingRefusal, settingValue } from "@/lib/setting";
import { SettingRow, type SettingLook } from "@/components/setting/SettingRow";
import { useDashboard } from "@/lib/state/dashboard";

const LOOK: SettingLook = { as: "label", row: "limit-row", label: "text-dim-sm", input: "limit-input" };
const WALL_CLOCK = CAP_AXIS_INFO.wall_clock_s;
const MONEY = ["usd", "tokens"] as const;

// The launch form is stored nowhere, so null clears its key: a blank box is the absent value.
function setIn<T extends object>(target: T, [head = "", ...rest]: string[], value: unknown): T {
  const { [head]: held, ...out } = target as Record<string, unknown>;
  const next = rest.length > 0 ? setIn(held ?? {}, rest, value) : value;
  return (next === null ? out : { ...out, [head]: next }) as T;
}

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
  const money = capped
    ? `${caps.length ? caps.join(" · ") : "the campaign's cap"} — beside a run in flight, what you name is this fork's own budget on top of it`
    : "the campaign is uncapped — set its cap on the run's controls";

  // Blank names nothing, so the axis inherits the parent's.
  const row = (path: string[], label: string, inherited: unknown, type: Setting, note?: string, unit = "") => (
    <SettingRow
      key={path.join(".")}
      look={LOOK}
      type={type}
      label={label}
      name={`Fork ${note ? label.toLowerCase() : label}${unit}`}
      text={typed[label] ?? ""}
      blank={String(inherited ?? "inherit")}
      asTyped
      invalid={settingRefusal(type)(typed[label] ?? "") !== null}
      onCommit={(text) => {
        setTyped((boxes) => ({ ...boxes, [label]: text }));
        onChange(setIn(limits, path, settingValue(type, text)));
      }}
    >
      {note ? <small className="limit-note">{note}</small> : null}
    </SettingRow>
  );
  const cap = (axis: CapAxis, inherited: unknown, note: string) =>
    row(
      ["budget", axis],
      CAP_AXIS_INFO[axis].title,
      inherited,
      capSetting(axis),
      note,
      axis === "rounds" ? "" : ` in ${CAP_AXIS_INFO[axis].unit}`,
    );

  return (
    <div className="limit-reconcile">
      <span className="text-title-xs">Reconcile run limits</span>
      {cap(
        "rounds",
        left?.rounds,
        left?.parent_rounds != null
          ? `${left.rounds_closed} of ${left.parent_rounds} used — blank runs the rest from R1`
          : "parent uncapped — set a cap for the fork",
      )}
      {cap(
        "wall_clock_s",
        parentWallClock === null ? null : parentWallClock / WALL_CLOCK.scale,
        wall != null && parentWallClock != null
          ? `parent cap ${wall.label} per launch; blank inherits`
          : `${WALL_CLOCK.unit} per launch; a remote cell still open at the edge is cut — blank inherits`,
      )}
      {asked.map((axis) => cap(axis, rl && budgetAxis(rl.budget, axis), money))}
      {asked.length === 0 ? (
        <div className="limit-row">
          <span className="text-dim-sm">{CAP_AXIS_INFO.usd.title}</span>
          <small className="limit-note">{money}</small>
        </div>
      ) : null}

      {declared.length > 0 ? (
        <details className="limit-advanced">
          <summary>Advanced — the optimizer&apos;s own limits</summary>
          <div className="limit-advanced-body">
            {declared.map((l) =>
              row(["nodes", l.node, "config", l.knob], l.label, l.value, {
                kind: "number",
                integer: l.integer,
                minimum: 0,
                maximum: l.integer ? null : 1,
              }),
            )}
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
