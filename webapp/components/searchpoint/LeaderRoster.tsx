import { useState } from "react";
import { Button, DataTable, Said, type Column } from "@/components/ui";
import { measured } from "@/components/measurements/columns";
import { pinText, samePin } from "@/lib/address";
import { SUBJECT_KIND_LABELS, type SubjectReading } from "@/lib/api/types";
import { PLACEHOLDER } from "@/lib/format";
import { readyData } from "@/lib/hooks/useRead";
import type { LeaderEvidence, RosterEntry } from "@/lib/hooks/useLeaderEvidence";
import { useWithdrawn } from "@/lib/state/lineage";
import { pin } from "@/lib/state/workspace";
import { PinMask } from "./PinMask";

type Row = RosterEntry & { reading: SubjectReading | null; withdrawn: boolean; lead: string };

// The subjects Leader reads, in roster order: the origin, the point, then the pins, each in its ink,
// under its own mask, its lift over the origin read on the cells they share.
// `onRead` opens a pin's Document in Leader's one detail.
export function LeaderRoster({ leader, onRead }: { leader: LeaderEvidence; onRead: (subject: string) => void }) {
  const evidence = readyData(leader.read);
  const withdrawn = useWithdrawn();
  // The pin the mask form edits, by its own text (re-masked, `pin` moves with it), and the form's
  // key, fixed while it stays open so an applied mask never remounts what is being typed.
  const [masking, setMasking] = useState<{ pin: string; form: string } | null>(null);
  const originKey = leader.roster[0]?.subject ?? null;
  const rows: Row[] = leader.roster.map((r, i) => {
    const reading = evidence?.subjects.find((s) => s.key === r.subject) ?? null;
    return {
      ...r,
      reading,
      withdrawn: reading !== null && withdrawn.has(reading.address),
      lead: i === 0 && !r.pinned ? "origin" : i === 1 && !r.pinned ? "this searchpoint" : "pinned",
    };
  });
  if (rows.length === 0) return null;
  const vsOrigin = (key: string | null) =>
    evidence?.metric.pairwise.find((p) => p.subject_a === originKey && p.subject_b === key)?.reading ?? null;
  const target = masking && (rows.find((r) => r.pinned && pinText(r.pin) === masking.pin) ?? null);
  if (masking !== null && !target) setMasking(null);
  const toggleMask = (text: string) => setMasking((m) => (m?.pin === text ? null : { pin: text, form: text }));
  const columns: Column<Row>[] = [
    {
      id: "subject",
      label: "Subject",
      width: "minmax(14ch, 2fr)",
      wrap: true,
      cell: ({ reading, ...r }) => (
        <span title={r.subject ?? pinText(r.pin)}>
          <span className="ev-swatch" style={{ background: r.ink }} aria-hidden="true" />{" "}
          {/* A pin's label opens its Document in Leader's one detail. */}
          {r.pinned && reading ? (
            <Button variant="ghost" className="ev-subject" aria-label={`Read ${reading.label}`} onClick={() => onRead(reading.key)}>
              {reading.label}
            </Button>
          ) : (
            <span className="ev-subject">{reading?.label ?? r.label ?? r.pin.address}</span>
          )}{" "}
          <span className="text-dim">
            {reading ? SUBJECT_KIND_LABELS[reading.kind] : "not read"} · {r.lead}
            {r.pin.lens ? " · masked" : ""}
            {r.pin.samples ? ` · ${r.pin.samples.length} samples` : ""}
          </span>
        </span>
      ),
    },
    // `?` under a changed setup: nothing ran at the steer draft's edit.
    measured("fitness", (r) => ({ estimate: r.withdrawn ? null : (r.reading?.estimate ?? null) }), evidence?.metric.spec.label ?? PLACEHOLDER),
    measured("lift", (r) => ({ reading: r.withdrawn || r.subject === originKey ? null : vsOrigin(r.subject), reference: null }), "Lift over origin"),
    measured("cells", (r) => (r.withdrawn ? null : (r.reading?.n_cells ?? null)), "All cells held"),
    // Its own cycle's facts: what that branch billed up to the round it reads at, how many rounds
    // it scored, and how many of its cells replayed an archived answer.
    { id: "spent", label: "Spent to its round", width: "minmax(10ch, auto)", align: "end", cell: (r) => r.reading?.spend_to_round?.reading ?? PLACEHOLDER },
    { id: "rounds", label: "Rounds", width: "7ch", align: "end", cell: (r) => r.reading?.cycle.rounds_scored ?? PLACEHOLDER },
    { id: "replayed", label: "Replayed cells", width: "9ch", align: "end", cell: (r) => r.reading?.cached_samples ?? PLACEHOLDER },
    {
      id: "pin",
      label: "",
      width: "minmax(12ch, auto)",
      cell: (r) => (
        <>
          {r.pinned && r.reading?.kind === "cycle" && (
            <Button variant="ghost" aria-expanded={masking?.pin === pinText(r.pin)} onClick={() => toggleMask(pinText(r.pin))}>
              mask
            </Button>
          )}
          <Button variant="ghost" aria-pressed={r.pinned} onClick={() => pin(r.pin)}>
            {r.pinned ? "unpin" : "pin"}
          </Button>
        </>
      ),
    },
  ];
  return (
    <section className="stack-6" aria-label="What Leader reads">
      <DataTable ariaLabel="What Leader reads" columns={columns} rows={rows} getRowId={(r) => pinText(r.pin)} maxHeight="40vh" />
      {evidence?.comparability.roster_note && <p className="note-info">{evidence.comparability.roster_note}</p>}
      {rows.map((r) => r.refused && <Said key={pinText(r.pin)} tone="warn" label={`${r.pin.address}: ${r.refused}`} />)}
      {rows.map((r) =>
        r.reading?.comparable_note && !evidence?.comparability.roster_note ? (
          <Said key={pinText(r.pin)} tone="warn" label={`${r.reading.label}: ${r.reading.comparable_note}`} />
        ) : null,
      )}
      {rows.some((r) => r.withdrawn) && (
        <Said tone="warn" label="A steer draft changed a setting at or above a subject here, and nothing ran under it: its numbers read ? until the fork measures it." />
      )}
      {masking && target && (
        <PinMask
          // Keyed: unkeyed, the next pin opens holding this one's local draft.
          key={masking.form}
          pin={target.pin}
          label={target.reading?.label ?? target.pin.address}
          invalid={leader.invalid}
          onApply={(mask) => {
            const next = { ...target.pin, ...mask };
            if (samePin(next, target.pin)) return;
            pin(next, target.pin);
            setMasking({ ...masking, pin: pinText(next) });
          }}
          onClose={() => setMasking(null)}
        />
      )}
    </section>
  );
}
