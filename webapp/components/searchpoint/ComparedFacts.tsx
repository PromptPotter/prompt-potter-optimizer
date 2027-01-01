import { useState, type CSSProperties, type ReactNode } from "react";
import { PipelineSmall } from "@/components/pipeline/PipelineSmall";
import { HoverCard, IconLock, ReadState, Said, Term } from "@/components/ui";
import { pinText, samePin } from "@/lib/address";
import type { SubjectFact, SubjectReading } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { compareFacts, type FactLine } from "@/lib/derivations";
import { PLACEHOLDER } from "@/lib/format";
import type { LeaderEvidence, RosterEntry } from "@/lib/hooks/useLeaderEvidence";
import { readyData } from "@/lib/hooks/useRead";
import { pin } from "@/lib/state/workspace";
import { EvidenceSaid } from "./EvidenceSaid";
import { PinMask } from "./PinMask";

type Compared = RosterEntry & { reading: SubjectReading | null; start: boolean };

// More shared settings than this, a pipeline of several steps', stand behind their count.
const OPEN_SETTINGS = 8;

// THE comparison Leader opens with: the start, the searchpoint and every pin, a column each under its own mask. What
// they share is said once, over what differs. `onRead` opens a pin's Document in Leader's one detail.
export function ComparedFacts({ leader, onRead }: { leader: LeaderEvidence; onRead: (subject: string) => void }) {
  const evidence = readyData(leader.read);
  // The pin the mask form edits, by its own text (re-masked, `pin` moves with it), and the form's
  // key, fixed while it stays open so an applied mask never remounts what is being typed.
  const [masking, setMasking] = useState<{ pin: string; form: string } | null>(null);
  const [whole, setWhole] = useState(false);
  const compared: Compared[] = leader.roster.map((r, i) => ({
    ...r,
    reading: evidence?.subjects.find((s) => s.key === r.subject) ?? null,
    start: i === 0 && leader.origin !== null,
  }));
  const start = compared[0]?.start === true;
  const target = masking && (compared.find((r) => r.pinned && pinText(r.pin) === masking.pin) ?? null);
  if (masking !== null && !target) setMasking(null);
  const toggleMask = (text: string) => setMasking((m) => (m?.pin === text ? null : { pin: text, form: text }));
  if (compared.length === 0) return null;

  const { same, differs } = compareFacts(compared.map((r) => r.reading));
  const read = compared.filter((r) => r.reading !== null).length;
  const settings = same.filter((line) => line.fact.open !== null).length;
  const folded = !whole && settings > OPEN_SETTINGS;
  const heads = (
    <div className="facts-line">
      <h3 className="text-caps-xs text-title-xs">{read > 1 && "Differs"}</h3>
      {compared.map((r, i) => (
        <span key={pinText(r.pin)} className="facts-head">
          {start && i === 1 && <Arrow />}
          <Head subject={r} masking={masking?.pin === pinText(r.pin)} onRead={onRead} onMask={toggleMask} />
        </span>
      ))}
    </div>
  );
  return (
    <section className="stack-6 facts-box" aria-label="What Leader reads">
      <div className="facts" style={{ "--compared": compared.length } as CSSProperties}>
        {read > 1 ? (
          <h3 className="text-caps-xs text-title-xs">The same for {read === 2 ? "both" : `all ${read}`}</h3>
        ) : (
          heads
        )}
        <dl>
          {same
            .filter((line) => !folded || line.fact.open === null)
            .map((line) => (
              <Line key={line.fact.key} line={line}>
                <dd className="facts-shared">
                  {line.fact.key === "pipeline" ? <PipelineSmall /> : <Value fact={line.fact} />}
                </dd>
              </Line>
            ))}
        </dl>
        {folded && (
          <button type="button" className="quiet-btn text-dim-sm facts-shared" onClick={() => setWhole(true)}>
            and {settings} settings
          </button>
        )}
        {read > 1 && (
          <>
            <hr />
            {heads}
            <dl>
              {differs.map((line) => (
                <Line key={line.fact.key} line={line}>
                  {line.held.map((fact, i) => (
                    <dd key={pinText(compared[i]!.pin)} className={cx(start && i === 0 && "text-dim")}>
                      {start && i === 1 && <Arrow />}
                      <Value fact={fact} from={start && i > 0 ? line.held[0] : null} />
                    </dd>
                  ))}
                </Line>
              ))}
            </dl>
          </>
        )}
      </div>
      <ReadState read={leader.read} subject="the compared prompts" idle={null}>
        {(held) => <EvidenceSaid evidence={held} keys={(k) => k === "unread" || k.startsWith("level:")} />}
      </ReadState>
      {compared.map((r) => r.refused && <Said key={pinText(r.pin)} tone="warn" label={`${r.pin.address}: ${r.refused}`} />)}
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

const Arrow = () => (
  <span className="facts-arrow" aria-hidden="true">
    →
  </span>
);

function Head({
  subject: { pin: held, ...r },
  masking,
  onRead,
  onMask,
}: {
  subject: Compared;
  masking: boolean;
  onRead: (subject: string) => void;
  onMask: (pin: string) => void;
}) {
  const { reading } = r;
  const name = r.start ? "Start" : (reading?.label ?? r.label ?? held.address);
  const notes = [held.lens && "masked", held.samples && `${held.samples.length} samples`, !reading && "not read"]
    .filter(Boolean)
    .join(" · ");
  return (
    <>
      <span className="ev-swatch" style={{ background: r.ink }} aria-hidden="true" />
      {r.pinned && reading ? (
        <button type="button" className="quiet-btn ellipsis" aria-label={`Read ${name}`} onClick={() => onRead(reading.key)}>
          {name}
        </button>
      ) : (
        <span className="ellipsis" title={r.subject ?? pinText(held)}>
          {name}
        </span>
      )}
      {notes && <span className="text-dim-xs">{notes}</span>}
      {r.pinned && reading?.kind === "cycle" && (
        <button type="button" className="quiet-btn text-dim-xs" aria-expanded={masking} onClick={() => onMask(pinText(held))}>
          mask
        </button>
      )}
      <button type="button" className="quiet-btn text-dim-xs" aria-pressed={r.pinned} onClick={() => pin(held)}>
        {r.pinned ? "unpin" : "pin"}
      </button>
    </>
  );
}

function Line({ line: { fact }, children }: { line: FactLine; children: ReactNode }) {
  return (
    <div className="facts-line">
      <dt className="text-caps-xs">{fact.hint ? <Term content={fact.hint}>{fact.label}</Term> : fact.label}</dt>
      {children}
    </div>
  );
}

// A figure less of which is better is inked against the start's.
function Value({ fact, from = null }: { fact: SubjectFact | null; from?: SubjectFact | null | undefined }) {
  if (fact === null) return PLACEHOLDER;
  const moved = fact.value === null || from === null || from.value === null ? 0 : fact.value - from.value;
  return (
    <>
      <span className={cx(moved < 0 && "is-lower", moved > 0 && "is-higher")}>{fact.text}</span>
      {fact.open === false && (
        <HoverCard content="Locked: the optimizer does not change it." focusable>
          <IconLock />
        </HoverCard>
      )}
    </>
  );
}
