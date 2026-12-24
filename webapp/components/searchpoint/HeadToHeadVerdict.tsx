import { useState } from "react";
import {
  COST_ABSENCE_WORDS,
  STOP_REASON_INFO,
  type BrowserKind,
  type CampaignAnswer,
  type CommandPayloads,
  type HeadToHead,
  type HeadToHeadRow,
  type LaunchAnswer,
} from "@/lib/api/types";
import { GuardBadge } from "./GuardBadge";
import {
  fmtCompact,
  fmtDuration,
  fmtPValue,
  PLACEHOLDER,
  sideTone,
} from "@/lib/format";

import { commands, namedStartRead, startPreviewRead } from "@/lib/api";
import { readPaired, refusalText } from "@/lib/derivations";
import { useCommand } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { useRead } from "@/lib/hooks/useRead";
import { navigate } from "@/lib/state/workspace";
import { Badge, Button, DataTable, EstimateText, FailureLine, ReadState, Said, type Column } from "@/components/ui";

// Each command as served: a press posts its whole payload.
export function CampaignAnswerSaid({ answer }: { answer: CampaignAnswer }) {
  return (
    <>
      {answer.said.split("\n").map((line) => (
        <p key={line}>{line}</p>
      ))}
      {answer.next_acts.map(({ kind, press }) => {
        if (kind === null) return null;
        const key = `${answer.campaign_name} ${JSON.stringify(press)}`;
        return kind === "held-out" ? (
          <GradeAct key={key} campaignName={answer.campaign_name} press={press as CommandPayloads["held-out"]} />
        ) : (
          <StartAct
            key={key}
            campaignName={answer.campaign_name}
            kind={kind as BrowserKind}
            press={press}
            preview={answer.priced ? null : startPreview(kind as BrowserKind, press)}
          />
        );
      })}
    </>
  );
}

type AnswerAct = CampaignAnswer["next_acts"][number];

// A run's act names its cycle, a start's its roots.
const startLabel = (kind: BrowserKind, press: AnswerAct["press"]) =>
  kind === "start-run"
    ? `Resume ${(press as CommandPayloads[typeof kind]).address}`
    : `Start ${(press as CommandPayloads["mint-campaign"]).roots?.map((root) => root?.label).join(", ")}`;

// The start's own preview; a resume's price rides the answer's words.
function startPreview(kind: BrowserKind, press: AnswerAct["press"]) {
  if (kind === "mint-campaign") return namedStartRead(press as CommandPayloads[typeof kind]);
  if (kind !== "start-checkin") return null;
  const { draft_id, ...ask } = press as CommandPayloads[typeof kind];
  return startPreviewRead(draft_id, ask);
}

// Every command an answer offers but a held-out pass is a launch, its press the whole body of its kind. Asked, it says
// how each root stands as its command reads, a refused one beside those that started; one its preview refuses is not
// offered, the refusal in its place.
function StartAct({
  campaignName,
  kind,
  press,
  preview,
}: {
  campaignName: string | null;
  kind: BrowserKind;
  press: AnswerAct["press"];
  preview: ReturnType<typeof startPreview>;
}) {
  const previewed = useRead(preview);
  const launch = useLaunch<BrowserKind>("campaign-answer", campaignName, (cycle) => navigate({ cycle }, { resume: true }));
  const post = commands[kind] as (body: unknown) => Promise<LaunchAnswer>;
  const label = startLabel(kind, press);
  const asked = launch.following !== null && launch.launch.stage !== "ended";
  const start = (
    <p className="ev-badges">
      {asked ? (
        <span role="status">{launch.said ?? `Asked: ${label}`}</span>
      ) : (
        <Button disabled={launch.sending !== null} onClick={() => void launch.send(kind, () => post(press))}>
          {label}
        </Button>
      )}
      <FailureLine failure={launch.failure} />
    </p>
  );
  if (preview === null || asked) return start;
  return (
    <ReadState read={previewed} subject="what it may cost">
      {({ costs, refusal }) =>
        refusal ? (
          <Said tone="warn" label={`${label} is refused`} sub={refusalText(refusal)} />
        ) : (
          <>
            <p>{costs}</p>
            {start}
          </>
        )
      }
    </ReadState>
  );
}

