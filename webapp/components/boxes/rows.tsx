// The examples: every one with a mark for each candidate that answered it, one opened, and one answer opened through
// every step it took.

import { useState } from "react";
import { cellRead } from "@/lib/api/reads";
import { HARD_SAMPLE_ORDER_LABELS, HEATMAP_SCOPE_LABELS, HIT_SPREAD_LABELS, SAMPLE_STATUS_LABELS, type CellRow, type CellSpan, type CellsResponse, type CellStatus, type HardSampleOrder, type HardSamplesScope, type SampleWalk, type Tone } from "@/lib/api/types";
import { fmtValue, unitCount } from "@/lib/format";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { armKey, parseArm, useCells, useDash, useTree } from "@/lib/run";
import { look, usePlace } from "@/lib/thread";
import { useOpen, type BoxDef, type BoxProps } from "../box";
import { Act, Copy, Diff, Field, Fig, Figs, Fold, List, Quiet, Reading, Say } from "../ui";
import { ASKS } from "./asks";
import { words } from "./knobs";
import { Tree } from "./nodes";
import { rowName } from "./shared";

const TONES: Record<CellStatus, Tone> = { HIT: "success", MISS: "danger", ERR: "warn", UNSC: "quiet" };
const cut = (text: string, at = 220): string => (text.length > at ? `${text.slice(0, at)}…` : text);

const spreadLine = (c: CellsResponse): string =>
  [c.always_hit > 0 && `${c.always_hit} always right`, c.partly_hit > 0 && `${c.partly_hit} sometimes`, c.never_hit > 0 && `${c.never_hit} never`].filter(Boolean).join(", ");

function RowsLine({ k }: BoxProps) {
  const arm = parseArm(k);
  const cells = shownData(useCells(arm ? { arm: arm.arm, round: arm.round } : {}));
  if (cells === null) return <>…</>;
  if (arm === null) return <>{spreadLine(cells) || "No answer is in yet"}</>;
  const right = cells.cells.filter((c) => c.status === "HIT").length;
  return (
    <>
      {right} of {unitCount(cells.cells.length, "answer")} right
    </>
  );
}

const STATUSES: readonly CellStatus[] = ["MISS", "HIT", "ERR", "UNSC"];
const labelled = <K extends string>(of: Record<K, string>) => (Object.entries(of) as [K, string][]).map(([value, label]) => ({ value, label }));

function RowsBody({ k }: BoxProps) {
  const only = parseArm(k);
  const [status, setStatus] = useState<CellStatus | null>(null);
  const [scope, setScope] = useState<HardSamplesScope>("cycle");
  const [order, setOrder] = useState<HardSampleOrder | null>(null);
  const [all, setAll] = useState(false);
  const read = useCells({ arm: only?.arm, round: only?.round, status: status ?? undefined, scope, order });
  const { dash } = useDash();
  return (
    <>
      {dash?.walk && dash.live && only === null ? <Walk walk={dash.walk} /> : null}
      <div className="acts" role="group" aria-label="Which answers">
        {STATUSES.map((s) => (
          <button key={s} type="button" className="act" aria-pressed={status === s} onClick={() => setStatus(status === s ? null : s)}>
            {SAMPLE_STATUS_LABELS[s]}
          </button>
        ))}
      </div>
      <Reading read={read} what="the answers">
        {(cells) => (cells === null ? <Quiet>No answer is in yet.</Quiet> : only ? <Answers cells={cells} /> : <Examples cells={cells} all={all} />)}
      </Reading>
      {only ? null : (
        <Fold name="Arrange them">
          <Field name="Order" kind="choice" value={order ?? ""} choices={labelled(HARD_SAMPLE_ORDER_LABELS)} onCommit={(o) => setOrder(o as HardSampleOrder)} />
          <Field name="Answers of" kind="choice" value={scope} choices={labelled(HEATMAP_SCOPE_LABELS)} onCommit={(s) => setScope(s as HardSamplesScope)} />
          <Field name="Show those nobody answered yet" kind="tick" value={String(all)} onCommit={(v) => setAll(v === "true")} />
          <Rounds />
        </Fold>
      )}
    </>
  );
}

// What was asked, what is being asked, what comes next.
function Walk({ walk }: { walk: SampleWalk }) {
  const cells = shownData(useCells({}));
  const open = useOpen();
  const from = Math.max(0, walk.cursor - 1);
  const word = { measured: "answered", just_measured: "just answered", now: "being asked", next: "next", queued: "waiting" } as const;
  return (
    <List
      name="In the order they are asked"
      rows={walk.ids.slice(from, from + 4).map((id, i) => {
        const place = walk.places[from + i];
        return {
          key: String(id),
          tone: place === "now" ? ("live" as const) : ("quiet" as const),
          lead: rowName(id),
          line: cut(cells?.samples.find((s) => s.position === id)?.query ?? "", 90),
          sub: place ? word[place] : null,
          onPress: () => open("row", String(id)),
        };
      })}
    />
  );
}

