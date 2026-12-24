import { Axis, Facts, Fold } from "@/components/ui";
import { CELL_SET_NAME_WORDS, LIFT_SIDE_INFO, LIFT_SIDE_PLAIN_WORDS, READING_STATE_INFO, type ReadPair, type UnreadPair } from "@/lib/api/types";
import { count } from "@/lib/format";

type Pair = ReadPair | UnreadPair;

export const sideTone = (pair: Pair | null | undefined): "gain" | "loss" | null =>
  pair?.state !== "read" ? null : pair.headline.side === "above" ? "gain" : pair.headline.side === "below" ? "loss" : null;

/** Why two versions are not told apart yet, or how sure the difference is: one sentence, then the exact terms. */
export function Verdict({ pair, plain = true }: { pair: Pair; plain?: boolean }) {
  if (pair.state !== "read") return <p className="quiet">{READING_STATE_INFO[pair.state].sentence}</p>;
  const { headline: h, cell_set: on } = pair;
  const e = h.estimate;
  const reach = Math.max(...[e.value, e.ci_lo ?? e.value, e.ci_hi ?? e.value].map(Math.abs)) * 1.1 || 1;
  return (
    <div>
      {plain && <p>{LIFT_SIDE_PLAIN_WORDS[h.side]}</p>}
      <Fold title={`${e.point} on ${count(pair.coverage.shared, "example")}: ${h.flips.gained} fixed, ${h.flips.lost} broken`}>
        <Axis est={e} tone={sideTone(pair)} span={[-reach, reach]} />
        <Facts
          rows={[
            ["Difference", <span key="e">{e.text}</span>],
            ["Read", CELL_SET_NAME_WORDS[on.name]],
            [`${pair.a.address.arm?.label ?? "Before"} → ${pair.b.address.arm?.label ?? "after"}`, `${h.rate_a_text} → ${h.rate_b_text}`],
            ["Examples fixed / broken / the same", `${h.flips.gained} / ${h.flips.lost} / ${h.flips.unchanged}`],
            ["p-value", `${h.p_value.toPrecision(2)} (the least these examples could show: ${h.p_floor.toPrecision(2)})`],
            ["Verdict", LIFT_SIDE_INFO[h.side].verdict],
            ...pair.beside.map((b) => [`The same by ${b.measurand.key}`, b.estimate.text] as const),
          ]}
        />
      </Fold>
    </div>
  );
}