// Its command answers once the whole pass is graded.
function GradeAct({ campaignName, press }: { campaignName: string | null; press: CommandPayloads["held-out"] }) {
  const cmd = useCommand<"held-out">("campaign-answer", campaignName);
  const [graded, setGraded] = useState(false);
  return (
    <p className="ev-badges">
      {graded || cmd.pending !== null ? (
        <span role="status">{graded ? "Graded on held-out rows" : "Grading on held-out rows…"}</span>
      ) : (
        <Button onClick={() => void cmd.run("held-out", () => commands["held-out"](press), () => setGraded(true))}>
          Grade on held-out rows
        </Button>
      )}
      <FailureLine failure={cmd.failure} />
    </p>
  );
}

export function HeadToHeadVerdict({ h2h, evaluatorId }: { h2h: HeadToHead; evaluatorId: string }) {
  const line = h2h.verdict_line;
  return (
    <>
      <Said tone={line.tone} label={line.label} sub={line.sub} />
      {h2h.answer && <CampaignAnswerSaid answer={h2h.answer} />}
      <p className="ev-badges">
        <span role="group" aria-label="Comparability guard">
          <GuardBadge guard={h2h.guard} />
        </span>
        <span className="l4-dim">
          graded by <code>{evaluatorId}</code>
        </span>
      </p>
      {/* A root asked and never minted, by its label, with the refusal its job ended on. */}
      {h2h.refused_roots.map((root) => (
        <Said
          key={root.label}
          tone={root.said.tone}
          label={root.said.label}
          sub={`${root.refusal.code}: ${refusalText(root.refusal)}`}
        />
      ))}
      {h2h.notes.map((note) => (
        <p key={note} className="note-info">
          {note}
        </p>
      ))}
      {h2h.rows.length > 0 && (
        <DataTable
          columns={ARM_COLUMNS}
          rows={h2h.rows}
          getRowId={(r) => r.subject}
          ariaLabel={`Each arm on the held-out bench, in ${h2h.headline}, and what it spent`}
        />
      )}
      {h2h.contrasts.length > 0 && (
        <DataTable
          columns={CONTRAST_COLUMNS}
          rows={h2h.contrasts}
          getRowId={contrastId}
          ariaLabel={`The arm × arm matrix on the bench rows every replicate scored, in ${h2h.headline}`}
        />
      )}
    </>
  );
}

// Each arm's selection on the bench: its level and lift over origin, what it was elected on, and its
// spend in every meter, its tokens the bill alone hides among them.
function BenchLevel({ row }: { row: HeadToHeadRow }) {
  const { bench } = row;
  const s = bench.selected;
  if (s === null) return <span title={row.bench_said.detail ?? undefined}>{PLACEHOLDER}</span>;
  const level = s[s.headline];
  return (
    <span>
      {level?.point ?? PLACEHOLDER}{" "}
      <span className="l4-dim">
        {s.arm.label}
        {s.reelection === null ? "" : ` ↺ ${s.reelection.by.display}`} · {level?.band ?? PLACEHOLDER} · {s.n}/
        {bench.bench_size} rows
      </span>
    </span>
  );
}

function BenchLift({ row }: { row: HeadToHeadRow }) {
  const said = row.bench_said;
  if (row.bench.state !== "read") return <span title={said.detail ?? undefined}>{said.value}</span>;
  const lift = readPaired(row.bench.vs_origin);
  if (!lift.read) return <span title={lift.sentence}>{lift.label}</span>;
  return <span className={sideTone(lift.lift.side)}>{lift.lift.estimate.point}</span>;
}

function LiftPerUsd({ row }: { row: HeadToHeadRow }) {
  const { absent } = row.bench.cost;
  if (absent !== null) return COST_ABSENCE_WORDS[absent];
  const per = row.bench.lift_per_usd_text;
  return per === null ? PLACEHOLDER : `${per} per $`;
}

function Spent({ row }: { row: HeadToHeadRow }) {
  const m = row.spend_metered;
  if (m === null) return PLACEHOLDER;
  return (
    <span>
      {m.billed_beside_incurred} <span className="l4-dim">{m.buckets_line}</span>
    </span>
  );
}

function Tokens({ row }: { row: HeadToHeadRow }) {
  if (row.spend_metered === null) return PLACEHOLDER;
  const said = (tokens: number | null) => (tokens === null ? "?" : fmtCompact(tokens));
  return Object.entries(row.spend_metered.kinds).map(([kind, k]) => (
    <span key={kind} className="l4-dim">
      {kind}: {said(k.reasoning_tokens)} reasoning · {said(k.cache_write_tokens)} cache write{" "}
    </span>
  ));
}

