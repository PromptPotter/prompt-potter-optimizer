import { useState, type ReactNode } from "react";
import { THETA_CAVEAT_INFO, type AbilityReading, type Evidence } from "@/lib/api/types";
import {
  Button,
  DataTable,
  Details,
  Empty,
  EstimateText,
  FailureLine,
  Pane,
  ReadState,
  SegmentedControl,
  Said,
  Toolbar,
  type Column,
} from "@/components/ui";
import { measured } from "@/components/measurements/columns";
import { cx } from "@/lib/cx";
import { readPaired } from "@/lib/derivations";
import { fmtCompact, fmtLogits, PLACEHOLDER } from "@/lib/format";
import { useLeaderEvidence } from "@/lib/hooks/useLeaderEvidence";
import type { EvidenceAsk } from "@/lib/hooks/useEvidence";
import type { ReadFailure } from "@/lib/read-cache";
import { Coverage, EvidenceCharts, type EvidenceView, type InkOf } from "./EvidenceCharts";
import { EvidenceSaid } from "./EvidenceSaid";
import { FactorGrid } from "./FactorGrid";
import { HeadToHeadVerdict } from "./HeadToHeadVerdict";
import { isCustomMetric, MetricExpression, MetricPicker } from "./MetricPicker";
import { PairwisePanel } from "./PairwisePanel";

const VIEWS: readonly { value: EvidenceView; label: string; hint: string }[] = [
  { value: "grouped", label: "Grouped", hint: "One bar per subject, side by side at each question" },
  { value: "lines", label: "Lines", hint: "One line per subject across the questions" },
  { value: "merged", label: "Merged", hint: "Questions merged: one estimate per subject, with its 95% interval" },
];

// The ask the part's controls steer, and how its charts stand.
interface EvidenceControls {
  ask: EvidenceAsk;
  onAsk: (patch: Partial<EvidenceAsk>) => void;
  view: EvidenceView;
  onView: (view: EvidenceView) => void;
}

function Section({ title, actions, children }: { title: string; actions?: ReactNode; children: ReactNode }) {
  return (
    <section className="stack-6" aria-label={title}>
      <Toolbar>
        <h3 className="ev-title">{title}</h3>
        {actions}
      </Toolbar>
      {children}
    </section>
  );
}

const FIRST_ASK: EvidenceAsk = {};

// What the table's roster can settle, every number and word the server's: its read, asked further here.
export function EvidencePane() {
  const [ask, setAsk] = useState<EvidenceAsk>(FIRST_ASK);
  const [view, setView] = useState<EvidenceView>("grouped");
  const { read, roster, invalid } = useLeaderEvidence(ask);
  // A new roster drops what the last one asked for: a metric another campaign lacks refuses the read.
  // By address, so a pin re-masked in place keeps the ask.
  const rosterKey = roster.map((r) => r.pin.address).join("~");
  const [seen, setSeen] = useState(rosterKey);
  if (rosterKey !== seen) {
    setSeen(rosterKey);
    setAsk(FIRST_ASK);
  }
  const inks = new Map(roster.map((r) => [r.subject, r.ink]));
  const inkOf: InkOf = (key) => inks.get(key) ?? "var(--color-text-secondary)";
  const controls = { ask, onAsk: (patch: Partial<EvidenceAsk>) => setAsk((a) => ({ ...a, ...patch })), view, onView: setView };
  return (
    <Pane>
      <ReadState read={read} subject="the evidence for these subjects" idle={<Empty>Nothing to read: no start and no pin.</Empty>}>
        {(evidence) => <Read evidence={evidence} invalid={invalid} inkOf={inkOf} controls={controls} />}
      </ReadState>
    </Pane>
  );
}

