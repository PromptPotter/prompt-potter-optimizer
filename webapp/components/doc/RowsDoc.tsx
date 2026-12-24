import { useState } from "react";
import { HARD_SAMPLE_ORDER_LABELS, HEATMAP_SCOPE_LABELS, HIT_SPREAD_LABELS, WALK_PLACE_LABELS } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";
import { fmtSampleTag } from "@/lib/format";
import { useCells } from "@/lib/hooks/useCells";
import { shownData } from "@/lib/hooks/useRead";
import { sampleList } from "@/lib/state/scoring-mask";
import { setViewState, useViewState } from "@/lib/state/view-state";
import { openDoc, setViewKeys, useKeys } from "@/lib/state/workspace";
import { Button, CommitInput, Fold, ReadState, Rows, Segments } from "@/components/ui";
import type { Scene } from "@/components/picture/useScene";
import { answerText, rowItem } from "./Candidate";
import { Doc, Part } from "./parts";

const EVERY = {};
const SPREADS = ["never", "partly", "always", "unmeasured"] as const;
const STATUSES = ["HIT", "MISS", "ERR", "UNSC"] as const;
const STATUS_SAID = { HIT: "Right", MISS: "Wrong", ERR: "Failed", UNSC: "Not graded" };
type Show = "all" | (typeof SPREADS)[number] | (typeof STATUSES)[number];

// The examples in the order the candidate at work takes them: the last ones in, the one out now, the next.
function Asked({ scene }: { scene: Scene }) {
  const { dash } = scene;
  const walk = dash?.live ? dash.walk : null;
  if (!walk || walk.ids.length === 0) return null;
  const own = dash?.observed ? scene.field?.byColumn.get(dash.observed.key) : undefined;
  const from = Math.max(0, walk.cursor - 2);
  return (
    <Part title={`${dash?.observed?.label ?? "A candidate"} is being asked, ${walk.cursor} of ${walk.ids.length} in`}>
      <Rows
        items={walk.ids.slice(from, walk.cursor + 3).map((position, i) => {
          const place = walk.places[from + i];
          const item = rowItem(scene, position, own?.get(position));
          return { ...item, on: place === "now", note: `${place ? WALK_PLACE_LABELS[place] : ""} · ${item.note}` };
        })}
      />
    </Part>
  );
}

