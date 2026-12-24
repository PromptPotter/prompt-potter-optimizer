import { useState } from "react";
import { cellRead } from "@/lib/api/reads";
import { ARM_END_INFO, SAMPLE_STATUS_LABELS, SPAN_FACT_WORDS, type CellRow, type CellSpan } from "@/lib/api/types";
import { formatPick } from "@/lib/address";
import { searchpointText, servedArm } from "@/lib/derivations";
import { fmtSampleTag, fmtValue } from "@/lib/format";
import { useFiles } from "@/lib/hooks/useFiles";
import { useRead } from "@/lib/hooks/useRead";
import { useRound } from "@/lib/hooks/useRound";
import { useSearchpointCopy } from "@/lib/hooks/useSearchpointCopy";
import { useWithdrawn } from "@/lib/state/lineage";
import { openDoc, pickCandidate, pin, setViewKeys, usePins } from "@/lib/state/workspace";
import { Button, Copy, Fold, Num, ReadState, Rows, Said, Segments, type RowItem } from "@/components/ui";
import { moveOf, type Column } from "@/components/picture/columns";
import { InnerRuns } from "@/components/picture/Stack";
import type { Scene } from "@/components/picture/useScene";
import { Doc, Pair, Part, Prompt } from "./parts";
import { Verify } from "./Verify";

const oneLine = (s: string) => s.replace(/^Subject:\s*/, "").replace(/\s+/g, " ");
export const answerText = (s: string) => s.replaceAll("**", "");

// One row as every list shows it: what was asked, what came back, what was wanted.
export function rowItem(scene: Scene, position: number, cell: CellRow | undefined): RowItem {
  const sample = scene.cells?.samples.find((s) => s.position === position);
  return {
    key: String(position),
    mark: cell ? { HIT: "✓", MISS: "✕", ERR: "!", UNSC: "?" }[cell.status] : "·",
    tone: cell && cell.status !== "HIT" ? "danger" : undefined,
    label: sample ? oneLine(sample.query).slice(0, 110) : fmtSampleTag(position),
    value: cell ? answerText(cell.predicted) || SAMPLE_STATUS_LABELS[cell.status] : undefined,
    note: `${fmtSampleTag(position)}${cell?.status === "HIT" || !sample?.ground_truth ? "" : ` · wanted ${sample.ground_truth}`}`,
    onPress: () => (cell ? openDoc("cell", cell.answer) : openDoc("row", String(position))),
  };
}

export function movesOf(scene: Scene, own: Column, before: Column): { gained: CellRow[]; lost: CellRow[] } {
  const [mine, was] = [scene.field?.byColumn.get(own.arm), scene.field?.byColumn.get(before.arm)];
  const out: { gained: CellRow[]; lost: CellRow[] } = { gained: [], lost: [] };
  for (const [position, cell] of mine ?? []) {
    const move = moveOf(cell, was?.get(position));
    if (move) out[move].push(cell);
  }
  return out;
}

export function Settings({ params }: { params: Record<string, Record<string, unknown>> | null | undefined }) {
  const items = Object.entries(params ?? {}).flatMap(([node, own]) =>
    Object.entries(own).map(([k, v]) => ({ key: `${node}.${k}`, label: k.replaceAll("_", " "), value: <span className="mono">{fmtValue(v)}</span>, note: node })),
  );
  return <Rows items={items} empty="It runs on the dataset's own settings." />;
}

