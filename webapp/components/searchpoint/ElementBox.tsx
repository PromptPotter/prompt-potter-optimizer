import { useState, type CSSProperties } from "react";
import { TakeOut } from "@/components/act/TakeOut";
import { AuthorMark } from "@/components/setting/AuthorMark";
import { authorsOf, Changed } from "@/components/setting/Changed";
import { Button, HoverCard, IconHistory } from "@/components/ui";
import type { Change, Element, ElementText, RunElements } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { promptFieldLabel } from "@/lib/derivations";
import type { InkOf } from "@/lib/hooks/useLeaderEvidence";
import type { NewCandidate, Offer } from "@/lib/hooks/useNewCandidate";
import { AlwaysMark } from "./ElementChip";
import { Part, type PartProps } from "./Part";
import { Takeable, TakePress } from "./Takeable";
import s from "./elements.module.css";

// The run a candidate is read in, and the one it is.
export interface Drawn {
  run: RunElements | null;
  at: string;
  inkOf: InkOf;
  // Another campaign's, read beside the viewed run.
  foreign: boolean;
  // What its elements are taken into.
  next: NewCandidate | null;
}

// An element, or a setting, as one candidate has it: null texts where the run's read names it not yet.
export interface Row {
  id: string;
  node: string;
  key: string;
  element: Element | null;
  text: ElementText | null;
  change: Change | null;
}

const labelOf = ({ key, element, change }: Pick<Row, "key" | "element" | "change">): string =>
  (element?.kind ?? change?.kind) === "config" ? key.replaceAll("_", " ") : promptFieldLabel(key);

// The candidate at *address* as a reader names it.
export const nameIn = (run: RunElements | null, address: string): string =>
  run?.candidates[0]?.address === address ? "the start" : (run?.candidates.find((c) => c.address === address)?.label ?? "");

function offerOf({ run, inkOf, foreign, next }: Drawn, { node, key, kind }: Element, { text, came }: ElementText): Offer | null {
  const name = nameIn(run, came);
  return next && next.offer({ node, key, text, from: foreign ? `${name} of another campaign` : name, ink: inkOf(came) }, kind);
}

const counted = ({ lines }: Change, sign: "new" | "gone"): number => lines.filter((l) => l.sign === sign).length;

// One element in one line, *given* the line its field already has: a changed one says so in a word, and how behind it.
// Pressed, its text, or what is new in it marked; a setting's one value stands open. `alone` it stands in a box of its own.
export function ElementBox({ row, drawn, given, alone = false }: { row: Row; drawn: Drawn; given?: PartProps; alone?: boolean }) {
  const [past, setPast] = useState(false);
  const { element, text, change } = row;
  const label = labelOf(row);
  const last = text ?? (change && element?.texts.find((t) => t.came === drawn.at)) ?? null;
  const [author, ...others] = change ? authorsOf(change) : [];
  // Several sign their own lines.
  const by = others.length > 0 ? null : (author ?? last?.written);
  const came = last && nameIn(drawn.run, last.came);
  const isNew = change !== null && change.lines.every((l) => l.sign === "new");
  const word = last?.text === null ? "taken out" : isNew ? "new" : "changed";
  const offer = drawn.run && element && last ? offerOf(drawn, element, last) : null;
  return (
    <Part
      label={label}
      text={element?.kind === "prompt" ? last?.text : null}
      changed={change !== null}
      opens={alone || change?.kind === "config"}
      offer={offer}
      beside={
        <>
          {given?.beside ?? <span className="text-dim-xs ellipsis">{change?.kind === "config" ? "" : last?.text}</span>}
          {change && (
            <HoverCard
              className="text-dim-xs"
              content={`${counted(change, "new")} lines added, ${counted(change, "gone")} taken out.${came ? ` Its text came with ${came}.` : ""}`}
              focusable
            >
              {word}
            </HoverCard>
          )}
        </>
      }
      marks={
        <>
          {by && <AuthorMark by={by} />}
          {element?.kind === "prompt" && element.always && <AlwaysMark />}
          {element && element.texts.length > 0 && (
            <Button variant="ghost" title="Every text it had" aria-label={`Every text ${label} had`} aria-pressed={past} onClick={() => setPast((p) => !p)}>
              <IconHistory />
            </Button>
          )}
          {offer && <TakePress offer={offer} />}
          {!alone && <TakeOut box={{ kind: "element", of: row.id }} label={label} />}
        </>
      }
      under={past && element && <History key={drawn.at} element={element} drawn={drawn} />}
    >
      {change ? (
        <div className={cx(change.kind === "config" && s.text)}><Changed change={change} within /></div>
      ) : (
        (given?.children ?? (text && <p className={s.text}>{text.text}</p>))
      )}
    </Part>
  );
}

// Every text it had, a dot each in the order they came. The one pressed is read under them, and dragged or added it
// goes into the new candidate.
function History({ element, drawn }: { element: Element; drawn: Drawn }) {
  const [read, setRead] = useState<ElementText | null>(null);
  const { run, at, inkOf } = drawn;
  const mine = element.texts.find((t) => t.held.includes(at)) ?? null;
  const kept = (t: ElementText) => run?.candidates.find((c) => c.address === t.came)?.kept === true;
  const word = (t: ElementText) => (t === mine ? "this one" : t.text === null ? "taken out" : kept(t) ? "kept" : "not kept");
  // By where it came in: a read that lands anew holds the same texts.
  const shown = element.texts.find((t) => t.came === (read ?? mine)?.came) ?? null;
  const offer = shown && shown !== mine ? offerOf(drawn, element, shown) : null;
  return (
    <div className={s.past}>
      <ol className={s.line}>
        {element.texts.map((t) => (
          <li key={t.came}>
            <Takeable offer={offerOf(drawn, element, t)}>
              <button type="button" className={cx("quiet-btn", s.step)} aria-pressed={t === shown} onClick={() => setRead(t)}>
                <span className={cx(s.dot, kept(t) && s.full)} style={{ "--ink": inkOf(t.came) } as CSSProperties} aria-hidden="true" />
                {nameIn(run, t.came)}
                <span className="text-dim-xs">{word(t)}</span>
              </button>
            </Takeable>
          </li>
        ))}
      </ol>
      {shown && (
        <>
          {shown !== mine && shown.text !== null && <p className={s.text}>{shown.text}</p>}
          <div className={s.said}>
            {shown.written && <AuthorMark by={shown.written} expanded />}
            <span>{shown.text === null ? "No text from here on." : `In ${shown.held.map((a) => nameIn(run, a)).join(", ")}.`}</span>
            {offer && <TakePress offer={offer} />}
          </div>
        </>
      )}
    </div>
  );
}
