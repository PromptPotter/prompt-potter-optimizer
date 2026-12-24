import type { ReactNode } from "react";
import { Button, CopyButton, Details, FailureLine, Loading, NoRun, ReadState } from "@/components/ui";
import { AuthCore } from "@/components/login/AuthCore";
import { ChatPane } from "@/components/chat/ChatPane";
import { BenchGradeAction } from "@/components/searchpoint/BenchGradeAction";
import { nodeKey } from "@/lib/address";
import { type MeasuredLift, type NodePrompt, type ReadPair, type UnreadPair, READING_STATE_INFO } from "@/lib/api/types";
import { figureOf, interiorNodes, nodeModel, promptFieldLabel, resultOf, runNextStep } from "@/lib/derivations";
import { useConnector } from "@/lib/hooks/useConnector";
import { useCycleEvents } from "@/lib/hooks/useCycleEvents";
import { failureOf, readGap, shownData } from "@/lib/hooks/useRead";
import { useRound } from "@/lib/hooks/useRound";
import { useRunControl } from "@/lib/hooks/useRunControl";
import { useSearchpointCopy } from "@/lib/hooks/useSearchpointCopy";
import { useAuth } from "@/lib/state/auth";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewedCycle, useViewedLineage } from "@/lib/state/lineage";
import { navigate, openWindow, useCheckin, useViewed } from "@/lib/state/workspace";
import { RunSpeed } from "@/components/shell/remote/RunSpeed";
import { LiveSegment } from "./Live";
import { TakeAway } from "./TakeAway";
import { PromptText } from "./PromptText";
import { Lanes, RaceBars, openCandidate } from "./Race";

// What came out, how sure that is, the better prompt, what to do next; while the run works, the race. The one
// window every reader needs, so the one a desk opens with; under a check-in it is the set-up.
export function ResultWindow() {
  const { status } = useAuth();
  const viewed = useViewed();
  const checkin = useCheckin();
  if (status === "unauthed") return <AuthCore />;
  if (checkin !== null) return <ChatPane />;
  if (viewed === null) return status === "loading" ? <Loading /> : <Nothing />;
  return <Run address={viewed.address} />;
}

function Nothing() {
  return (
    <div className="result-empty">
      <p className="hero-line">Your prompt gets some answers wrong. Bring the examples, and a better one comes back.</p>
      <p>A table of questions and right answers is enough: CSV, Excel or JSON, any column names. Twenty rows are a start.</p>
      <Button variant="primary" onClick={() => navigate({ draftId: null })}>Bring your examples</Button>
      <Button variant="ghost" onClick={() => openWindow("runs")}>See the runs</Button>
    </div>
  );
}

function Run({ address }: { address: string }) {
  const { dash, read, isLive } = useViewedDashboard();
  const cycle = useViewedCycle();
  const { treeRead } = useViewedLineage();
  const live = useCycleEvents(address);
  const gap = readGap(read);
  if (!dash) {
    return gap ? <ReadState read={gap} subject="this run" idle={<NoRun />}>{() => null}</ReadState> : <Loading />;
  }
  const standing = cycle?.facts.standing ?? null;
  const { pair, unseen } = resultOf(cycle?.facts);
  const attached = cycle?.state.attached ?? isLive;
  return (
    <div className="result" data-live={isLive || undefined}>
      <div className="result-main">
        {attached && (
          <section className="now" aria-label="What is happening now">
            <LiveSegment notices={live.notices} status={live.status} listening={live.connected} decision={live.decision} />
            <Lanes />
            <RunSpeed />
          </section>
        )}
        {cycle === null ? (
          failureOf(treeRead) ? <FailureLine failure={failureOf(treeRead)} /> : <Loading>Reading what came out…</Loading>
        ) : (
          <>
            <Outcome pair={pair} unseen={unseen} />
            {!attached && <Next address={address} graded={unseen} />}
          </>
        )}
        <section className="result-race">
          <h3>Every candidate <Button variant="ghost" className="more" onClick={() => openWindow("race")}>Compare them all</Button></h3>
          <RaceBars />
          <p className="quiet">Each bar is that candidate on the examples its own round asked. {pair?.state === "read" && "The result above asks both the same ones."}</p>
        </section>
        <StillWrong pair={standing?.vs_origin ?? null} />
        <Strip />
      </div>
      {standing?.selection && standing.selection.round > 0 ? (
        <Better address={address} round={standing.selection.round} arm={standing.selection.key} label={standing.selection.label} says={standing.changes} gain={pair?.state === "read" && pair.headline.side === "above"} copies={attached} />
      ) : (
        <Better address={address} round={0} arm={dash.line.find((a) => a.reading.arm.round === 0)?.reading.arm.key ?? null} label="Your prompt" says="" gain={false} copies />
      )}
    </div>
  );
}

