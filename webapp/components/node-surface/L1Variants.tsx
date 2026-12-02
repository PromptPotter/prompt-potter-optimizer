import { useState } from "react";
import { SegmentedControl } from "@/components/ui";
import { promptFieldLabel } from "@/lib/derivations";
import type { ServedArm } from "@/lib/api/types";
import { fmtSampleTag, fmtValue } from "@/lib/format";

// One edit on a prompt field of the parent: `anchor` a verbatim span of its text.
interface Edit {
  at?: string;
  op?: string;
  anchor?: string;
  text?: string;
}

// The LLM's output as the audit twin banked it, not a served model: read defensively.
interface Variant {
  evidence_grounding?: { row?: number | null; citation?: string } | null;
  mechanism?: string | null;
  targets_rows?: number[] | null;
  edits?: Edit[] | null;
  pipeline_overlay?: Record<string, unknown> | null;
  // Per prompt node: its shots as demo-pool ids.
  shots?: Record<string, unknown> | null;
}

function shotLoci(v: Variant): Record<string, unknown> {
  const out: Record<string, unknown> = {};
  for (const [node, ids] of Object.entries(v.shots ?? {})) out[`${node}.shots`] = ids;
  return out;
}

function Edits({ edits }: { edits: Edit[] }) {
  if (edits.length === 0) return null;
  return (
    <div className="l1v-block">
      <span className="l1v-block-head">Prompt edits</span>
      <dl className="l1v-fields">
        {edits.map((e, i) => (
          <div key={i} className="l1v-field">
            <dt>
              {e.at ? locusLabel(e.at) : "?"} · {e.op ?? "?"}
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

export function variantsOf(response: unknown): Variant[] | null {
  if (!response || typeof response !== "object") return null;
  const v = (response as Record<string, unknown>).variants;
  return Array.isArray(v) ? (v as Variant[]) : null;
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

export function L1Variants({ variants, arms }: { variants: Variant[]; arms: ServedArm[] }) {
  // Index is the key: a variant's POSITION mints its candidate label (`C{round}.{idx}`).
  const [pick, setPick] = useState("0");
  // A pick past a shrunk list reads its last variant, the one the control shows lit.
  const idx = Math.min(Number(pick), variants.length - 1);
  const shown = variants[idx];
  if (!shown) return null;

  const citation = shown.evidence_grounding?.citation;
  const citedRow = shown.evidence_grounding?.row;
  // The panel is the quote's: every arm of the round quoting it was held by the same one.
  const held = citation
    ? arms.find((a) => a.evidence_grounding?.citation === citation.trim())
    : undefined;
  const panel = held?.evidence_grounding?.field;

  return (
    <section className="l1-variants" aria-label="Generated candidates">
      <div className="l1v-head">
        <span className="l1v-title">Candidates</span>
        <SegmentedControl
          options={variants.map((_, i) => ({
            value: String(i),
            label: `.${i + 1}`,
            hint: `Candidate ${i + 1} of ${variants.length}`,
          }))}
          value={String(idx)}
          onChange={setPick}
          ariaLabel="Which generated candidate to show"
        />
        <span className="l1v-count">
          {variants.length} this round
        </span>
      </div>

      {shown.mechanism && <p className="l1v-lede">{shown.mechanism}</p>}

      {citation && (
        <div className="l1v-block">
          <span className="l1v-block-head">
            Grounded in{panel && <code className="l1v-panel">{panel}</code>}
            {citedRow != null && <code className="l1v-panel">{fmtSampleTag(citedRow)}</code>}
          </span>
          <blockquote className="l1v-cite">{citation}</blockquote>
        </div>
      )}

      {shown.targets_rows && shown.targets_rows.length > 0 && (
        <div className="l1v-block">
          <span className="l1v-block-head">Targets rows</span>
          <p className="l1v-targets">{shown.targets_rows.map((id) => fmtSampleTag(id)).join(" ")}</p>
        </div>
      )}

      <Edits edits={shown.edits ?? []} />
      <Overrides title="Shot changes" map={shotLoci(shown)} />
      <Overrides title="Param changes" map={shown.pipeline_overlay} />
    </section>
  );
}
