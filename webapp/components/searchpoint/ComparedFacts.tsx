import { Fragment, useState, type CSSProperties, type ReactNode } from "react";
import { PipelineHero } from "@/components/pipeline/PipelineHero";
import { PipelineSmall } from "@/components/pipeline/PipelineSmall";
import { Button, HoverCard, IconClose, IconLock, ReadState, Said, Term } from "@/components/ui";
import { pinText } from "@/lib/address";
import { factsRead } from "@/lib/api/campaign-reads";
import type { SubjectFact, SubjectFacts } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { candidateName, compareFacts, CROWN, figureOf, heldBy, testLift } from "@/lib/derivations";
import { PLACEHOLDER } from "@/lib/format";
import { useConnector } from "@/lib/hooks/useConnector";
import { useElements } from "@/lib/hooks/useElements";
import type { InkOf, RosterEntry } from "@/lib/hooks/useLeaderEvidence";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useDevice } from "@/lib/state/view-state";
import { useViewedCycle } from "@/lib/state/lineage";
import { letGo, pin, press, useChosen } from "@/lib/state/workspace";
import { nameIn } from "./ElementBox";
import { ElementStrip } from "./ElementChip";

type Compared = RosterEntry & { told: SubjectFacts | null };

// More shared settings than this, a pipeline of several steps', stand behind their count.
const OPEN_SETTINGS = 8;
// What the run's figures say of each prompt under its right answers: always these, also where two are alike.
const FIGURES = ["cost", "latency", "target_prompt_chars"];

const factOf = (told: SubjectFacts | null, key: string): SubjectFact | null => told?.facts.find((f) => f.key === key) ?? null;

// The roster by what is known of each, in any state one is in.
function useCompared(roster: readonly RosterEntry[]) {
  const asked = roster.flatMap((r) => r.subject ?? []);
  const read = useRead(asked.length > 0 ? factsRead(asked) : null);
  const answered = shownData(read)?.subjects;
  const unread = (
    <>
      <ReadState read={read} subject="the compared prompts" idle={null}>
        {({ subjects }) => subjects.map((s) => s.unread && <p key={s.key} className="note-lede"><Said tone="quiet" label={s.unread} /></p>)}
      </ReadState>
      {roster.map((r) => r.refused && <Said key={pinText(r.pin)} tone="warn" label={`${r.pin.address}: ${r.refused}`} />)}
    </>
  );
  return { compared: roster.map((r): Compared => ({ ...r, told: answered?.find((s) => s.key === r.subject) ?? null })), unread };
}

