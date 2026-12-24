import { useEffect, useState } from "react";
import { Button, Choice, Facts, Field, Fold, Line, Lines, Plain, Reading, Said, Section, Sheet, SQUARE, Strip, useDepth, useOpen, type Square } from "@/components/ui";
import { cellRead, cellsRead } from "@/lib/api";
import {
  HARD_SAMPLE_ORDER_LABELS,
  HEATMAP_SCOPE_LABELS,
  HIT_SPREAD_LABELS,
  SAMPLE_STATUS_LABELS,
  type CellRow,
  type CellsResponse,
  type HardSampleOrder,
  type HardSamplesScope,
  type HierarchyCandidate,
} from "@/lib/api/types";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { patch, turn, useAddress } from "@/lib/nav";
import { count, sampleTag, value, versionName } from "@/lib/format";
import { leaderOf, useRun } from "@/lib/state/run";

const useCells = (scope: HardSamplesScope = "cycle", order: HardSampleOrder | null = null) => {
  const run = useRun();
  return useRead(run.dataset === null ? null : cellsRead(run.dataset, run.address, scope, order, {}, run.seen.at));
};

/** Each version's rows by the example's place. */
function byVersion(cells: CellsResponse): Map<string, Map<number, CellRow>> {
  const out = new Map<string, Map<number, CellRow>>();
  for (const c of cells.cells) {
    let rows = out.get(c.candidate);
    if (!rows) out.set(c.candidate, (rows = new Map()));
    rows.set(c.position, c);
  }
  return out;
}

const rowsOf = (cells: CellsResponse, key: string | undefined) => {
  const id = cells.candidates.find((c) => c.candidate_id === key)?.key;
  return id === undefined ? undefined : byVersion(cells).get(id);
};

/** The examples the change turned: those it now gets right, then those it lost. */
export function Flipped({ version, against }: { version: HierarchyCandidate; against: HierarchyCandidate | null }) {
  const read = useCells();
  const cells = shownData(read);
  if (!cells || !against) return null;
  const now = rowsOf(cells, version.facts.reading.arm.key);
  const was = rowsOf(cells, against.facts.reading.arm.key);
  if (!now || !was) return null;
  const turned = (from: CellRow["status"], to: CellRow["status"]) =>
    cells.samples.filter((s) => was.get(s.position)?.status === from && now.get(s.position)?.status === to);
  const list = (title: string, samples: typeof cells.samples) =>
    samples.length > 0 && (
      <Section title={title} aside={String(samples.length)}>
        <Lines>
          {samples.map((s) => (
            <Line
              key={s.position}
              title={<span className="clip">{s.query}</span>}
              sub={`${was.get(s.position)!.predicted} → ${now.get(s.position)!.predicted}${s.ground_truth ? ` · right is ${s.ground_truth}` : ""}`}
              to={["answer", now.get(s.position)!.answer]}
            />
          ))}
        </Lines>
      </Section>
    );
  const [fixed, broke] = [turned("MISS", "HIT"), turned("HIT", "MISS")];
  return (
    <>
      {list("Examples it fixed", fixed)}
      {list("Examples it broke", broke)}
      {fixed.length + broke.length === 0 && <p className="quiet">On the examples both were asked, not one answer turned.</p>}
    </>
  );
}

type Show = "wrong" | "all" | "map";