const range = (lift: MeasuredLift) => lift.estimate.band?.replace(/[[\]]/g, "").replace(/,\s/, " to ") ?? null;

// The one result: two shares on one set of examples, then how sure in words, then what kind of examples they are.
function Outcome({ pair, unseen }: { pair: ReadPair | UnreadPair | null; unseen: boolean }) {
  const cycle = useViewedCycle();
  const state = figureOf(cycle, "state");
  const best = cycle?.facts.standing?.selection;
  if (pair === null || pair.state !== "read") {
    return (
      <section className="outcome" aria-label="What came out">
        <p className="hero-line">{state?.value ?? "Starting"}</p>
        <p className="outcome-how">{best?.round === 0 ? "Nothing has beaten your prompt so far." : pair === null ? "No candidate has been compared with your prompt yet." : READING_STATE_INFO[pair.state].sentence}</p>
      </section>
    );
  }
  const { headline, coverage } = pair;
  const { side, flips } = headline;
  const sure =
    side === "above"
      ? "A real gain: even the low end of the range is better."
      : side === "below"
        ? "Worse than your prompt: even the high end of the range is lower."
        : "Not settled: the range still holds zero, so this may be luck.";
  const band = range(headline);
  return (
    <section className="outcome" aria-label="What came out">
      <p className="hero" data-side={side}>
        <span className="hero-was"><span className="sr-only">Your prompt: </span>{headline.rate_a_text}</span>
        <span className="hero-arrow" aria-hidden="true">→</span>
        <span className="hero-now"><span className="sr-only">The best one: </span>{headline.rate_b_text}</span>
      </p>
      <p className="outcome-what">
        {headline.rate_b_text.endsWith("%") ? "right on" : "average score on"} {coverage.scored} examples {unseen ? "the search never saw" : "the search worked with"}
      </p>
      <p className={`outcome-sure is-${side}`}>{sure}</p>
      <p className="outcome-how">
        {headline.estimate.point}{band && `, somewhere from ${band}`} · {flips.gained} now right, {flips.lost} now wrong
      </p>
    </section>
  );
}

// What to do now, the likeliest first; the reason it ended stands over it, in the server's words.
function Next({ address, graded }: { address: string; graded: boolean }) {
  const cycle = useViewedCycle();
  const run = useRunControl();
  const standing = cycle?.facts.standing ?? null;
  const best = standing?.selection && standing.selection.round > 0 ? standing.selection : null;
  const { pair } = resultOf(cycle?.facts);
  const gain = pair?.state === "read" && pair.headline.side === "above";
  const ended = cycle ? runNextStep(cycle.state) : "";
  return (
    <section className="next" aria-label="What to do next">
      {!graded && best && <p className="next-why">These numbers come from examples the search used to choose. The held-back ones say whether the gain is real.</p>}
      <div className="next-acts">
        {best && <CopyBest address={address} at={best} gain={gain} />}
        {!best && run && !run.noneReason && run.action !== "pause" && <Button variant="primary" disabled={run.pending} onClick={run.toggle}>Go on</Button>}
        <BenchGradeAction />
        {best && <TakeAway address={address} />}
        {run?.step && <Button disabled={run.pending} onClick={() => run.step?.(1)}>One more round</Button>}
        {standing?.selection && (
          <Button onClick={() => { openCandidate(standing.selection!); openWindow("steer"); }}>Change it by hand</Button>
        )}
      </div>
      {ended && <Details summary={`Why it stopped: ${cycle?.state.status.label ?? "no word"}`} open={best === null} lazy={() => <p className="next-why">{ended}</p>} />}
      <FailureLine failure={run?.failure ?? null} />
      {run?.noneReason && <p className="next-why">{run.noneReason}</p>}
    </section>
  );
}

