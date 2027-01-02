import { useState } from "react";
import { ForkPress } from "@/components/act/ForkPress";
import { TakeOut } from "@/components/act/TakeOut";
import { ChangeList } from "@/components/setting/Changed";
import { Button, IconClose, IconPutBack, Toolbar, ToolbarSpacer } from "@/components/ui";
import { cx } from "@/lib/cx";
import { elementId, nodesOf, promptFieldLabel, textChange } from "@/lib/derivations";
import { useLeaderRoster } from "@/lib/hooks/useLeaderEvidence";
import { useNewCandidate, type NewCandidate as Next, type NewElement } from "@/lib/hooks/useNewCandidate";
import { useSteps } from "@/lib/hooks/useSteps";
import { putBack, startOver, take, useDragged } from "@/lib/state/new-candidate";
import { AlwaysMark, ElementChip } from "./ElementChip";
import { nameIn } from "./ElementBox";
import { TakePress } from "./Takeable";
import s from "./elements.module.css";

// The candidate a person puts together, where elements are dropped: at the foot of the one being read, or in a box of its
// own (`alone`). Nothing runs from here: it lands as the steered fork of the best, whose draft opens with these texts.
export function NewCandidate({ alone = false }: { alone?: boolean }) {
  const next = useNewCandidate();
  const dragged = useDragged();
  if (next === null) return null;
  const { best, taken } = next;
  return (
    <section className={cx(s.tray, dragged && s.waits, "stack-6")} data-new-candidate="" aria-label="New candidate">
      <Toolbar>
        {!alone && <strong>New candidate</strong>}
        <span className="text-dim-sm" role="status">
          {taken.length === 0 ? "drag elements in here, or press their plus" : `${best.label} with ${taken.length} of its elements changed`}
        </span>
        <ToolbarSpacer />
        {!alone && <TakeOut box={{ kind: "new", of: "" }} label="the new candidate" />}
      </Toolbar>
      <Held next={next} />
    </section>
  );
}

function Held({ next }: { next: Next }) {
  const { best, cycle, held, run, taken } = next;
  const { inkOf } = useLeaderRoster();
  const [read, setRead] = useState<string | null>(null);
  const steps = nodesOf(held);
  const { nameOf } = useSteps("target");
  const shown = held.find((e) => elementId(e) === read) ?? null;
  // Each step's texts whole, as a start holds them.
  const fieldsOf = (node: string) =>
    Object.fromEntries(
      held.flatMap((e) => {
        const text = e.taken ? e.taken.text : e.was;
        return e.node === node && text !== null ? [[e.key, text]] : [];
      }),
    );
  return (
    <div className="stack-6">
      {steps.map((node) => (
        <div key={node} className={s.chips}>
          {steps.length > 1 && <span className="text-dim-sm">{nameOf(node)}</span>}
          {held
            .filter((e) => e.node === node)
            .map((e) => {
              const id = elementId(e);
              const gone = e.taken?.text === null;
              return (
                <ElementChip
                  key={id}
                  label={promptFieldLabel(e.key)}
                  ink={e.taken ? (gone ? null : e.taken.ink) : e.came && inkOf(e.came)}
                  note={e.taken ? (gone ? "left out" : e.taken.from) : undefined}
                  gone={gone}
                  open={id === read}
                  onPress={() => setRead(id === read ? null : id)}
                >
                  <ChipPress element={e} next={next} />
                </ElementChip>
              );
            })}
        </div>
      ))}
      {shown?.taken ? (
        <ChangeList changes={[textChange(elementId(shown), shown.was ?? "", shown.taken.text ?? "")]} />
      ) : (
        shown && <p className={s.text}>{shown.was}</p>
      )}
      {run.blocks.length > 0 && <Blocks next={next} />}
      {taken.length > 0 && (
        <div className={s.chips}>
          <ForkPress
            ask={{
              address: cycle,
              round: best.round,
              candidate_id: best.key,
              start: { origin_prompts: Object.fromEntries(nodesOf(taken).map((node) => [node, { fields: fieldsOf(node) }])) },
            }}
            hint="Opens it as a draft: read it over, change a setting, see what it costs, then Start it. Nothing runs before that."
          >
            Steer &amp; fork
          </ForkPress>
          <Button variant="ghost" onClick={() => startOver(cycle)}>
            Start over
          </Button>
        </div>
      )}
    </div>
  );
}

// The one thing a chip there does: back to the best's text, or out, which no element every prompt has can be.
function ChipPress({ element: e, next: { best, cycle, run } }: { element: NewElement; next: Next }) {
  const label = promptFieldLabel(e.key);
  if (e.taken) {
    const back = e.was === null && !e.always ? `Take ${label} out again` : `Put back what ${best.label} has as ${label}`;
    return (
      <Button variant="ghost" title={back} aria-label={back} onClick={() => putBack(cycle, elementId(e))}>
        <IconPutBack />
      </Button>
    );
  }
  if (e.always) return <AlwaysMark />;
  const out = () => take(cycle, { node: e.node, key: e.key, text: null, from: nameIn(run, e.came ?? ""), ink: "" });
  return (
    <Button variant="ghost" title={`Leave ${label} out`} aria-label={`Leave ${label} out`} onClick={out}>
      <IconClose />
    </Button>
  );
}

// The prompt blocks the run was given to draw from, each for the first step that has its element.
function Blocks({ next: { held, offer, run } }: { next: Next }) {
  const offers = run.blocks.flatMap(({ id, text, source }) => {
    const key = id.slice(0, id.indexOf("."));
    const node = held.find((e) => e.key === key)?.node;
    return node === undefined ? [] : [{ id, offer: offer({ node, key, text, from: source, ink: "var(--color-text-secondary)" }, "prompt") }];
  });
  const [read, setRead] = useState<string | null>(null);
  return (
    <details className="fold">
      <summary className="text-dim-sm">{`${offers.length} prompt blocks of the run`}</summary>
      <div className={s.chips}>
        {offers.map(({ id, offer }) => (
          <ElementChip key={id} label={promptFieldLabel(offer.one.key)} ink={offer.one.ink} note={offer.one.from} offer={offer} open={id === read} onPress={() => setRead(id === read ? null : id)}>
            <TakePress offer={offer} />
          </ElementChip>
        ))}
      </div>
      {offers.filter(({ id }) => id === read).map(({ id, offer }) => <p key={id} className={s.text}>{offer.one.text}</p>)}
    </details>
  );
}
