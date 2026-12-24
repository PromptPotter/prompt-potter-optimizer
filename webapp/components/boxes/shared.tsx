// What more than one box draws of a run.

import { ARM_END_INFO, SAMPLE_STATUS_LABELS, type ArmReading, type CellStatus, type HierarchyCandidate, type NodePrompt, type ServedDashboard, type Tone } from "@/lib/api/types";
import { promptFieldLabel, tagLabel } from "@/lib/derivations";
import { fmtSampleTag } from "@/lib/format";
import { armKey, useDash, useWithdrawn } from "@/lib/run";
import { useOpen } from "../box";
import { Diff, level, type Row } from "../ui";

// Each example one mark: right filled, wrong hollow, not answered crossed, still out faint.
export function Marks({ samples, expected }: { samples: readonly { position: number; status: CellStatus }[]; expected: number | null }) {
  const count = (s: CellStatus) => samples.filter((x) => x.status === s).length;
  const said = (["HIT", "MISS", "ERR", "UNSC"] as const).flatMap((s) => (count(s) > 0 ? [`${count(s)} ${SAMPLE_STATUS_LABELS[s].toLowerCase()}`] : []));
  const out = expected === null ? 0 : Math.max(0, expected - samples.length);
  return (
    <span className="marks" role="img" aria-label={[...said, ...(out > 0 ? [`${out} still out`] : [])].join(", ")}>
      {samples.map((s) => (
        <i key={s.position} className={`is-${s.status.toLowerCase()}`} />
      ))}
      {Array.from({ length: out }, (_, i) => (
        <i key={`out${i}`} />
      ))}
    </span>
  );
}

export const usdCap = (dash: ServedDashboard): string | null => dash.caps.caps.find((c) => c.axis === "usd")?.lines.find((l) => l.key === "cap")?.label ?? null;

export const levelOf = (reading: ArmReading, metric: "fitness" | "composite") => reading.own?.[metric] ?? null;

export function verdictTone(reading: ArmReading): Tone {
  if (reading.end) return ARM_END_INFO[reading.end].tone;
  return reading.state === "measuring" ? "live" : reading.election.crown ? "success" : "quiet";
}

// A candidate's number, or `?` while a hand is changing the setup it rests on.
export function Level({ candidate }: { candidate: HierarchyCandidate }) {
  const metric = useDash().dash?.display_metric ?? "fitness";
  const withdrawn = useWithdrawn(candidate);
  return <>{withdrawn ? "?" : level(levelOf(candidate.facts.reading, metric))}</>;
}

export function useCandidateRow(): (c: HierarchyCandidate, on?: boolean) => Row {
  const open = useOpen();
  return (c, on) => {
    const { reading } = c.facts;
    return {
      key: c.address,
      lead: reading.arm.label,
      line: reading.role === "origin" ? "Your own prompt" : reading.changes_description || "No words for what it changed",
      sub: reading.role === "origin" ? null : tagLabel(c, "verdict"),
      fig: <Level candidate={c} />,
      tone: verdictTone(reading),
      on,
      onPress: () => open("candidate", armKey(reading.arm)),
    };
  };
}

// Every field of every step a candidate changed against another, each under its name.
export function PromptChange({ was, now, all = false }: { was: Record<string, NodePrompt> | null; now: Record<string, NodePrompt> | null; all?: boolean }) {
  const nodes = Object.entries(now ?? {});
  const parts = nodes.flatMap(([node, p]) => {
    const before = was?.[node];
    const names = [...new Set([...Object.keys(before?.fields ?? {}), ...Object.keys(p.fields)])];
    const fields = names.map((name) => ({ name, was: before?.fields[name] ?? "", now: p.fields[name] ?? "" }));
    const shots = { name: "shots", was: (before?.shots ?? []).join("\n"), now: p.shots.join("\n") };
    return [...fields, shots].filter((f) => (f.now !== "" || f.was !== "") && (all || was === null || f.was !== f.now)).map((f) => ({ ...f, node }));
  });
  if (parts.length === 0) return <p className="quiet">The words are the same.</p>;
  return (
    <>
      {parts.map((f) => (
        <div key={`${f.node}.${f.name}`} className="prompt">
          <h4>
            {promptFieldLabel(f.name)}
            {nodes.length > 1 ? ` of ${f.node}` : ""}
          </h4>
          <Diff was={was === null ? f.now : f.was} now={f.now} />
        </div>
      ))}
    </>
  );
}

// An example as a list shows it: what was asked, cut to its first lines by the page.
export const rowName = (position: number): string => fmtSampleTag(position);