export function CandidateDoc({ scene, column }: { scene: Scene; column: Column }) {
  const { address, columns } = scene;
  const start = columns.find((c) => c.round === 0) ?? null;
  const isStart = column === start;
  const parent = columns.find((c) => c.address === column.parent) ?? null;
  const [against, setAgainst] = useState<"parent" | "start" | "none">("parent");
  const round = useRound(address, column.round);
  const base = against === "parent" ? parent : against === "start" ? start : null;
  const baseRound = useRound(base ? address : null, base?.round ?? null);
  const arm = servedArm(round.arms, column.arm);
  const before = base ? servedArm(baseRound.arms, base.arm)?.prompts : undefined;
  const cfg = round.cfg(column.arm, column.label);
  const { choices } = useSearchpointCopy({ address, round: column.round, arm: column.arm, label: column.label });
  const withdrawn = useWithdrawn().has(column.address);
  const files = useFiles(address);
  const pins = usePins();
  const r = column.reading;
  const moves = parent ? movesOf(scene, column, parent) : null;
  const pinned = pins.some((p) => p.address === column.address);
  const i = columns.indexOf(column);
  const step = (to: Column | undefined) => to && pickCandidate({ round: to.round, arm: to.arm });

  return (
    <Doc
      title={isStart ? "Where the run started" : r.changes_description || `${column.label} has not said what it changes yet.`}
      lead={
        <>
          <p>
            <b className="big">{withdrawn ? "?" : (column.level?.point ?? "–")}</b>{" "}
            {column.level && !withdrawn ? (
              <>
                {column.level.unit === "rate" ? "right on" : "over"} {r.own?.n} {column.inner.length > 0 ? "runs" : "examples"}{column.level.band ? <span className="quiet"> · the true level is likely in {column.level.band}</span> : null}
              </>
            ) : withdrawn ? (
              "Its setup is being changed, so nothing measured here still speaks for it."
            ) : r.state === "measuring" ? (
              `Being measured: ${r.samples.scored ?? "?"} of ${r.samples.expected ?? "?"} examples are in.`
            ) : (
              "Nothing was measured for it."
            )}
          </p>
          <p className="quiet">
            {column.label}
            {column.lead ? " · the best so far" : ""}
            {parent ? <> · made from <Button variant="plain" onClick={() => step(parent)}>{parent.label}</Button></> : null}
            {column.round > 0 ? <> · <Button variant="plain" onClick={() => setViewKeys({ round: column.round })}>round {column.round}</Button></> : null}
          </p>
          {r.end && <p><b>{ARM_END_INFO[r.end].label}.</b> {ARM_END_INFO[r.end].sentence}</p>}
          <div className="acts">
            {cfg && <Copy data={searchpointText(cfg)} variant="primary">Copy its prompt</Copy>}
            {files("fork-cycle") && <Button onClick={() => openDoc("steer", null)}>Continue from here…</Button>}
            <Button variant="plain" onClick={() => pin({ address: column.address, lens: null, samples: null })}>{pinned ? "Stop comparing" : "Compare"}</Button>
          </div>
        </>
      }
    >
      {column.inner.length > 0 && (
        <Part title={`The ${column.inner.length} runs it was measured by`}>
          <InnerRuns runs={column.inner} />
        </Part>
      )}
      {r.vs_reference && column.round > 0 && (
        <Part title="Better than what it was up against?">
          <Pair pair={r.vs_reference} from="before" to="with this change" />
        </Part>
      )}
      {moves && moves.gained.length + moves.lost.length > 0 && (
        <Part title={`What the change moved, against ${parent!.label}`}>
          {moves.gained.length > 0 && (
            <>
              <p className="is-right">{moves.gained.length} now right</p>
              <Rows items={moves.gained.slice(0, 6).map((c) => ({ ...rowItem(scene, c.position, c) }))} />
            </>
          )}
          {moves.lost.length > 0 && (
            <>
              <p className="is-wrong">{moves.lost.length} now wrong</p>
              <Rows items={moves.lost.slice(0, 6).map((c) => rowItem(scene, c.position, c))} />
            </>
          )}
          <Button variant="plain" onClick={() => openDoc("rows")}>All its answers</Button>
        </Part>
      )}
      <Part title="Its prompt">
        {!isStart && (
          <Segments
            label="Mark what changed against"
            value={against}
            options={[
              { value: "parent", label: parent ? `Changes from ${parent.label}` : "Changes", disabled: !parent },
              ...(parent === start ? [] : [{ value: "start" as const, label: "From the start" }]),
              { value: "none", label: "Clean" },
            ]}
            onChange={setAgainst}
          />
        )}
        <ReadState read={round.read} subject={`${column.label}'s prompt`}>
          {() => (arm?.prompts ? <Prompt prompts={arm.prompts} before={isStart ? undefined : before} /> : <p className="quiet">No prompt is on record for it.</p>)}
        </ReadState>
      </Part>
      <div>
        <Verify address={address} column={column} />
        <Fold title="Settings it ran with">
          <Settings params={arm?.resolved_params} />
        </Fold>
        {arm && (arm.evidence_grounding !== null || arm.built_from.length > 0) && (
          <Fold title="Why it was proposed">
            {arm.evidence_grounding && (
              <p>
                It cites an example that went wrong{arm.evidence_grounding.row !== null ? <> (<Button variant="plain" onClick={() => openDoc("row", String(arm.evidence_grounding!.row))}>{fmtSampleTag(arm.evidence_grounding.row)}</Button>)</> : null}: “{arm.evidence_grounding.citation}”
              </p>
            )}
            <Button variant="plain" onClick={() => openDoc("steps", String(column.round))}>Read the optimizer&apos;s own words before round {column.round}</Button>
          </Fold>
        )}
        <Fold title="Numbers">
          <Rows
            items={[
              { key: "own", label: "On its own examples", value: <Num of={r.own?.fitness} /> },
              { key: "comp", label: "Under the run's scoring formula", value: <Num of={r.own?.composite} />, note: r.criterion_reads },
              { key: "held", label: "On held-out examples", value: r.bench ? <Num of={r.bench.level} /> : "not graded" },
              { key: "count", label: "Examples answered", value: `${r.samples.scored ?? "?"} of ${r.samples.expected ?? "?"}`, note: r.samples.count ? <Said said={r.samples.count} /> : r.samples.cached ? `${r.samples.cached} replayed from earlier runs, at no cost` : null },
              { key: "tok", label: "Tokens", value: r.tokens ? `${r.tokens.input_text} in · ${r.tokens.output_text} out` : "–" },
              { key: "id", label: "Address", note: <span className="mono">{formatPick({ round: column.round, arm: column.arm })}</span> },
            ]}
          />
          {arm && arm.validation_failures.length > 0 && (
            <Rows items={arm.validation_failures.map((f, n) => ({ key: String(n), label: f.axis ?? "a setting", value: f.value, note: f.reason.replaceAll("_", " "), tone: "danger" }))} />
          )}
        </Fold>
        <Fold title="Copy it another way">
          <div className="acts">{choices.map((c) => <Copy key={c.key} data={c.data}>{c.label}</Copy>)}</div>
        </Fold>
      </div>
      <nav className="doc-nav" aria-label="Neighbours">
        <Button variant="plain" disabled={i <= 0} onClick={() => step(columns[i - 1])}>‹ {columns[i - 1]?.label ?? "First"}</Button>
        <Button variant="plain" disabled={i === columns.length - 1} onClick={() => step(columns[i + 1])}>{columns[i + 1]?.label ?? "Last"} ›</Button>
      </nav>
    </Doc>
  );
}

