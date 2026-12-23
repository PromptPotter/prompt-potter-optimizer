import { useState } from "react";
import { SegmentedControl } from "@/components/ui";
import { armsBuiltBy, promptFieldLabel } from "@/lib/derivations";
import type { L1Edit, L1GenerateOutput, L1Variant, ServedArm } from "@/lib/api/types";
import { fmtSampleTag, fmtValue } from "@/lib/format";

function shotLoci(v: L1Variant): Record<string, unknown> {
  const out: Record<string, unknown> = {};
  for (const [node, ids] of Object.entries(v.shots)) out[`${node}.shots`] = ids;
  return out;
}

function Edits({ edits }: { edits: L1Edit[] }) {
  if (edits.length === 0) return null;
  return (
    <div className="l1v-block">
      <span className="l1v-block-head">Prompt edits</span>
      <dl className="l1v-fields">
        {edits.map((e, i) => (
          <div key={i} className="l1v-field">
            <dt>
              {locusLabel(e.at)} · {e.op}
            </dt>
            <dd>
              {e.anchor ? <blockquote className="l1v-cite">{e.anchor}</blockquote> : null}
              {e.text ? <pre>{e.text}</pre> : null}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

function locusLabel(key: string): string {
  const dot = key.lastIndexOf(".");
  return dot < 0 ? promptFieldLabel(key) : `${key.slice(0, dot)} · ${promptFieldLabel(key.slice(dot + 1))}`;
}

function Overrides({ title, map }: { title: string; map: Record<string, unknown> | null | undefined }) {
  const entries = Object.entries(map ?? {}).filter(([, v]) => {
    if (v == null || v === "") return false;
    if (typeof v === "object") return Object.keys(v).length > 0;
    return true;
  });
  if (entries.length === 0) return null;
  return (
    <div className="l1v-block">
      <span className="l1v-block-head">{title}</span>
      <dl className="l1v-fields">
        {entries.map(([k, v]) => (
          <div key={k} className="l1v-field">
            <dt>{locusLabel(k)}</dt>
            <dd>
              <pre>{fmtValue(v, { pretty: true })}</pre>
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

// The arm(s) one reply item became, by served label; a refused one says why. `null`: not filed for this round.
function ArmsOf({ built, item }: { built: { arm: ServedArm; item: string }[] | null; item: string }) {
  if (built === null) return <span className="l1v-count">arm not filed for this round</span>;
  const became = built.filter((b) => b.item === item).map((b) => b.arm);
  if (became.length === 0) return <span className="l1v-count">no arm</span>;
  return (
    <>
      {became.map((arm) => (
        <span key={arm.reading.arm.key} className="l1v-count">
          {arm.reading.arm.label}
          {arm.validation_failures.map((f, i) => (
            <code key={i} className="l1v-panel">
              {f.reason}
            </code>
          ))}
        </span>
      ))}
    </>
  );
}

export function L1Variants({
  said,
  offered,
  arms,
  callId,
}: {
  said: L1GenerateOutput;
  offered: string[];
  arms: ServedArm[];
  callId: string;
}) {
  const { variants } = said;
  const [pick, setPick] = useState("0");
  // A pick past a shrunk list reads its last variant, the one the control shows lit.
  const idx = Math.min(Number(pick), variants.length - 1);
  const shown = variants[idx];
  if (!shown) return null;

  const built = armsBuiltBy(arms, callId);
  const item = `variants.${idx}`;
  // The panel is the joined arm's fact, never matched to the variant by its quote.
  const arm = built?.find((b) => b.item === item)?.arm;
  const panel = arm?.evidence_grounding?.field;
  const citation = shown.evidence_grounding?.citation;
  const citedRow = shown.evidence_grounding?.row;
  // A path the call did not offer is not "none": nothing is drawn for it.
  const asked = new Set(offered);

  return (
    <section className="l1-variants" aria-label="Generated candidates">
      <div className="l1v-head">
        <span className="l1v-title">Candidates</span>
        <SegmentedControl
          options={variants.map((_, i) => ({
            value: String(i),
            label: `${i + 1} of ${variants.length}`,
            hint: `Variant ${i + 1} of ${variants.length} the reply wrote`,
          }))}
          value={String(idx)}
          onChange={setPick}
          ariaLabel="Which generated candidate to show"
        />
        <span className="l1v-count">
          {variants.length} this round
        </span>
        <ArmsOf built={built} item={item} />
      </div>

      {shown.mechanism && <p className="l1v-lede">{shown.mechanism}</p>}

      {citation && (
        <div className="l1v-block">
          <span className="l1v-block-head">
            Cites
            {citedRow != null && <code className="l1v-panel">{fmtSampleTag(citedRow)}</code>}
            {panel && <code className="l1v-panel">{panel}</code>}
            {arm && !panel && <span className="l1v-panel">in no panel</span>}
          </span>
          <blockquote className="l1v-cite">{citation}</blockquote>
        </div>
      )}

      {shown.targets_rows.length > 0 && (
        <div className="l1v-block">
          <span className="l1v-block-head">Targets rows</span>
          <p className="l1v-targets">{shown.targets_rows.map((id) => fmtSampleTag(id)).join(" ")}</p>
        </div>
      )}

      <Edits edits={shown.edits} />
      {asked.has("variants.shots") && <Overrides title="Shot changes" map={shotLoci(shown)} />}
      {asked.has("variants.pipeline_overlay") && <Overrides title="Param changes" map={shown.pipeline_overlay} />}
      {asked.has("recombinations") && said.recombinations.length > 0 && (
        <div className="l1v-block">
          <span className="l1v-block-head">Recombinations</span>
          <dl className="l1v-fields">
            {said.recombinations.map((r, i) => (
              <div key={i} className="l1v-field">
                <dt>
                  {r.main} ← {r.donor}: {r.from_donor.map(locusLabel).join(", ")}{" "}
                  <ArmsOf built={built} item={`recombinations.${i}`} />
                </dt>
                <dd>{r.changes_description}</dd>
              </div>
            ))}
          </dl>
        </div>
      )}
    </section>
  );
}
