import { Fragment } from "react";
import { grown, type Grown } from "@/lib/text";
import { useAddress } from "@/lib/nav";
import { cx } from "@/lib/cx";
import { value, words } from "@/lib/format";
import { Fold } from "./Line";
import { useOpen } from "./Sheet";

/** A step of the line a text grew along: the version that wrote it, and the text as it stood then. */
export interface Step {
  /** The version's sheet key (`r4/<key>`); null for a text nobody's version wrote. */
  version: string | null;
  label: string;
  text: string;
}

function Cuts({ cut, steps }: { cut: Grown["cut"]; steps: readonly Step[] }) {
  if (cut.length === 0) return null;
  return (
    <Fold title={`${cut.length === 1 ? "One sentence was" : `${cut.length} sentences were`} taken out`}>
      {cut.map((c, i) => (
        <p key={i}>
          <del>{c.text.trim()}</del> <span className="quiet">by {steps[c.gone]?.label ?? "a later version"}</span>
        </p>
      ))}
    </Fold>
  );
}

/** The one text with marks: what stood from the start is quiet, what was added is in ink and opens the version that
 *  added it, what was taken out folds. */
export function Text({ steps, only }: { steps: readonly Step[]; only?: number }) {
  const { now, cut } = grown(steps.map((s) => s.text));
  const open = useOpen();
  const shown = useAddress().sheets.flatMap((s) => (s.id === "version" ? [s.key] : []));
  const changed = now.some((p) => p.since > 0);
  return (
    <>
      <p className={cx("prose", !changed && "whole")}>
        {now.map((p, i) => {
          const step = steps[p.since];
          const mark = p.since > 0 && (only === undefined || only === p.since) ? step : undefined;
          if (!mark) return <Fragment key={i}>{p.text}</Fragment>;
          const words = p.text.trimEnd();
          return (
            <Fragment key={i}>
              {mark.version === null ? (
                <ins>{words}</ins>
              ) : (
                <a
                  className={cx("added", shown.includes(mark.version) && "on")}
                  {...open("version", mark.version)}
                  aria-label={`${words} Added by ${mark.label}`}
                >
                  {words}
                </a>
              )}
              {p.text.slice(words.length)}
            </Fragment>
          );
        })}
      </p>
      <Cuts cut={cut} steps={steps} />
    </>
  );
}

/** A text nobody marked: an answer, a reply, a file. */
export function Plain({ text, mono }: { text: string; mono?: boolean }) {
  return <pre className={cx("plain", mono === true && "mono")}>{text}</pre>;
}

function parsed(v: unknown): unknown {
  if (typeof v !== "string" || !/^\s*[[{]/.test(v)) return v;
  try {
    return JSON.parse(v);
  } catch (e) {
    if (e instanceof SyntaxError) return v;
    throw e;
  }
}

/** A value of any shape, read as names and words and never as brackets: a model's shaped answer, what a step was handed. */
export function Data({ of }: { of: unknown }) {
  const v = parsed(of);
  if (v === null || typeof v !== "object") return <Plain text={value(v)} />;
  if (Array.isArray(v) && v.every((item: unknown) => typeof item !== "object" || item === null)) return <Plain text={v.map(value).join(", ")} />;
  if (Array.isArray(v))
    return (
      <ol className="data">
        {v.map((item: unknown, i) => (
          <li key={i}>
            <Data of={item} />
          </li>
        ))}
      </ol>
    );
  return (
    <dl className="data">
      {Object.entries(v).map(([k, item]) => (
        <div key={k}>
          <dt>{words(k)}</dt>
          <dd>
            <Data of={item} />
          </dd>
        </div>
      ))}
    </dl>
  );
}