// One line an example, one mark a candidate, the first at the left: down a column stands one candidate's answers.
function Examples({ cells, all }: { cells: CellsResponse; all: boolean }) {
  const open = useOpen();
  const by = new Map<number, CellRow[]>();
  for (const c of cells.cells) by.set(c.position, [...(by.get(c.position) ?? []), c]);
  const shown = cells.samples.filter((s) => all || by.has(s.position));
  return (
    <>
      {cells.ungraded_measurements > 0 ? <Quiet>{unitCount(cells.ungraded_measurements, "answer")} could not be graded.</Quiet> : null}
      {cells.candidates.length > 1 && shown.length > 0 ? (
        <Quiet>
          One mark for each of {cells.candidates.length} candidates, the first at the left. Filled is right, hollow is wrong, faint was not asked.
        </Quiet>
      ) : null}
      <List
        name="Examples"
        head={10}
        empty="No answer like that."
        rows={shown.map((s) => {
          const own = by.get(s.position) ?? [];
          return {
            key: s.sample_key,
            lead: rowName(s.position),
            line: cut(s.query, 110),
            sub: (
              <span className="marks" role="img" aria-label={HIT_SPREAD_LABELS[s.hit_spread]}>
                {cells.candidates.map((c) => {
                  const cell = own.find((x) => x.candidate === c.key);
                  return <i key={c.key} className={cell ? `is-${cell.status.toLowerCase()}` : undefined} />;
                })}
              </span>
            ),
            fig: s.mean_fitness_text ?? "?",
            onPress: () => open("row", String(s.position)),
          };
        })}
      />
    </>
  );
}

function Answers({ cells }: { cells: CellsResponse }) {
  const open = useOpen();
  return (
    <List
      name="Its answers"
      head={10}
      empty="No answer like that."
      rows={cells.cells.map((c) => {
        const s = cells.samples.find((x) => x.position === c.position);
        return { key: c.answer, tone: TONES[c.status], lead: rowName(c.position), line: cut(s?.query ?? "", 110), sub: `said ${cut(c.predicted, 80) || "nothing"}; right is ${s?.ground_truth ?? "not on file"}`, onPress: () => open("cell", c.answer) };
      })}
    />
  );
}

// Which examples each round asked, and what came and went.
function Rounds() {
  const { dash } = useDash();
  const { samples } = usePlace();
  const rounds = dash?.rounds.filter((r) => r.selection.length > 0) ?? [];
  if (rounds.length === 0) return null;
  return (
    <>
      <h4>What each round asked</h4>
      <List
        name="Rounds"
        rows={rounds.map((r) => {
          const fresh = r.selection_movement.filter((m) => m === "new").length;
          return { key: String(r.round), line: r.round === 0 ? "Start" : `Round ${r.round}`, sub: `${unitCount(r.selection.length, "example")}${fresh > 0 ? `, ${fresh} for the first time` : ""}. Read every number on these alone.`, on: samples?.join() === r.selection.join(), onPress: () => look({ samples: r.selection }) };
        })}
      />
    </>
  );
}

export const rows: BoxDef = { Ask: ({ k }) => <>{parseArm(k) ? <ArmAsk k={k} /> : ASKS.rows.ask}</>, Line: RowsLine, Body: RowsBody };
function ArmAsk({ k }: BoxProps) {
  const label = useTree().candidates.find((c) => armKey(c.facts.reading.arm) === k)?.facts.reading.arm.label;
  return <>What did {label ?? "it"} answer?</>;
}

const at = (k: string | null): number => Number(k);

function RowLine({ k }: BoxProps) {
  const s = shownData(useCells({}))?.samples.find((x) => x.position === at(k));
  return <>{s ? `${HIT_SPREAD_LABELS[s.hit_spread]}: ${cut(s.query, 80)}` : "…"}</>;
}