// A candidate's prompts as the text a person pastes elsewhere.
const plain = (prompts: Record<string, NodePrompt>): string =>
  Object.values(prompts)
    .flatMap((p) => [...Object.entries(p.fields).flatMap(([k, v]) => (v.trim() ? [`${promptFieldLabel(k)}:\n${v.trim()}`] : [])), ...p.shots])
    .join("\n\n");

function CopyBest({ address, at, gain }: { address: string; at: { round: number; key: string }; gain: boolean }) {
  const prompts = useRound(address, at.round).start(at.key)?.origin_prompts;
  return prompts ? <CopyButton variant="primary" data={plain(prompts)} title="Copy this prompt">Copy the {gain ? "better" : "best"} prompt</CopyButton> : null;
}

// `gain`: the served range says it is better; without that it is the best one so far, no more. `copies`: the
// acts above hold no copy.
function Better({ address, round, arm, label, says, gain, copies }: { address: string; round: number; arm: string | null; label: string; says: string; gain: boolean; copies: boolean }) {
  const now = useRound(address, round);
  const start = useRound(address, 0);
  const copy = useSearchpointCopy({ address, round, arm, label });
  const prompts = arm === null ? null : (now.start(arm)?.origin_prompts ?? null);
  const origin = start.arms.find((a) => a.reading.arm.round === 0)?.prompts ?? null;
  const best = round > 0;
  const title = !best ? "Your prompt" : gain ? "The better prompt" : "The best prompt so far";
  return (
    <section className="better" aria-label={title}>
      <header className="better-head">
        <h3>{title}</h3>
        {arm !== null && <Button variant="ghost" className="more" onClick={() => openCandidate({ round, key: arm })}>{best ? `Why ${label} leads` : "Look closer"}</Button>}
        {prompts && copies && <CopyButton data={plain(prompts)} title="Copy the prompt">Copy</CopyButton>}
      </header>
      {best && says && <p className="better-says">{says}</p>}
      <FailureLine failure={failureOf(now.read) ?? copy.cellsFailure} />
      {prompts ? <PromptText prompts={prompts} before={best ? origin : null} /> : !failureOf(now.read) && <Loading />}
    </section>
  );
}

function StillWrong({ pair }: { pair: ReadPair | UnreadPair | null }) {
  if (pair?.state !== "read") return null;
  const { gained, lost, unchanged } = pair.headline.flips;
  return (
    <button type="button" className="go" onClick={() => openWindow("rows")}>
      <span><strong>{gained}</strong> fixed, <strong>{lost}</strong> broken, {unchanged} as before, on the search’s own examples</span>
      <span className="go-to">See the examples</span>
    </button>
  );
}

// The steps from question to answer, each a door to its prompt and knobs.
function Strip() {
  const setup = shownData(useConnector());
  const nodes = interiorNodes(setup?.view);
  if (!setup || nodes.length === 0) return null;
  const step = (id: string, scope: "target" | "optimizer", label: ReactNode, sub: string) => (
    <button key={id} type="button" className="step" onClick={() => openWindow("node", nodeKey({ scope, id }))}>
      <span className="step-name">{label}</span>
      {sub && <span className="step-sub">{sub}</span>}
    </button>
  );
  return (
    <section className="strip" aria-label="The pipeline">
      <h3>From question to answer <Button variant="ghost" className="more" onClick={() => openWindow("nodes")}>Whole pipeline</Button></h3>
      <div className="strip-row">
        <span className="strip-end">question</span>
        {nodes.map((n) => step(n.id, "target", n.id, nodeModel(setup.node_config_schema, n.id)))}
        <span className="strip-end">answer</span>
      </div>
    </section>
  );
}
