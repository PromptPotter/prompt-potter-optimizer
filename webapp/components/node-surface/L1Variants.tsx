import { useState } from "react";
import { ChangeList } from "@/components/setting/Changed";
import { SegmentedControl } from "@/components/ui";
import { armsBuiltBy, promptFieldLabel } from "@/lib/derivations";
import type { L1GenerateOutput, L1Variant, ServedArm } from "@/lib/api/types";
import { fmtSampleTag, fmtValue } from "@/lib/format";

function locusLabel(key: string): string {
  const dot = key.lastIndexOf(".");
  return dot < 0 ? promptFieldLabel(key) : `${key.slice(0, dot)} · ${promptFieldLabel(key.slice(dot + 1))}`;
}

// What an item asks for, in its own words. A path the call did not offer is not "none": nothing is drawn for it.
function Asked({ item, offered }: { item: L1Variant; offered: Set<string> }) {
  const shots = offered.has("variants.shots") ? Object.entries(item.shots).map(([node, ids]) => [`${node}.shots`, ids] as const) : [];
  const params = offered.has("variants.pipeline_overlay") ? Object.entries(item.pipeline_overlay) : [];
  const rows = [
    ...item.edits.map((e) => ({ asks: `${locusLabel(e.at)} · ${e.op}`, cites: e.anchor, text: e.text })),
    ...[...shots, ...params]
      .filter(([, v]) => Object.keys(v).length > 0)
      .map(([at, v]) => ({ asks: locusLabel(at), cites: null, text: fmtValue(v, { pretty: true }) })),
  ];
  return (
    <dl className="opt-detail-fields l1v-fields">
      {rows.map(({ asks, cites, text }, i) => (
        <div key={i} className="opt-detail-field">
          <dt>{asks}</dt>
          <dd>
            {cites ? <blockquote className="l1v-cite">{cites}</blockquote> : null}
            {text ? <pre>{text}</pre> : null}
          </dd>
        </div>
      ))}
    </dl>
  );
}

// The arm(s) one reply item became, by served label; a refused one says why.
function ArmsOf({ built, item }: { built: { arm: ServedArm; item: string }[]; item: string }) {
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
  const arm = built.find((b) => b.item === item)?.arm;
  const panel = arm?.evidence_grounding?.field;
  // An item no arm was built of, or one refused, keeps its own words.
  const made = arm?.validation_failures.length === 0 ? arm.changed_from[0] : null;
  const citation = shown.evidence_grounding?.citation;
  const citedRow = shown.evidence_grounding?.row;
  const asked = new Set(offered);

  return (
    <section className="l1-variants" aria-label="Generated candidates">
      <div className="l1v-head">
        <span className="l1v-block-head">Candidates</span>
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
        <div className="stack-4">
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
        <div className="stack-4">
          <span className="l1v-block-head">Targets rows</span>
          <p className="text-dim-sm">{shown.targets_rows.map((id) => fmtSampleTag(id)).join(" ")}</p>
        </div>
      )}

      {made?.changes ? <ChangeList changes={made.changes} written={made.written} /> : <Asked item={shown} offered={asked} />}
      {asked.has("recombinations") && said.recombinations.length > 0 && (
        <div className="stack-4">
          <span className="l1v-block-head">Recombinations</span>
          <dl className="opt-detail-fields l1v-fields">
            {said.recombinations.map((r, i) => (
              <div key={i} className="opt-detail-field">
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