// The run in figures: from its start to its best, the gain beside them, then the chosen candidate and every pin.
export function LeadFigures({ roster, grip, children }: { roster: readonly RosterEntry[]; grip: ReactNode; children: ReactNode }) {
  const { compared, unread } = useCompared(roster);
  const { dash } = useViewedDashboard();
  const sub = figureOf(useViewedCycle(), "result")?.sub;
  // One step stands before the names; several, or the optimizer over it, take a line of their own.
  const several = shownData(useConnector())?.is_single_node === false;
  const steps = useDevice("optimizerOpen") || several;
  const head = { "data-head": grip ? "" : undefined, children: <>{grip}<PipelineHero small /></> };
  const [start, best] = compared.slice(0, 2).filter((r) => r.leads);
  // Read on the test set once both were asked it, else on training questions, which their mark says.
  const level = [start, best].every((r) => !r || factOf(r.told, "test")) ? "test" : "training";
  const gain = sub || !start || !best ? null : testLift(dash, start.pin.address, best.pin.address);
  // One mark for the line's every value.
  const levelOf = (r: Compared) => {
    const fact = factOf(r.told, level);
    return fact && best ? { ...fact, mark: "" } : fact;
  };
  const line = (key: string, label: ReactNode, of: (r: Compared) => ReactNode, beside?: ReactNode) => (
    <div key={key} className={cx("facts-line", `facts-${key}`)}>
      {label}
      {compared.map((r) => (
        <Fragment key={pinText(r.pin)}>
          {r === best && <dd className="facts-arrow" aria-hidden="true">→</dd>}
          <dd className={cx(r === start && best && "facts-from", !r.leads && "facts-more")}>{of(r)}</dd>
          {r === best && <dd className="facts-gain">{beside}</dd>}
        </Fragment>
      ))}
    </div>
  );
  return (
    <section data-tall="" aria-label="The run in figures" className="figures">
      {compared.length > 0 && <dl className="facts" style={{ "--compared": compared.length + (best ? 2 : 0) } as CSSProperties}>
        {steps && <dd className="facts-over" {...head} />}
        {line("heads", steps ? <dt /> : <dt {...head} />, (r) => <Head subject={r} />)}
        {line(
          "level",
          <dt className="text-caps-xs">{dash?.level_label ?? "Score"}</dt>,
          (r) =>
            r.told && level === "test" && !factOf(r.told, level) ? (
              <span className="text-dim-xs">not tested</span>
            ) : (
              <Value fact={levelOf(r)} band={factOf(r.told, `${level}_band`)} />
            ),
          gain ? <strong>{gain}</strong> : (sub ?? factOf(best?.told ?? null, level)?.mark),
        )}
        {FIGURES.map((key) => {
          const fact = compared.map((r) => factOf(r.told, key)).find((f) => f !== null);
          return fact && line(key, <Label fact={fact} />, (r) => <Value fact={factOf(r.told, key)} />);
        })}
      </dl>}
      {children}
      {unread}
    </section>
  );
}

// The whole comparison, a column each of the roster: what they share is said once, over what differs. `under` the run's
// figures, which draw the pipeline, it waits behind its title.
export function ComparedFacts({ roster, inkOf, under = false }: { roster: readonly RosterEntry[]; inkOf: InkOf; under?: boolean | undefined }) {
  const [whole, setWhole] = useState(false);
  const { compared, unread } = useCompared(roster);
  const columns = compared.flatMap((r) => r.told ?? []);
  const runs = useElements([...new Set(columns.flatMap((s) => s.cycle ?? []))].sort());
  if (compared.length === 0) return null;

  const { same, differs } = compareFacts(compared.map((r) => r.told));
  const drawn = ({ elements }: SubjectFact, of: SubjectFacts | null): ReactNode => {
    const run = runs.get(of?.cycle ?? "") ?? null;
    // A refused candidate is none of the run's, so its elements are counted, never drawn.
    if (!elements || !of || !run?.candidates.some((c) => c.address === of.address)) return null;
    const held = heldBy(run, of.address).filter(({ element }) => element.node === elements.step && element.kind !== "config");
    return <ElementStrip held={held} at={of.address} inkOf={inkOf} nameOf={(address) => nameIn(run, address)} />;
  };
  const settings = same.filter((line) => line.fact.open !== null).length;
  const behind = under && columns.length > 1;
  const folded = !whole && !behind && settings > OPEN_SETTINGS;
  const said = `The same for ${columns.length === 2 ? "both" : `all ${columns.length}`}`;
  // The start and the best stay where the others scroll past them.
  const lead = (i: number) => cx(compared[i]!.leads && i < 2 && `facts-lead-${i}`);
  const heads = (
    <div className="facts-line">
      <dt className="text-title-xs text-caps-xs">{columns.length > 1 && "Differs"}</dt>
      {compared.map((r, i) => (
        <dd key={pinText(r.pin)} className={lead(i)}>
          <span className="ev-swatch" style={{ background: r.ink }} aria-hidden="true" />
          <Head subject={r} />
        </dd>
      ))}
    </div>
  );
  return (
    <section className="stack-6 facts-box" aria-label="What is compared">
      <dl className="facts" style={{ "--compared": compared.length } as CSSProperties}>
        {columns.length > 1 ? (
          <dt className="text-title-xs text-caps-xs facts-over">
            {behind ? (
              <button type="button" className="quiet-btn" aria-expanded={whole} onClick={() => setWhole(!whole)}>
                {whole ? "▾" : "▸"} {said}
              </button>
            ) : (
              said
            )}
          </dt>
        ) : (
          heads
        )}
        {same
          .filter(({ fact }) => (behind ? whole : !folded || fact.open === null) && !(under && fact.key === "pipeline"))
          .map(({ fact }) => (
            <div key={fact.key} className="facts-line">
              <Label fact={fact} />
              <dd className="facts-shared">{fact.key === "pipeline" ? <PipelineSmall /> : (drawn(fact, columns[0]!) ?? <Value fact={fact} />)}</dd>
            </div>
          ))}
        {folded && (
          <dd className="facts-shared">
            <button type="button" className="quiet-btn text-dim-sm" onClick={() => setWhole(true)}>
              and {settings} settings
            </button>
          </dd>
        )}
        {columns.length > 1 && heads}
        {columns.length > 1 &&
          differs.map(({ fact, held }) => (
            <div key={fact.key} className="facts-line">
              <Label fact={fact} />
              {held.map((own, i) => (
                <dd key={pinText(compared[i]!.pin)} className={lead(i)}>
                  {(own && drawn(own, compared[i]!.told)) ?? <Value fact={own} from={i > 0 ? held[0] : null} />}
                </dd>
              ))}
            </div>
          ))}
      </dl>
      {unread}
    </section>
  );
}