const ARM_COLUMNS: readonly Column<HeadToHeadRow>[] = [
  {
    id: "arm",
    label: "arm",
    width: "minmax(12rem, 2fr)",
    wrap: true,
    cell: (r) => (
      <span className="ev-badges">
        {r.root_name ?? r.optimizer}
        <GuardBadge guard={r.guard} />
        {r.bench_set === null && <Badge>no headline</Badge>}
        {r.status.stop_reason !== null && STOP_REASON_INFO[r.status.stop_reason].outcome === "failed" && (
          <Badge tone="danger">{STOP_REASON_INFO[r.status.stop_reason].label}</Badge>
        )}
      </span>
    ),
  },
  { id: "bench", label: "bench level", width: "minmax(12rem, 2fr)", wrap: true, cell: (r) => <BenchLevel row={r} /> },
  { id: "lift", label: "lift over origin", width: "minmax(8rem, 1fr)", cell: (r) => <BenchLift row={r} /> },
  {
    id: "elects",
    label: "elected on",
    width: "minmax(8rem, 1fr)",
    wrap: true,
    cell: (r) => `${r.elects_on ?? PLACEHOLDER}${r.swapped_in.length > 0 ? ` · swapped in ${r.swapped_in.join(", ")}` : ""}`,
  },
  { id: "per-usd", label: "lift / USD", width: "minmax(8rem, 1fr)", cell: (r) => <LiftPerUsd row={r} /> },
  { id: "spent", label: "spent", width: "minmax(14rem, 3fr)", wrap: true, cell: (r) => <Spent row={r} /> },
  { id: "tokens", label: "tokens beside the bill", width: "minmax(12rem, 2fr)", wrap: true, cell: (r) => <Tokens row={r} /> },
  { id: "worked", label: "worked", width: "7rem", align: "end", cell: (r) => fmtDuration(r.worked_s) },
  { id: "calls", label: "calls", width: "5rem", align: "end", cell: (r) => r.calls ?? PLACEHOLDER },
];

type ArmContrast = HeadToHead["contrasts"][number];
type ContrastArm = ArmContrast["a"];

// Two arms of one treatment are apart on their origin alone.
const armLabel = (arm: ContrastArm) =>
  `${arm.optimizer}·${arm.treatment_digest.slice(0, 6)} on ${arm.origin.slice(0, 6)} ×${arm.replicates.length}`;
const armId = (arm: ContrastArm) => `${arm.origin}/${arm.treatment_digest}`;
const contrastId = (c: ArmContrast) => `${armId(c.a)}>${armId(c.b)}`;

const CONTRAST_COLUMNS: readonly Column<ArmContrast>[] = [
  {
    id: "contrast",
    label: "arm b − a",
    width: "minmax(12rem, 2fr)",
    cell: ({ a, b }) => `${armLabel(a)} → ${armLabel(b)}`,
  },
  {
    id: "lift",
    label: "shift, row-clustered",
    width: "minmax(10rem, 2fr)",
    cell: ({ lift }) =>
      lift ? (
        <span className={sideTone(lift.side)}>
          <EstimateText estimate={lift.estimate} />
        </span>
      ) : (
        <span className="l4-dim">under two rows</span>
      ),
  },
  {
    id: "n",
    label: "rows",
    width: "4rem",
    align: "end",
    cell: ({ differences }) => Object.keys(differences).length,
  },
  {
    id: "deff",
    label: "design effect",
    width: "6rem",
    align: "end",
    cell: ({ design_effect }) =>
      design_effect === null ? PLACEHOLDER : design_effect.toFixed(2),
  },
  {
    id: "holm",
    label: "Holm",
    width: "8rem",
    cell: ({ lift }) => fmtPValue(lift?.family?.p_adjusted ?? null),
  },
  {
    id: "bh",
    label: "BH q",
    width: "8rem",
    cell: ({ q_value }) => fmtPValue(q_value),
  },
  {
    id: "guard",
    label: "guard",
    width: "minmax(8rem, 1fr)",
    cell: ({ guard }) => (
      <span className="ev-badges">
        <GuardBadge guard={guard} />
      </span>
    ),
  },
];