function Read({ evidence, invalid, inkOf, controls }: { evidence: Evidence; invalid: ReadFailure | null; inkOf: InkOf; controls: EvidenceControls }) {
  const { ask, onAsk, view, onView } = controls;
  const metric = ask.metric ?? "";
  const readable = evidence.subjects_read > 0;
  const hasBranch = evidence.branch_subjects > 0;
  return (
    <div className="ev-detail">
      <EvidenceSaid evidence={evidence} keys={(k) => k === "regraded"} />
      {evidence.head_to_head && (
        <Section title="Head-to-head">
          <HeadToHeadVerdict h2h={evidence.head_to_head} evaluatorId={evidence.evaluator_id} />
        </Section>
      )}
      <Section
        title="Levels"
        actions={
          <>
            <MetricPicker reading={evidence.metric} metric={metric} onMetric={(m) => onAsk({ metric: m })} />
            <SegmentedControl options={VIEWS} value={view} onChange={onView} ariaLabel="Chart form" />
          </>
        }
      >
        {isCustomMetric(metric) ? (
          <MetricExpression reading={evidence.metric} metric={metric} invalid={invalid} onMetric={(m) => onAsk({ metric: m })} />
        ) : (
          <FailureLine failure={invalid} />
        )}
        <EvidenceSaid evidence={evidence} keys={(k) => k === "unread"} />
        {readable ? (
          <>
            <EvidenceSaid evidence={evidence} keys={(k) => k === "levels"} />
            <EvidenceCharts evidence={evidence} view={view} inkOf={inkOf} />
            <Coverage evidence={evidence} />
            <p className="note-lede">
              {evidence.metric.spec.label} — {evidence.metric.spec.description} Graded by <code>{evidence.evaluator_id}</code>.
            </p>
            <EvidenceSaid evidence={evidence} keys={(k) => k === "coverage" || k === "unreadable"} />
            {evidence.metric.spec.higher_is_better === null && (
              <p className="note-info">
                A composed metric has no direction the server can name — whether higher is better here is yours to know.
              </p>
            )}
          </>
        ) : (
          <>
            <Empty>
              No subject here can be read as <strong>{evidence.metric.spec.label}</strong>. {evidence.metric.spec.description}
            </Empty>
            <EvidenceSaid evidence={evidence} keys={(k) => k === "unreadable"} />
          </>
        )}
      </Section>
      {readable && (
        <>
          {evidence.subjects.some((s) => s.scenario) && (
            <Section title="What the scoring mask changed">
              {evidence.subjects.flatMap((s) =>
                s.scenario ? [<Said key={s.key} tone={s.scenario.tone} label={`${s.label} ${s.scenario.label}`} />] : [],
              )}
            </Section>
          )}
          {evidence.subjects.some((s) => s.ability) && (
            <Section title="Ability (θ)">
              <AbilityTable evidence={evidence} />
            </Section>
          )}
          <Section title="Pairwise">
            <PairwisePanel evidence={evidence} />
          </Section>
          <Section title="What this selection can settle">
            <Readings evidence={evidence} />
          </Section>
          <Section title="Factor grid">
            <FactorGrid evidence={evidence} grid={ask.grid ?? ""} onGrid={(grid) => onAsk({ grid })} />
          </Section>
          <Section
            title="Branches behind these subjects"
            actions={hasBranch && !ask.winner_chain && <Button onClick={() => onAsk({ winner_chain: true })}>Show winner chains</Button>}
          >
            {!hasBranch ? (
              <p className="note-lede">Every subject here is a campaign, which is its start — nothing precedes it.</p>
            ) : !ask.winner_chain ? (
              <p className="note-lede">
                Not fetched. A winner chain opens every round file its branch kept a candidate in, which is why it waits for a press.
              </p>
            ) : (
              <EvidenceSaid evidence={evidence} keys={(k) => k === "chains"} />
            )}
          </Section>
        </>
      )}
      <Section title="Measured edits" actions={!ask.ranking && <Button onClick={() => onAsk({ ranking: true })}>Compute ranking</Button>}>
        <Ranking evidence={evidence} />
      </Section>
    </div>
  );
}

function Readings({ evidence }: { evidence: Evidence }) {
  const v = evidence.variance;
  return (
    <>
      <EvidenceSaid evidence={evidence} keys={(k) => k.startsWith("replicate:")} />
      {!v ? (
        <Empty>
          The variance split needs two subjects sharing two questions. Subjects on different datasets never share one,
          which is why a mixed selection stops here.
        </Empty>
      ) : (
        <>
          <dl className="l4-readings">
            <div>
              <dt>question effect</dt>
              <dd>{v.cell_effect_sd_text}</dd>
            </div>
            <div>
              <dt>subject effect</dt>
              <dd className={cx(v.subject_sd_below_noise && "text-dim")}>{v.subject_effect_sd_text}</dd>
            </div>
            <div>
              <dt>residual</dt>
              <dd>{v.residual_sd_text}</dd>
            </div>
          </dl>
          <EvidenceSaid evidence={evidence} keys={(k) => k === "variance"} />
        </>
      )}
      <EvidenceSaid evidence={evidence} keys={(k) => k === "power" || k === "order_confound"} />
    </>
  );
}

type Subject = Evidence["subjects"][number];
type Ability = NonNullable<Subject["ability"]>;
type AbilityRow = { key: string; label: string; ability: Ability };