// Every example: how hard it is, and what the candidate in hand made of it. The picture stands in the same order.
export function RowsDoc({ scene }: { scene: Scene }) {
  const { address, picked } = scene;
  const { read, view, setView } = useCells(EVERY);
  const order = useViewState(address, "rowOrder");
  const samples = useKeys().samples;
  const [asked, setShow] = useState<Show>("all");
  const cells = shownData(read);
  const own = picked ? scene.field?.byColumn.get(picked.arm) : undefined;
  // One candidate's rows part by what it answered, everybody's by how many got them.
  const parts: readonly Show[] = picked ? STATUSES : SPREADS;
  const show = parts.includes(asked) ? asked : "all";
  const seen = cells?.samples.filter((s) => show === "all" || (picked ? own?.get(s.position)?.status : s.hit_spread) === show) ?? [];
  // Gathered as the picture gathers them; a row nobody was asked stands last.
  const place = scene.field?.rowOf;
  const rows = order === "served" || !place ? seen : [...seen.filter((s) => place.has(s.position)).sort((a, b) => place.get(a.position)! - place.get(b.position)!), ...seen.filter((s) => !place.has(s.position))];

  return (
    <Doc
      title={picked ? `What ${picked.label} answered` : "Every example, the hardest first"}
      lead={cells && (
        <p>
          {cells.never_hit} no candidate ever got right, {cells.partly_hit} some did, {cells.always_hit} every one did.
          {cells.unmeasured_samples > 0 ? ` ${cells.unmeasured_samples} were not asked.` : ""}
        </p>
      )}
    >
      <div>
        <Segments
          label="How the rows are gathered"
          value={order}
          options={[
            { value: "served", label: "By difficulty" },
            ...(picked ? [{ value: "moved" as const, label: "What changed first" }] : []),
            { value: "wanted", label: "By answer wanted" },
          ]}
          onChange={(rowOrder) => setViewState(address, { rowOrder })}
        />
        <Segments
          label="Which rows"
          value={show}
          options={[{ value: "all", label: "All" }, ...(picked ? STATUSES.map((value) => ({ value, label: STATUS_SAID[value] })) : SPREADS.map((value) => ({ value, label: HIT_SPREAD_LABELS[value] })))]}
          onChange={setShow}
        />
      </div>
      {!picked && <Asked scene={scene} />}
      <ReadState read={read} subject="the examples" gone={<p className="quiet">No example has been answered yet.</p>}>
        {() => (
          <Rows
            empty="None of the examples is like that."
            items={rows.map((s) => {
              const item = rowItem(scene, s.position, own?.get(s.position));
              return picked && own?.has(s.position)
                ? item
                : { ...item, mark: undefined, value: s.mean_fitness_text ?? "–", note: `${fmtSampleTag(s.position)} · ${HIT_SPREAD_LABELS[s.hit_spread]}${s.ground_truth ? ` · wanted ${s.ground_truth}` : ""}${s.delta_label ? ` · ${s.delta_label}` : ""}`, onPress: () => openDoc("row", String(s.position)) };
            })}
          />
        )}
      </ReadState>
      <div>
        <Fold title="How hard is measured">
          <Segments label="Difficulty from" value={view.scope} options={wordKeys(HEATMAP_SCOPE_LABELS).map((value) => ({ value, label: HEATMAP_SCOPE_LABELS[value] }))} onChange={(scope) => setView({ ...view, scope })} />
          <Segments label="Rank by" value={view.rankedBy ?? cells?.order ?? null} options={wordKeys(HARD_SAMPLE_ORDER_LABELS).map((value) => ({ value, label: HARD_SAMPLE_ORDER_LABELS[value] }))} onChange={(rankedBy) => setView({ ...view, rankedBy })} />
        </Fold>
        <Fold title="Compare candidates on some examples only" glance={samples ? `${samples.length} picked` : ""} open={samples !== null}>
          <p>Each candidate is then read on these alone, so two of them can be held against each other.</p>
          <label className="field">
            <span>Their numbers</span>
            <CommitInput value={samples?.join(", ") ?? ""} placeholder="3, 17, 22" validate={(t) => sampleList(t) !== undefined} onCommit={(t) => setViewKeys({ samples: sampleList(t) ?? null })} />
          </label>
          {samples !== null && <Button onClick={() => setViewKeys({ samples: null })}>Use every example again</Button>}
        </Fold>
      </div>
    </Doc>
  );
}

// One example through every candidate: who got it right, and what the others said.
export function RowDoc({ scene, position }: { scene: Scene; position: number }) {
  const sample = scene.cells?.samples.find((s) => s.position === position) ?? null;
  const rows = scene.cells?.samples ?? [];
  const at = rows.findIndex((s) => s.position === position);
  if (!sample) return <Doc title={`Example ${fmtSampleTag(position)}`}><p className="quiet">This run has no example of that number.</p></Doc>;
  const answered = scene.columns.flatMap((c) => {
    const cell = scene.field?.byColumn.get(c.arm)?.get(position);
    return cell ? [{ c, cell }] : [];
  });
  const right = answered.filter((a) => a.cell.status === "HIT").length;
  return (
    <Doc
      title={answered.length === 0 ? "Nobody was asked this one yet" : right === 0 ? "No candidate got this one right" : right === answered.length ? "Every candidate got this one right" : `${right} of ${answered.length} candidates got this one right`}
      lead={<p className="quiet">Example {fmtSampleTag(position)} · {HIT_SPREAD_LABELS[sample.hit_spread]}{sample.delta_label ? ` · ${sample.delta_label}` : ""}</p>}
    >
      <Part title="The question"><p className="prose">{sample.query}</p></Part>
      {sample.ground_truth && <Part title="The answer wanted"><p className="prose">{sample.ground_truth}</p></Part>}
      <Part title="What each one said">
        <Rows
          items={answered.map(({ c, cell }) => ({
            key: c.address,
            mark: cell.status === "HIT" ? "✓" : "✕",
            tone: cell.status === "HIT" ? undefined : "danger",
            label: answerText(cell.predicted) || "nothing",
            value: c.label,
            note: c.reading.changes_description,
            on: c === scene.picked,
            onPress: () => openDoc("cell", cell.answer),
          }))}
        />
      </Part>
      <nav className="doc-nav" aria-label="Neighbours">
        <Button variant="plain" disabled={at <= 0} onClick={() => openDoc("row", String(rows[at - 1]!.position))}>‹ Harder</Button>
        <Button variant="plain" disabled={at < 0 || at >= rows.length - 1} onClick={() => openDoc("row", String(rows[at + 1]!.position))}>Easier ›</Button>
      </nav>
    </Doc>
  );
}
