import { Fragment, useEffect, useId, useRef, useState } from "react";
import {
  type Refusal,
  type SetupStep as Step,
  BACKEND_REACHABILITY_INFO,
  LAUNCH_REFUSAL_LABELS,
  STEER_OUTSIDE_INFO,
} from "@/lib/api/types";
import { read } from "@/lib/api/reads";
import { wordKeys } from "@/lib/api/words";
import { ELAPSED_TICK_MS } from "@/lib/cadence";
import { useConnector } from "@/lib/hooks/useConnector";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import type { BlockItem } from "@/lib/state/chat-thread";
import { useCheckinSubject, useIngest } from "@/lib/state/ingest-flow";
import { useAuth } from "@/lib/state/auth";
import { useViewedCycle } from "@/lib/state/lineage";
import { arrange, useViews } from "@/lib/state/workspace";
import { familiesNamed } from "@/components/shell/families";
import { Composer } from "@/components/chat/Composer";
import { useThreadFollow } from "@/components/chat/Thread";
import {
  Button,
  FailureLine,
  Loading,
  Said,
  usePress,
} from "@/components/ui";
import { DatasetPreview } from "./DatasetPreview";
import { SetupFields, patchAt, stepAnswer, type Commit } from "./SetupFields";
import { ComposerTools } from "./ComposerTools";
import { GoalStep } from "./GoalStep";
import { SetupStep } from "./SetupStep";
import { PipelineSetupSection, pipelineLabel } from "./PipelineSetupSection";
import { OptimizerSetupSection } from "./OptimizerSetupSection";
import { PipelineDependencies } from "./PipelineDependencies";
import { OriginCheckinPanel } from "./OriginCheckinPanel";
import { DatasetPickList } from "./DatasetPickList";
import { RootsEditor } from "./RootsEditor";
import { ScoringSection, scoringAnswer } from "./ScoringSection";

function CheckinLoadingWindow() {
  const [secs, setSecs] = useState(0);
  useEffect(() => {
    const id = setInterval(() => setSecs((s) => s + 1), ELAPSED_TICK_MS);
    return () => clearInterval(id);
  }, []);
  return (
    <p role="status" aria-live="polite">
      Check-in agent setting up · the check-in model · {secs}s
      {/* The resolve is one blocking call, and a server-side repair retry can push it past a minute. */}
      {secs >= 45
        ? " — the model is slow right now; this can take a couple of minutes. I’ll flag it if the response comes back thin."
        : null}
    </p>
  );
}

// React writes `open` only when the PROP changes, so a poll tick leaves a hand-opened list alone.
function EntryList({ open }: { open: boolean }) {
  const follow = useThreadFollow();
  const drafts = useRegistry().unstarted;
  // What a fresh campaign starts from, read only while the list is on screen: a run viewed never
  // waits on, or polls, them. The open check-ins are the registry's unstarted campaigns.
  const datasets = useRead(read("datasets"));
  const count = (n: number, noun: string) => `${n} ${noun}${n === 1 ? "" : "s"}`;
  const listed = readyData(datasets)?.datasets;
  return (
    <details
      open={open}
      onToggle={(e) => {
        if (e.currentTarget.open) follow.hold();
      }}
    >
      <summary>
        Start a campaign —{" "}
        {drafts.length > 0 ? `${count(drafts.length, "open check-in")} · ` : ""}
        {listed ? count(listed.length, "dataset") : "datasets"}
      </summary>
      <DatasetPickList drafts={drafts} datasets={datasets} />
    </details>
  );
}