// A column's name: pressed, that candidate opens.
function Head({ subject: { pin: held, told, ...r } }: { subject: Compared }) {
  const best = useViewedDashboard().dash?.selected?.address;
  const chosen = useChosen();
  const address = told?.cycle ? told.address : held.address;
  const on = chosen?.kind === "candidate" && chosen.of === address;
  const name = candidateName({ address, label: r.label ?? told?.label ?? held.address });
  return (
    <span className="facts-head">
      <button
        type="button"
        className="quiet-btn ellipsis"
        title={name}
        aria-label={`Read ${name}`}
        aria-pressed={on}
        disabled={r.pinned && !told?.cycle}
        onClick={() => press({ kind: "candidate", of: address })}
      >
        {name}
        {address === best && ` ${CROWN}`}
      </button>
      {held.samples && <span className="text-dim-xs">on {held.samples.length} picked</span>}
      {(r.pinned || (on && !r.leads)) && (
        <Button variant="ghost" title="Take it out" aria-label={`Take ${name} out`} onClick={() => (r.pinned ? pin(held) : letGo())}>
          <IconClose size={12} />
        </Button>
      )}
    </span>
  );
}

const Label = ({ fact }: { fact: SubjectFact }) => <dt className="text-caps-xs">{fact.hint ? <Term content={fact.hint}>{fact.label}</Term> : fact.label}</dt>;

// A figure less of which is better is inked against the one it is asked `from`; a level says its range on its hover.
function Value({ fact, from = null, band = null }: { fact: SubjectFact | null; from?: SubjectFact | null | undefined; band?: SubjectFact | null }) {
  if (fact === null) return PLACEHOLDER;
  const moved = fact.value === null || from === null || from.value === null ? 0 : fact.value - from.value;
  const text = <span className={cx(moved < 0 && "is-lower", moved > 0 && "is-higher")}>{fact.text}</span>;
  return (
    <>
      {band ? <Term content={`${fact.label}, range ${band.text}. ${band.hint}`}>{text}</Term> : text}
      {fact.mark && <span className="text-dim-xs">{fact.mark}</span>}
      {fact.open === false && (
        <HoverCard content="Locked: the optimizer does not change it." focusable>
          <IconLock />
        </HoverCard>
      )}
    </>
  );
}
