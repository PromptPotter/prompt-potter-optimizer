import { useState } from "react";
import { Button, EstimateText, Said } from "@/components/ui";
import { pinText, samePin } from "@/lib/address";
import type { Estimate, SubjectReading } from "@/lib/api/types";
import { paddedDomain, type PlotDomain } from "@/lib/derivations";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { readyData } from "@/lib/hooks/useRead";
import type { LeaderEvidence, RosterEntry } from "@/lib/hooks/useLeaderEvidence";
import { useWithdrawn } from "@/lib/state/lineage";
import { openPinned, pin } from "@/lib/state/workspace";
import { PairedLift } from "./PairedLift";
import { PinMask } from "./PinMask";

type Row = RosterEntry & { reading: SubjectReading | null; withdrawn: boolean; lead: string };

// Where a score lies and how far it may be off, all on one scale.
function Range({ estimate: e, domain, ink }: { estimate: Estimate | null; domain: PlotDomain | null; ink: string }) {
  if (!e || !domain) return null;
  const at = (v: number) => `${((v - domain[0]) / (domain[1] - domain[0])) * 100}%`;
  const lo = e.ci_lo ?? e.value;
  const hi = e.ci_hi ?? e.value;
  return (
    <span className="stand-range" title={e.band ?? undefined} style={{ color: ink }}>
      <i style={{ left: at(lo), right: `calc(100% - ${at(hi)})` }} />
      <b style={{ left: at(e.value) }} />
    </span>
  );
}

// The subjects Leader reads, in roster order: the origin, the point, then the pins, each in its ink,
// under its own mask, its lift over the origin read on the cells they share.
export function LeaderRoster({ leader }: { leader: LeaderEvidence }) {
  const evidence = readyData(leader.read);
  const withdrawn = useWithdrawn();
  const { byAddress } = useRegistry();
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
      lead: i === 0 && !r.pinned ? "the start" : i === 1 && !r.pinned ? "the picked one here" : "held",
    };
  });
  if (rows.length === 0) return null;
  const vsOrigin = (key: string | null) =>
    evidence?.metric.pairwise.find((p) => p.subject_a === originKey && p.subject_b === key)?.reading ?? null;
  const target = masking && (rows.find((r) => r.pinned && pinText(r.pin) === masking.pin) ?? null);
  if (masking !== null && !target) setMasking(null);
  const toggleMask = (text: string) => setMasking((m) => (m?.pin === text ? null : { pin: text, form: text }));
  const domain = paddedDomain(
    rows.flatMap(({ reading }) => {
      const e = reading?.estimate;
      return e ? [e.ci_lo ?? e.value, e.value, e.ci_hi ?? e.value] : [];
    }),
  );
  return (
    <section className="ev-roster" aria-label="Who stands where">
      <ol className="stands">
        {rows.map((r) => {
          const { reading } = r;
          const campaign = byAddress.get(r.pin.address.split("::")[0] ?? "")?.label;
          const name = r.pinned ? [campaign, reading?.kind === "candidate" && reading.label].filter(Boolean).join(" · ") || reading?.label || r.pin.address : (reading?.label ?? r.lead);
          const lift = r.withdrawn || r.subject === originKey ? null : vsOrigin(r.subject);
          return (
            <li key={pinText(r.pin)} className="stand" title={r.subject ?? pinText(r.pin)}>
              <span className="ev-swatch" style={{ background: r.ink }} aria-hidden="true" />
              {/* A held one opens as a window that stays on it. */}
              {r.pinned && reading ? (
                <button type="button" className="stand-name" onClick={() => openPinned(reading.kind === "candidate" ? "why" : "run", reading.address)}>{name}</button>
              ) : (
                <span className="stand-name">{name}</span>
              )}
              {/* `?` under a changed setup: nothing ran at the steer draft's edit. */}
              <strong className="stand-score">{r.withdrawn ? "?" : evidence === null ? "…" : (reading?.estimate?.point ?? "?")}</strong>
              <Range estimate={r.withdrawn ? null : (reading?.estimate ?? null)} domain={domain} ink={r.ink} />
              <span className="stand-sub">
                {r.lead}
                {r.pin.lens && " · under another scoring"}
                {r.pin.samples && ` · on ${r.pin.samples.length} of the examples`}
                {reading ? ` · ${reading.n_cells ?? "?"} answers graded` : evidence === null ? "" : " · not read"}
                {reading?.spend_to_round && ` · ${reading.spend_to_round.reading.split(" · ")[0]}`}
                {reading && ` · ${reading.cycle.rounds_scored} rounds`}
                {reading?.cached_samples ? ` · ${reading.cached_samples} answers reused` : ""}
              </span>
              {lift && <span className="stand-lift"><PairedLift reading={lift}>{({ estimate }) => <EstimateText estimate={estimate} />}</PairedLift> over the start</span>}
              <span className="stand-acts">
                {r.pinned && reading?.kind === "cycle" && (
                  <Button variant="ghost" aria-expanded={masking?.pin === pinText(r.pin)} onClick={() => toggleMask(pinText(r.pin))}>Score it otherwise</Button>
                )}
                <Button variant="ghost" aria-pressed={r.pinned} onClick={() => pin(r.pin)}>{r.pinned ? "Let go" : "Hold"}</Button>
              </span>
            </li>
          );
        })}
      </ol>
      {evidence?.comparability.roster_note && <p className="note-info">{evidence.comparability.roster_note}</p>}
      {rows.map((r) => r.refused && <Said key={pinText(r.pin)} tone="warn" label={`${r.pin.address}: ${r.refused}`} />)}
      {rows.map((r) =>
        r.reading && r.reading.comparable !== true && !evidence?.comparability.roster_note ? (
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