function SetupBlocks() {
  const flow = useIngest();
  const { phase } = flow;
  return (
    <>
      {phase.stage === "uploading" ? (
        <p role="status" aria-live="polite">
          Parsing your file…
        </p>
      ) : null}
      {phase.stage === "reopening" && flow.readFailure === null ? (
        <Loading>Reading your check-in…</Loading>
      ) : null}
      <FailureLine failure={flow.readFailure} lead="Could not read this check-in." />
      {phase.stage === "checkin" ? <CheckinLoadingWindow /> : null}
      {phase.stage === "collision" ? (
        <CollisionCard existingSlug={phase.existingSlug} suggestedSlug={phase.suggestedSlug} />
      ) : null}
      {/* Review prints its refusal beside Start; every other stage prints it here. */}
      {phase.stage === "ready" ? <ReadyBlock /> : <FailureLine failure={flow.failure} />}

      {phase.stage === "awaiting-context" ? (
        <div role="note">
          <p>
            Cover what each row means, what counts as a correct answer, and any rules or edge
            cases the model must respect — a few sentences is plenty.
          </p>
          {!flow.inputText.trim() ? (
            <ProposeFromRows refusal={flow.served?.turn_refusal ?? null} onPropose={flow.submitContext} />
          ) : null}
        </div>
      ) : null}
    </>
  );
}

// A paid turn reads its own refusal off the draft's read, as Start reads its: refused, it is disabled beside why.
export function ProposeFromRows({ refusal, onPropose }: { refusal: Refusal | null; onPropose: () => void }) {
  return (
    <>
      <Button onClick={onPropose} disabled={refusal !== null}>
        Propose it from your files
      </Button>
      <RefusedBeside refusal={refusal} />
    </>
  );
}

// A paid turn's refusal beside the button it disables: its sentence, then its doors.
function RefusedBeside({ refusal }: { refusal: Refusal | null }) {
  if (refusal === null) return null;
  return (
    <>
      <Said tone="warn" label={refusal.message} />
      <RefusalDoors refusal={refusal} />
    </>
  );
}