function RowBody({ k }: BoxProps) {
  const read = useCells({});
  const open = useOpen();
  return (
    <Reading read={read} what="this example">
      {(cells) => {
        const i = cells?.samples.findIndex((x) => x.position === at(k)) ?? -1;
        const s = cells?.samples[i];
        if (!cells || !s) return <Quiet>This data holds no such example.</Quiet>;
        const own = cells.cells.filter((c) => c.position === s.position);
        const step = (to: number) => {
          const next = cells.samples[i + to];
          return next ? <Act label={to < 0 ? "The one before" : "The next one"} onPress={() => open("row", String(next.position))} /> : null;
        };
        return (
          <>
            <p className="text">{s.query}</p>
            <Figs>
              <Fig name="Right answer" value={s.ground_truth ?? "not on file"} />
              <Fig name="Got right" value={s.mean_fitness_text ?? "?"} note={HIT_SPREAD_LABELS[s.hit_spread]} />
            </Figs>
            <h3>What each candidate said</h3>
            <List
              name="Answers"
              head={12}
              empty="Nobody was asked this one yet."
              rows={own.map((c) => ({ key: c.answer, tone: TONES[c.status], lead: cells.candidates.find((x) => x.key === c.candidate)?.label, line: cut(c.predicted, 120) || "nothing", fig: c.fitness_text ?? "?", onPress: () => open("cell", c.answer) }))}
            />
            <div className="acts">
              {step(-1)}
              {step(1)}
            </div>
          </>
        );
      }}
    </Reading>
  );
}
export const row: BoxDef = { Ask: ({ k }) => <>How did example {rowName(at(k))} go?</>, Line: RowLine, Body: RowBody };

function useCell(k: string | null) {
  const cells = shownData(useCells({}));
  const known = cells?.cells.find((c) => c.answer === k) ?? null;
  const read = useRead(k === null || cells === null ? null : cellRead(k, cells.graded_at));
  return { cells, known, read, who: cells?.candidates.find((c) => c.key === known?.candidate) ?? null };
}
function CellAsk({ k }: BoxProps) {
  const { known, who } = useCell(k);
  return <>{known ? `What did ${who?.label ?? "it"} say to ${rowName(known.position)}?` : ASKS.cell.ask}</>;
}
function CellLine({ k }: BoxProps) {
  const cell = shownData(useCell(k).read);
  return <>{cell ? `${SAMPLE_STATUS_LABELS[cell.status]}: ${cut(cell.predicted, 80) || "nothing"}` : "…"}</>;
}

function CellBody({ k }: BoxProps) {
  const { read, known, cells, who } = useCell(k);
  const open = useOpen();
  const own = cells?.cells.filter((c) => c.candidate === known?.candidate) ?? [];
  const i = own.findIndex((c) => c.answer === k);
  return (
    <Reading read={read} what="this answer">
      {(cell) => (
        <>
          <Say said={{ tone: TONES[cell.status], label: SAMPLE_STATUS_LABELS[cell.status], sub: cell.error ?? cell.ungraded }} />
          <h4>Asked</h4>
          <p className="text">{cell.query}</p>
          <h4>{cell.status === "HIT" ? "Said, and it is right" : "Right is, against what it said"}</h4>
          <Diff was={cell.status === "HIT" ? cell.predicted : cell.ground_truth_text} now={cell.predicted || "Nothing"} />
          <h3>On its way through</h3>
          {cell.spans.map((s, n) => (
            <Span key={`${s.node}${n}`} span={s} open={cell.spans.length === 1} />
          ))}
          {Object.keys(cell.other_outputs).length > 0 ? (
            <Fold name="What else came back">
              <Tree value={cell.other_outputs} />
            </Fold>
          ) : null}
          <div className="acts">
            {own[i - 1] ? <Act label="Its answer before" onPress={() => open("cell", own[i - 1]?.answer)} /> : null}
            {own[i + 1] ? <Act label="Its next answer" onPress={() => open("cell", own[i + 1]?.answer)} /> : null}
            {who?.round !== null && who?.candidate_id ? <Act label={`About ${who.label}`} onPress={() => open("candidate", `r${who.round}/${who.candidate_id}`)} /> : null}
            <Copy label="Copy as data" text={JSON.stringify(cell, null, 2)} />
          </div>
        </>
      )}
    </Reading>
  );
}

function Span({ span: s, open }: { span: CellSpan; open: boolean }) {
  const facts = [s.model, s.seconds_text, s.cost_usd_text ?? s.rate_priced_usd_text].filter(Boolean).join(", ");
  return (
    <Fold
      open={open}
      name={
        <>
          {words(s.node)} <small className="quiet">{facts}</small>
        </>
      }
    >
      {s.input === null ? null : (
        <>
          <h4>What went in</h4>
          <p className="text">{s.input}</p>
        </>
      )}
      <h4>What came out</h4>
      <Tree value={s.outputs} />
      <Figs>
        {s.provider ? <Fig name="Served by" value={s.provider} /> : null}
        <Fig name="Tokens" value={s.input_tokens === null ? "?" : `${s.input_tokens} in, ${s.output_tokens ?? "?"} out`} note={s.estimated ? "counted, not reported" : s.cache_read_tokens ? `${s.cache_read_tokens} from the provider's cache` : null} />
        {Object.entries(s.config).map(([key, v]) => (
          <Fig key={key} name={words(key)} value={fmtValue(v)} />
        ))}
      </Figs>
    </Fold>
  );
}
export const cell: BoxDef = { Ask: CellAsk, Line: CellLine, Body: CellBody };