export function ExamplesSheet({ version }: { version: string | null }) {
  const run = useRun();
  const depth = useDepth();
  const open = useOpen();
  const { samples: only } = useAddress();
  const [scope, setScope] = useState<HardSamplesScope>("cycle");
  const [order, setOrder] = useState<HardSampleOrder | null>(null);
  const [show, setShow] = useState<Show>("all");
  const [find, setFind] = useState("");
  const read = useCells(scope, order);
  const subject = version === null ? leaderOf(run) : (run.versions.get(version) ?? null);
  return (
    <Sheet title={version === null ? "Your examples" : `The examples ${versionName(subject?.label ?? "")} was asked`}>
      <Reading read={read} what="the examples">
        {(cells) => {
          if (cells === null) return <p>No example has been asked yet.</p>;
          const all = byVersion(cells);
          const mine = rowsOf(cells, subject?.facts.reading.arm.key);
          const needle = find.trim().toLowerCase();
          const shown = cells.samples.filter(
            (s) =>
              (version === null || mine?.has(s.position)) &&
              (only === null || only.includes(s.position)) &&
              (show !== "wrong" || (mine?.get(s.position) !== undefined && mine.get(s.position)!.status !== "HIT")) &&
              (needle === "" || `${s.query} ${s.ground_truth ?? ""} ${sampleTag(s.position)}`.toLowerCase().includes(needle)),
          );
          return (
            <>
              <p>
                {count(cells.measured_samples, "example")} asked: {cells.always_hit} always right, {cells.partly_hit} right in some versions,{" "}
                {cells.never_hit} never.
              </p>
              <Choice
                label="Show"
                options={[
                  { value: "all", label: "All" },
                  { value: "wrong", label: "Wrong now" },
                  { value: "map", label: "Every version" },
                ]}
                value={show}
                onPick={setShow}
              />
              <Field label="Find" value={find} onCommit={setFind} onType={setFind} placeholder="a word, an answer, a number" />
              {show === "map" ? (
                <div className="map">
                  <table>
                    <thead>
                      <tr>
                        <th scope="col">Example</th>
                        {cells.candidates.map((c) => (
                          <th key={c.key} scope="col" className="up">
                            {c.label}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {shown.map((s) => (
                        <tr key={s.position}>
                          <th scope="row">
                            {sampleTag(s.position)} <span className="quiet">{s.mean_fitness_text}</span>
                          </th>
                          {cells.candidates.map((c) => {
                            const cell = all.get(c.key)?.get(s.position);
                            return (
                              <td key={c.key}>
                                {cell ? (
                                  <a {...open("answer", cell.answer)} aria-label={`${c.label}, example ${s.position}: ${SAMPLE_STATUS_LABELS[cell.status]}`} className="strip">
                                    <i className={SQUARE[cell.status]} />
                                  </a>
                                ) : null}
                              </td>
                            );
                          })}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <Lines label="Examples">
                  {shown.slice(0, 200).map((s) => {
                    const cell = mine?.get(s.position);
                    const squares = cells.candidates.flatMap((c): Square[] => {
                      const x = all.get(c.key)?.get(s.position);
                      return x ? [SQUARE[x.status]] : [];
                    });
                    return (
                      <Line
                        key={s.position}
                        title={<span className="clip">{s.query}</span>}
                        sub={`${s.ground_truth === null ? "" : `right is ${s.ground_truth} · `}${cell ? `it says ${cell.predicted}` : HIT_SPREAD_LABELS[s.hit_spread]}`}
                        value={s.mean_fitness_text}
                        under={version === null && squares.length > 0 ? <Strip squares={squares} label={`${s.mean_fitness_text ?? "?"} right over ${count(squares.length, "version")}`} /> : null}
                        to={cell ? ["answer", cell.answer] : undefined}
                      />
                    );
                  })}
                </Lines>
              )}
              {shown.length > 200 && show !== "map" && <p className="quiet">The first 200 of {shown.length}. Find narrows them.</p>}
              {shown.length === 0 && <p className="quiet">None of them.</p>}
              <Fold title="Order, and other runs of the same examples">
                <Choice
                  label="Order"
                  options={(Object.entries(HARD_SAMPLE_ORDER_LABELS) as [HardSampleOrder, string][]).map(([v, label]) => ({ value: v, label }))}
                  value={cells.order}
                  onPick={setOrder}
                />
                <Choice
                  label="Whose measurements"
                  options={(Object.entries(HEATMAP_SCOPE_LABELS) as [HardSamplesScope, string][]).map(([v, label]) => ({ value: v, label }))}
                  value={cells.scope}
                  onPick={setScope}
                />
                {Object.entries(cells.unreadable_campaigns).map(([c, why]) => (
                  <Said key={c} tone="warn" label={`${c}: ${why}`} />
                ))}
                {cells.ungraded_measurements > 0 && <p className="quiet">{count(cells.ungraded_measurements, "answer")} without a grade.</p>}
              </Fold>
              {version !== null && depth >= 0 && <Button onClick={() => turn(depth, null)}>All your examples</Button>}
            </>
          );
        }}
      </Reading>
    </Sheet>
  );
}

/** One example under one version: what was asked, what came back, every step between. */
export function AnswerSheet({ answer }: { answer: string }) {
  const run = useRun();
  const depth = useDepth();
  const { samples: only } = useAddress();
  const cells = shownData(useCells());
  const read = useRead(cellRead(answer, cells?.graded_at ?? null));
  const row = cells?.cells.find((c) => c.answer === answer);
  const who = cells?.candidates.find((c) => c.key === row?.candidate);
  const place = (() => {
    if (!cells || !row) return null;
    const mine = new Map(cells.cells.filter((c) => c.candidate === row.candidate).map((c) => [c.position, c.answer]));
    const line = cells.samples.flatMap((s) => mine.get(s.position) ?? []);
    const at = line.indexOf(answer);
    return { before: line[at - 1], after: line[at + 1], at, of: line.length };
  })();
  const [before, after] = [place?.before, place?.after];
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement || e.metaKey || e.ctrlKey) return;
      const to = e.key === "ArrowLeft" ? before : e.key === "ArrowRight" ? after : undefined;
      if (to) turn(depth, to);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [before, after, depth]);
  const step = (to: string | undefined, label: string, glyph: string) => (
    <Button disabled={to === undefined} aria-label={label} onClick={() => to && turn(depth, to)}>
      {glyph}
    </Button>
  );
  return (
    <Sheet
      title={who ? `${row ? sampleTag(row.position) : ""} by ${versionName(who.label)}` : "One answer"}
      aside={place && <span className="num">{`${place.at + 1} of ${place.of}`}</span>}
      foot={
        <>
          {step(place?.before, "The one before", "←")}
          {step(place?.after, "The next one", "→")}
        </>
      }
    >
      <Reading read={read} what="the answer">
        {(c) => (
          <>
            <Plain text={c.query} />
            <div className="stack">
              <Said
                tone={c.status === "HIT" ? "success" : c.status === "MISS" ? "danger" : "warn"}
                label={c.status === "HIT" ? "Right:" : c.status === "MISS" ? "Wrong:" : `${SAMPLE_STATUS_LABELS[c.status]}:`}
                value={c.predicted || "no answer"}
                sub={c.status === "HIT" ? null : c.ground_truth_text ? `The right answer is ${c.ground_truth_text}` : null}
                detail={c.error ?? c.ungraded}
              />
            </div>
            {cells && row && (
              <Section title="The same example, version by version">
                <Lines>
                  {cells.candidates.flatMap((v) => {
                    const x = cells.cells.find((z) => z.candidate === v.key && z.position === row.position);
                    return x
                      ? [
                          <Line
                            key={v.key}
                            mark={<Strip squares={[SQUARE[x.status]]} label={SAMPLE_STATUS_LABELS[x.status]} />}
                            title={versionName(v.label)}
                            value={x.predicted}
                            {...(x.answer === answer ? { faded: true } : { onPress: () => turn(depth, x.answer) })}
                          />,
                        ]
                      : [];
                  })}
                </Lines>
              </Section>
            )}
            {c.spans.map((s, i) => (
              <Section key={i} title={s.node} aside={[s.model, s.seconds_text, s.cost_usd_text ?? s.rate_priced_usd_text].filter(Boolean).join(" · ")}>
                {s.input !== null && (
                  <Fold title="Exactly what it was asked">
                    <Plain text={s.input} />
                  </Fold>
                )}
                <Fold title="What it gave back" open={c.spans.length > 1}>
                  {Object.entries(s.outputs).map(([k, v]) => (
                    <div key={k}>
                      <h4 className="quiet">{k}</h4>
                      <Plain text={typeof v === "string" ? v : JSON.stringify(v, null, 2)} mono={typeof v !== "string"} />
                    </div>
                  ))}
                </Fold>
                <Fold title="Settings and cost">
                  <Facts
                    rows={[
                      ...Object.entries(s.config).map(([k, v]) => [k, value(v)] as const),
                      ["Tokens in / out", `${value(s.input_tokens)} / ${value(s.output_tokens)}`],
                      s.cache_read_tokens !== null && ["Read from the provider's cache", String(s.cache_read_tokens)],
                      ["Billed", s.cost_usd_text ?? "not said"],
                      s.rate_priced_usd_text !== null && ["At our rate", s.rate_priced_usd_text],
                    ]}
                  />
                </Fold>
              </Section>
            ))}
            {Object.keys(c.other_outputs).length > 0 && (
              <Fold title="Everything else on file">
                {typeof c.other_outputs.reasoning_trace === "string" && (
                  <div>
                    <h4 className="quiet">Its reasoning</h4>
                    <Plain text={c.other_outputs.reasoning_trace} />
                  </div>
                )}
                <Plain mono text={JSON.stringify(c.other_outputs, null, 2)} />
              </Fold>
            )}
            <Button onClick={() => patch({ samples: only ? null : [c.position] })}>
              {only ? "Read every version on all examples" : "Read every version on this one alone"}
            </Button>
            <p className="quiet">{[c.cached && "Taken from an earlier measurement, not paid again.", run.seen.at !== null && "As it stood then."].filter(Boolean).join(" ")}</p>
          </>
        )}
      </Reading>
    </Sheet>
  );
}