// The pages a refusal's acts read (its doors: an issue tracker, a profile), each a link.
function RefusalDoors({ refusal }: { refusal: Refusal }) {
  const doors = refusal.next_acts.filter((a) => /^https?:\/\//.test(a.reads));
  return doors.map((a, i) => (
    <Fragment key={a.reads}>
      {i > 0 ? " · " : " "}
      <a href={a.reads} target="_blank" rel="noreferrer">
        {a.reads}
      </a>
    </Fragment>
  ));
}

// The check-in's own blocks; the pane mounts them only while a check-in is the subject.
export function useIngestItems(threadEmpty: boolean): { head: BlockItem[]; tail: BlockItem[] } {
  const flow = useIngest();
  const { status } = useAuth();
  // An anon page mounts no entry, so it reads nothing for one (I5).
  const head: BlockItem[] =
    flow.phase.stage === "idle" && status !== "unauthed"
      ? [
          {
            id: "ingest-entry",
            kind: "block",
            node: <EntryList open={threadEmpty} />,
          },
        ]
      : [];
  const tail: BlockItem[] = [
    { id: "ingest-setup", kind: "block", node: <SetupBlocks /> },
  ];
  return { head, tail };
}

// Off a check-in a file opens a fresh one, and text is command words: the view labels it names open.
export function IngestComposer() {
  const flow = useIngest();
  const subject = useCheckinSubject();
  const views = useViews();
  const [words, setWords] = useState("");
  const onRun = subject === null;
  const cycle = useViewedCycle();
  const asking = !onRun && flow.asksTask;
  // One act: the views named open beside what is open, newest last, each once.
  const say = () => {
    const named = familiesNamed(words);
    if (named === null) return;
    arrange([...views.map((v) => v.family).filter((f) => !named.includes(f)), ...named]);
    setWords("");
  };
  return (
    <Composer
      value={onRun ? words : asking ? flow.inputText : ""}
      onChange={onRun ? setWords : flow.setInputText}
      onSubmit={onRun ? say : flow.submitContext}
      canSend={onRun || asking}
      placeholder={onRun ? "View name or file…" : asking ? "Describe the task…" : "Drop your files…"}
      onFiles={flow.attachFiles}
      accept=".md,text/*,.csv,.tsv,.tab,.txt,.json,.jsonl,.ndjson,.xlsx,.xlsm,text/csv,application/json"
      attachLabel="Attach files: your rows, and anything that says how the task is done"
      attachDisabled={flow.busy}
      tools={<ComposerTools />}
      // An open setup holds the step among its own.
      under={
        !onRun && flow.served ? null : (
          <div className="chat-goal">
            <GoalStep goal={onRun ? (cycle?.facts.goal ?? null) : flow.goal} setGoal={onRun ? null : flow.setGoal} />
          </div>
        )
      }
    />
  );
}

function ReadyBlock() {
  const flow = useIngest();
  const blockersId = useId();
  const notice = readyData(useRead(read("machine-status")))?.notice ?? null;
  const { served } = flow;
  const draft = served?.draft ?? null;
  // The draft's pipeline as every section under it reads it: the connector read.
  const pipeline = shownData(useConnector());
  // The probe the run control reads, on the connector this draft would launch.
  const health = readyData(
    useRead(draft ? read("backend-health", { backend_id: draft.pipeline.connector }) : null),
  );
  // An origin with gaps mints nothing, so no preview of its Start is asked for.
  const previewed = useRead(
    draft?.readiness.complete ? read("draft-start-preview", { draft_id: draft.draft_id }) : null,
  );
  const start = readyData(previewed);
  // Start sits right below the refusal, so scrolling to it shows both.
  const startRef = useRef<HTMLButtonElement>(null);
  const failure = flow.failure;
  const starting = usePress(() => flow.startFromReady(start?.press?.payers ?? null));
  useEffect(() => {
    if (failure) startRef.current?.scrollIntoView({ block: "nearest" });
  }, [failure]);
  if (served === null || draft === null) return null;
  const turn = served.resolution;
  const { complete: ready, gaps } = draft.readiness;
  const refusal = start?.refusal ?? null;
  // Narrowed as `useIngestFlow` narrows a collision's facts: `details` is the refusal's, by name.
  const refusalReason = wordKeys(LAUNCH_REFUSAL_LABELS).find((r) => r === refusal?.details.reason);
  const backend = health === null || health.status === "live" ? null : BACKEND_REACHABILITY_INFO[health.status];
  const blocked = !ready || refusal !== null;
  const offered = [...draft.proposals, ...turn.raised];
  // A gap a proposal above answers is settled there, by its Apply: its step stays closed.
  const gapped = new Set<Step | null>(gaps.filter((g) => !offered.some((o) => o.field === g.field)).map((g) => g.step));
  if (refusal?.next_acts.some((act) => act.field.startsWith("config.pipeline_overlay."))) gapped.add("pipeline");
  const { data, run = [] } = draft.setup;
  const { fork } = draft;
  const steer = fork === null || fork.steer === "clean" ? null : STEER_OUTSIDE_INFO[fork.steer];
  const { roots } = draft.held.start;
  const commit: Commit = (path, value) => flow.applyPatch(patchAt(path, value));

  return (
    <div className="chat-msg ai">
      {turn.degraded_cause || served.turn_owed ? (
        <p role="status">
          {turn.degraded_cause ? `The check-in came back degraded — ${turn.degraded_cause}` : "The check-in set nothing up"}. Re-run
          it, or adjust the setup below by hand before starting.{" "}
          <button type="button" disabled={flow.busy || served.turn_refusal !== null} onClick={flow.rerunCheckin}>
            {flow.busy ? "Re-running…" : "Re-run check-in"}
          </button>
          <RefusedBeside refusal={served.turn_refusal} />
        </p>
      ) : null}

      {!ready || offered.length > 0 || Boolean(turn.last_resolution?.questions.length) ? (
        <OriginCheckinPanel lastResolution={turn.last_resolution} raised={offered} />
      ) : null}

      {/* The backbone leads: its knobs and prompts frame every step after it. */}
      <SetupStep
        step="optimizer"
        answer={roots.length > 0 ? roots.map((r) => r.label).join(" vs ") : (pipeline?.optimizer ?? null)}
        gapped={gapped}
      >
        <OptimizerSetupSection picks={fork === null} />
        {pipeline && fork === null && (
          <RootsEditor
            held={draft.held}
            onEdit={flow.applyPatch}
            base={pipeline.optimizer}
            setup={pipeline.optimizer_setup}
            previewed={previewed}
          />
        )}
      </SetupStep>

      {data && (
        <SetupStep step="data" answer={stepAnswer(data)} gapped={gapped}>
          <SetupFields rows={data} onCommit={commit} />
          <DatasetPreview held={draft.held} />
        </SetupStep>
      )}

      <GoalStep goal={flow.goal} setGoal={flow.setGoal} gapped={gapped} />

      <SetupStep step="scoring" answer={scoringAnswer(draft)} gapped={gapped}>
        <ScoringSection draft={draft} onCommit={commit} />
      </SetupStep>

      <SetupStep step="pipeline" answer={pipelineLabel(draft)} gapped={gapped}>
        <PipelineSetupSection draft={draft}>
          <PipelineDependencies draft={draft} />
        </PipelineSetupSection>
      </SetupStep>

      <SetupStep step="run" answer={draft.bounds} gapped={gapped}>
        <SetupFields rows={run} about={start?.about} onCommit={commit} />
      </SetupStep>

      {/* A disabled button carries no tooltip on touch, so the reason must be text on the page. */}
      {blocked ? (
        <ul id={blockersId}>
          {gaps.map((g) => (
            <li key={g.field}>{g.hint}</li>
          ))}
          {refusal ? (
            <li>
              {refusalReason === undefined ? (
                <Said tone="warn" label={refusal.message} />
              ) : (
                <Said tone="warn" label={LAUNCH_REFUSAL_LABELS[refusalReason]} detail={refusal.message} />
              )}
              <RefusalDoors refusal={refusal} />
            </li>
          ) : null}
        </ul>
      ) : null}

      {fork && steer ? (
        <Said
          tone={steer.tone}
          label={steer.title}
          detail={`${steer.detail} Permitted — ${Object.entries(fork.permitted).map(([node, models]) => `${node}: ${models.join(", ")}`).join(" · ") || "no model on any node"}.`}
        />
      ) : null}
      {notice ? <Said tone={notice.tone} label={notice.label} detail={notice.detail} /> : null}
      {backend ? <Said tone={backend.tone} label={backend.label} /> : null}
      {start?.warns ? <p><Said tone="warn" label={start.warns} /></p> : null}

      <FailureLine failure={failure} />

      {/* `saving` never disables Start: that would eat the tap whose blur committed the field. */}
      <button
        ref={startRef}
        type="button"
        className="chat-cta-btn"
        disabled={blocked || flow.busy || !start?.press}
        aria-describedby={blocked ? blockersId : undefined}
        {...starting}
      >
        {flow.busy
          ? "Starting…"
          : flow.saving
            ? "Saving…"
            : roots.length > 1
              ? `Start ${roots.length} roots`
              : fork ? "Start the fork" : "Start campaign"}
      </button>
    </div>
  );
}

function CollisionCard({ existingSlug, suggestedSlug }: { existingSlug: string; suggestedSlug: string }) {
  const flow = useIngest();
  return (
    <div className="chat-msg ai" role="group" aria-label="Dataset name already exists">
      <p>
        You already have a dataset named <strong>{existingSlug}</strong>. What would you like to do?
      </p>
      <p>
        <button type="button" onClick={flow.useExistingFromCollision}>
          Use existing → new campaign
        </button>{" "}
        <button type="button" onClick={flow.saveAsNew}>
          Save as new ({suggestedSlug})
        </button>{" "}
        <button type="button" onClick={flow.cancelCollision}>
          Cancel
        </button>
      </p>
    </div>
  );
}