// One row per subject with a θ or the absence of one, in served order; a withheld or unread θ reads its caveat, never a
// level, and an unread one sits on no ruler.
const ABILITY_COLUMNS: readonly Column<AbilityRow>[] = [
  { id: "subject", label: "Subject", width: "minmax(10ch, 2fr)", cell: (r) => r.label },
  {
    id: "theta",
    label: "θ",
    width: "minmax(12ch, 2fr)",
    wide: true,
    cell: ({ ability: a }) => ("level" in a && a.level ? <EstimateText estimate={a.level} /> : <Caveat ability={a} />),
  },
  { id: "cells", label: "Questions", width: "12ch", align: "end", cell: ({ ability: a }) => fmtCompact(a.cells) },
  { id: "model", label: "Model", width: "6ch", cell: ({ ability: a }) => ("ruler" in a ? (a.calibration_model ?? PLACEHOLDER) : PLACEHOLDER) },
  {
    id: "caveat",
    label: "Caveat",
    width: "minmax(10ch, 2fr)",
    wide: true,
    // A withheld θ says its caveat in place of the level, so it is not said twice.
    cell: ({ ability: a }) => ("level" in a && a.level ? <Caveat ability={a} /> : PLACEHOLDER),
  },
  { id: "ruler", label: "Ruler", width: "minmax(24ch, 3fr)", wide: true, cell: ({ ability: a }) => ("ruler" in a ? <RulerFacts ability={a} /> : PLACEHOLDER) },
];

function Caveat({ ability: a }: { ability: Ability }) {
  if (a.caveat === null) return PLACEHOLDER;
  const info = THETA_CAVEAT_INFO[a.caveat];
  return <Said tone={info.tone} label={info.label} detail={info.detail} />;
}

function RulerFacts({ ability: a }: { ability: AbilityReading }) {
  const { ruler } = a;
  return (
    <Details
      summary={`ruler ${ruler.id} v${ruler.version}`}
      facts={[
        { key: "part", label: <>part</>, value: ruler.scope.part },
        { key: "dataset", label: <>dataset</>, value: ruler.scope.dataset },
        { key: "own", label: <>own campaign</>, value: ruler.own?.campaign ?? PLACEHOLDER },
        { key: "since", label: <>since</>, value: ruler.own ? fmtCompact(ruler.own.since) : PLACEHOLDER },
        {
          key: "excluded",
          label: <>excluded</>,
          value: ruler.excluded.length ? `${fmtCompact(ruler.excluded.length)}: ${ruler.excluded.join(", ")}` : fmtCompact(0),
        },
        { key: "ruler_span", label: <>ruler span</>, value: a.ruler_span === null ? PLACEHOLDER : fmtLogits(a.ruler_span) },
        { key: "round_span", label: <>round span</>, value: a.round_span === null ? PLACEHOLDER : fmtLogits(a.round_span) },
        { key: "unlinked", label: <>unlinked</>, value: fmtCompact(a.unlinked) },
        { key: "pinned_share", label: <>pinned share</>, value: a.pinned_share_text ?? PLACEHOLDER },
      ]}
    />
  );
}

function AbilityTable({ evidence }: { evidence: Evidence }) {
  const rows = evidence.subjects.flatMap((s) => (s.ability ? [{ key: s.key, label: s.label, ability: s.ability }] : []));
  return <DataTable ariaLabel="Each subject's θ on its ruler" columns={ABILITY_COLUMNS} rows={rows} getRowId={(r) => r.key} />;
}

type RankedEdit = Evidence["edits"][number];

function Ranking({ evidence }: { evidence: Evidence }) {
  if (!evidence.ranking_computed) {
    return (
      <p className="note-lede">
        Not computed. It walks every round file of every subject — the widest read here, which is why it waits for a
        press. It ranks each candidate against its own campaign&rsquo;s start, so only campaign subjects feed it.
      </p>
    );
  }
  if (evidence.edits.length === 0) {
    return (
      <Empty>
        No scored edits here. One needs its campaign&rsquo;s start plus a candidate measured on questions the start also
        answered.
      </Empty>
    );
  }
  return (
    <>
      <DataTable
        ariaLabel="Edits ranked over their start"
        columns={rankColumns(evidence.metric.spec.label)}
        rows={evidence.edits}
        // Keyed on both halves: two campaigns can share one `sp_hash`.
        getRowId={(row) => `${row.campaign_id}/${row.sp_hash}`}
      />
      <p className="note-lede">
        An interval spanning zero is the ordinary outcome on a small panel — the ranking orders these, it does not
        endorse them. To settle one, deepen it with <code>verify</code> rather than repeating it.
      </p>
    </>
  );
}

function rankColumns(label: string): Column<RankedEdit>[] {
  return [
    measured("rank", (row) => row.rank),
    measured("candidate", (row) => ({ label: `${row.sp_hash} ${row.label} · ${row.campaign_label}`, title: `${row.label} · ${row.campaign_id}` })),
    measured("lift", (row) => ({ reading: row.reading, reference: null }), `${label} over its start · 95% CI`),
    measured("cells", (row) => {
      const pair = readPaired(row.reading);
      return pair.read ? pair.cells : null;
    }),
    { id: "seen", label: "seen", width: "6ch", align: "end", cell: (row) => <span className="l4-num">{row.provenance.length}</span> },
  ];
}