function SpanView({ span, alone }: { span: CellSpan; alone: boolean }) {
  const facts: [keyof typeof SPAN_FACT_WORDS, unknown][] = Object.keys(SPAN_FACT_WORDS).map((k) => [k as keyof typeof SPAN_FACT_WORDS, (span as unknown as Record<string, unknown>)[k]]);
  return (
    <Fold title={alone ? "What the model was sent" : span.node} glance={[span.model, span.seconds_text, span.cost_usd_text].filter(Boolean).join(" · ")} open={false}>
      {span.input !== null && <pre className="raw">{span.input}</pre>}
      <pre className="raw">{JSON.stringify(span.outputs, null, 2)}</pre>
      <Rows items={facts.filter(([, v]) => v != null && v !== "").map(([k, v]) => ({ key: k, label: SPAN_FACT_WORDS[k], value: fmtValue(v) }))} />
    </Fold>
  );
}

// One answer: what was asked, what came back, what was wanted, and what the model said on its way there.
export function CellDoc({ scene, answer }: { scene: Scene; answer: string }) {
  const read = useRead(cellRead(answer, scene.cells?.graded_at ?? null));
  const row = scene.cells?.cells.find((c) => c.answer === answer);
  const column = scene.columns.find((c) => row?.candidate.endsWith(`/${c.arm}`)) ?? null;
  return (
    <ReadState read={read} subject="this answer">
      {(cell) => {
        const reasoning = cell.other_outputs["reasoning_trace"];
        return (
          <Doc
            title={
              <span className="verdict">
                <span className={cell.status === "HIT" ? "is-right" : "is-wrong"}>{answerText(cell.predicted) || SAMPLE_STATUS_LABELS[cell.status]}</span>
                {cell.status !== "HIT" && <span className="quiet">wanted {cell.ground_truth_text}</span>}
              </span>
            }
            lead={
              <p className="quiet">
                {column ? <>{column.label}&apos;s answer to </> : "The answer to "}
                <Button variant="plain" onClick={() => openDoc("row", String(cell.position))}>example {fmtSampleTag(cell.position)}</Button>
                {cell.cached ? " · replayed from an earlier run, at no cost" : ""}
              </p>
            }
          >
            <Part title="The question">
              <p className="prose">{cell.query}</p>
            </Part>
            {cell.error && <p className="note-failure">{cell.error}</p>}
            {cell.ungraded && <p className="note-failure">{cell.ungraded}</p>}
            {typeof reasoning === "string" && reasoning && (
              <Part title="How it got there">
                <p className="prose">{reasoning}</p>
              </Part>
            )}
            <div>
              {cell.spans.map((s, i) => <SpanView key={i} span={s} alone={cell.spans.length === 1} />)}
              <Fold title="Everything on record">
                <pre className="raw">{JSON.stringify(cell.other_outputs, null, 2)}</pre>
                <Copy data={cell}>Copy it all</Copy>
              </Fold>
            </div>
          </Doc>
        );
      }}
    </ReadState>
  );
}
