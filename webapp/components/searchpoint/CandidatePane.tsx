import { useContext, useMemo, useState, type ReactNode } from "react";
import { ActButton, ActItem, useActs } from "@/components/act/ActMenu";
import { ForkPress } from "@/components/act/ForkPress";
import { SamplesPane } from "@/components/measurements/SamplesPane";
import { CopyItem, Empty, EstimateText, FailureLine, MenuGroup, MenuItem, Pane, ReadState, Said, Select, Standing, Term, Toolbar, ToolbarSpacer } from "@/components/ui";
import { cycleIn, nodeThing, roundThing } from "@/lib/address";
import { READING_STATE_INFO, VERIFY_STRATEGY_LABELS, type ArmReading, type Candidate, type Check, type ServedArm } from "@/lib/api/types";
import { candidateName, COPY_WITHOUT_CELLS, CROWN, liftOf, searchpointCopyChoices } from "@/lib/derivations";
import { PLACEHOLDER, sideTone } from "@/lib/format";
import { useCandidate } from "@/lib/hooks/useCandidate";
import { useCells } from "@/lib/hooks/useCells";
import { useAgainst, useComparables } from "@/lib/hooks/useComparables";
import { useFork } from "@/lib/hooks/useFork";
import { useNewCandidate } from "@/lib/hooks/useNewCandidate";
import { failureOf, shownData } from "@/lib/hooks/useRead";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useSteps } from "@/lib/hooks/useSteps";
import { useViewedCycle } from "@/lib/state/lineage";
import { useDragged } from "@/lib/state/new-candidate";
import { choose, NONE_VIEWED, usePick, useViewed } from "@/lib/state/workspace";
import { CandidateElements, rowsOf, useDrawn } from "./CandidateElements";
import { ElementBox } from "./ElementBox";
import { KeptPath } from "./KeptPath";
import { MoreFigures } from "./MoreFigures";
import { NewCandidate } from "./NewCandidate";
import { Part } from "./Part";
import { RoundFlips, SubjectFlips } from "./SubjectFlips";

const NONE_YET = <Empty>No candidate here yet.</Empty>;

// THE reading of one candidate, by its address, none for the best so far: the path to it, why it stands, its settings and
// its prompt with what changed against any other one marked, its answers, its fork and its checks. Of the one *node* of it,
// that node alone, as it stands.
export function CandidatePane({ of, node }: { of: string; node?: string }) {
  const { cycle, dash, read, line, round, arm, parent, start } = useCandidate(of);
  const own = line?.reading.arm ?? null;
  const best = line !== null && line.address === dash?.selected?.address;
  const standing = useViewedCycle()?.facts.standing ?? null;
  const origin = dash?.rounds.find((r) => r.round === 0)?.health.origin;
  const { ids } = useSteps("target", cycle);
  const comparables = useComparables(cycle);
  const others = [
    { value: "", label: "nothing" },
    ...comparables.flatMap(({ group, alike, of: each }) =>
      each.flatMap(({ address, label }) =>
        alike && address !== line?.address ? [{ value: address, label: address === parent ? `${label}, its parent` : label, group }] : [],
      ),
    ),
  ];
  // The best against the start, any other against the one it was made from, until a person asks for one that is here.
  const [held, hold] = useState<string | null>(null);
  const asked = others.find((o) => o.value === held)?.value ?? (node ? "" : best ? start : parent);
  const against = useAgainst(cycle, arm, asked);
  const cut = cycle && own ? { address: cycle, round: own.round, candidate_id: own.key } : null;
  const fork = useFork(cut);
  const preset = cycle && own ? { address: cycle, candidateId: own.key, round: own.round, scope: "cycle" as const } : null;
  const { read: cellsRead } = useCells(preset);
  const measured = shownData(cellsRead)?.cells;
  const copies = useMemo(() => (arm ? searchpointCopyChoices(arm, measured ?? []) : []), [arm, measured]);
  const acts = useActs({ subject: cycle });
  const verify = line?.acts.find((act) => act.kind === "verify-candidate");
  const [making, setMaking] = useState(false);
  const next = useNewCandidate();
  const dragged = useDragged();
  const { stands } = useContext(Standing);
  const tray = (making || dragged || !!next?.taken.length) && !stands("new");
  return (
    <Pane
      name={
        line && own && cycle && (
          <>
            {node && <span className="text-dim">{node} ›</span>} <Name line={line} cycle={cycle} best={best} />
          </>
        )
      }
      actions={
        cut && (
          <ForkPress
            ask={cut}
            hint="Set up a run that starts from this candidate: review or edit its evolved prompt, node config and run limits, then Start it. Edits are optional."
          >
            Steer &amp; fork
          </ForkPress>
        )
      }
      menu={
        arm && (
          <>
            {verify && <ActItem act={verify} press={acts.press} />}
            {next && <MenuItem onClick={() => setMaking(true)}>Put a new candidate together</MenuItem>}
            <MenuGroup label="Copy">
              {copies.map(({ key, label, data }) => <CopyItem key={key} data={data}>{label}</CopyItem>)}
            </MenuGroup>
          </>
        )
      }
      read={read}
      subject="the candidate"
      unasked={NONE_VIEWED}
    >
      {line === null || cycle === null ? (
        NONE_YET
      ) : (
        <ReadState
          read={round.read}
          subject="the candidate"
          idle={NONE_YET}
          empty={() =>
            arm ? null : (
              <p className="detail-note">
                {round.unfiled ? "Scoring in progress: what it is and its numbers appear as its answers land." : "Round file not yet on disk."}
              </p>
            )
          }
        >
          {() =>
            arm && (
              <div className="stack-10">
                {!node && (
                  <>
                    <KeptPath line={dash?.line ?? []} at={line.address} best={dash?.selected?.address ?? null} />
                    <div className="candidate-why">
                      <Why reading={arm.reading} /> <RoundFlips reading={arm.reading} />
                      {own?.round === 0 && origin && <Said {...origin} />}
                    </div>
                    <Checks of={line} cycle={cycle} />
                  </>
                )}
                <FailureLine failure={acts.failure} />
                <FailureLine failure={fork.failure} lead="fork:" />
                <FailureLine failure={failureOf(cellsRead)} lead={COPY_WITHOUT_CELLS} className="detail-note" />
                <Toolbar className="candidate-bar">
                  {node && <span className="text-dim-sm">{fork.open && "A change here opens as a fork; nothing runs before its Start."}</span>}
                  <ToolbarSpacer />
                  <label className="against">
                    marked against{" "}
                    <Select value={asked} options={others} onChange={hold} />
                  </label>
                </Toolbar>
                <CandidateElements
                  key={line.address}
                  cycle={cycle}
                  arm={arm}
                  against={against}
                  node={node}
                  onEdit={fork.open ? (id, edit) => void fork.open?.(edit, nodeThing({ scope: "target", id })) : undefined}
                />
                {/* Its answers are what its last step says. */}
                {(!node || node === ids.at(-1)) && (
                  <section className="stack-6" aria-label="Output">
                    <h3 className="text-title-xs">Output</h3>
                    {!node && <MoreFigures reading={arm.reading} round={dash?.rounds.find((r) => r.round === own?.round) ?? null} standing={best ? standing : null} />}
                    <Part key={line.address} label="Answers" beside={<span className="text-dim-xs">{answered(arm.reading)}</span>} opens={node !== undefined || of !== ""}>
                      <SubjectFlips of={line.address} />
                      <SamplesPane preset={preset!} />
                    </Part>
                  </section>
                )}
                {tray && <NewCandidate />}
              </div>
            )
          }
        </ReadState>
      )}
      {acts.dialog}
    </Pane>
  );
}

// One element of the chosen candidate, or of the best, in a box of its own.
export function ElementPane({ of }: { of: string }) {
  const { cycle, line, read, arm, start } = useCandidate(usePick() ?? "");
  const key = of.slice(of.indexOf(".") + 1);
  return (
    <Pane name={line && <>{`${candidateName({ ...line.reading.arm, address: line.address })} ›`} <span className="text-dim">{key.replaceAll("_", " ")}</span></>} read={read} subject="the candidate" unasked={NONE_VIEWED}>
      {cycle && arm ? <OneElement key={arm.address} cycle={cycle} arm={arm} start={start} of={of} /> : NONE_YET}
    </Pane>
  );
}

function OneElement({ cycle, arm, start, of }: { cycle: string; arm: ServedArm; start: string; of: string }) {
  const drawn = useDrawn(cycle, arm);
  const against = useAgainst(cycle, arm, start);
  const row = rowsOf(drawn.run, arm.address, against?.changes ?? []).find((r) => r.id === of);
  return row ? <ElementBox row={row} drawn={drawn} alone /> : <Empty>{`${arm.reading.arm.label} has no such element.`}</Empty>;
}

// Its round, pressed, or its campaign where that is another one; then its own name.
function Name({ line: { address, reading }, cycle, best }: { line: Candidate; cycle: string; best: boolean }) {
  const { round } = reading.arm;
  const foreign = useViewed()?.address !== cycle;
  const campaign = useEntry(cycleIn(cycle).split("::")[0] ?? null);
  return (
    <>
      {foreign ? (
        <span className="text-dim">{campaign?.label ?? cycle} ›</span>
      ) : (
        !best &&
        round > 0 && (
          <button type="button" className="quiet-btn" onClick={() => choose(roundThing(cycle, round))}>
            Round {round} ›
          </button>
        )
      )}
      {candidateName({ ...reading.arm, address })}
      {best && ` ${CROWN} the best prompt`}
    </>
  );
}

const answered = ({ own, samples }: ArmReading) => own?.fitness && `${own.fitness.point} on ${samples.scored ?? own.n} questions`;

// Why it won its round or did not, as served; behind the mark, how far that difference reaches.
function Why({ reading: { why, vs_reference } }: { reading: ArmReading }) {
  const paired = liftOf(vs_reference);
  if (!why) return null;
  return (
    <p>
      {why}{" "}
      {paired && (
        <Term
          content={
            <>
              The difference, question by question, is <EstimateText estimate={paired.estimate} />
              <span className={sideTone(paired.side)}>, {paired.verdict}</span>. Both answered the same questions, so how hard each one is
              falls out of it; the range is where it may really lie.
            </>
          }
        />
      )}
    </p>
  );
}

// The passes it took beside its rounds. Its figures are the run's own, its test set's among them once read.
function Checks({ of: { verify, bench, acts }, cycle }: { of: Candidate; cycle: string }) {
  const testing = bench?.state === "done" ? null : bench;
  const stop = acts.find((act) => act.kind === "verify-candidate")?.stops;
  if (!verify && !testing) return null;
  return (
    <div className="inspector-body">
      <CheckFact k="verify" check={verify} hint="On training questions its rounds never measured." />
      {stop && <ActButton act={stop} subject={cycle} />}
      <CheckFact
        k="test set"
        check={testing}
        hint="This same candidate on the test set, which no round of the search ever read, so no candidate was chosen on it. Other questions than its training level's, so the two are not differenced. Its lift is against the start, not the adopted."
      />
    </div>
  );
}

// A pass beside its rounds: in flight, read, or failed as its served row words it (a fault sounds, any other
// reason stays quiet).
function CheckFact({ k, check, hint }: { k: string; check: Check | null; hint: string }) {
  if (check == null) return null;
  const { failed_as: failed, level, reading, rows, scored, state } = check;
  if (failed != null) {
    const { label, sentence, fault } = READING_STATE_INFO[failed];
    return <Fact k={k} hint={hint} v={<Said tone={fault ? "danger" : "quiet"} label={label} sub={sentence} />} />;
  }
  if (state === "running") {
    return <Fact k={k} hint={hint} v={`${level?.point ?? PLACEHOLDER} so far · ${scored} of ${rows} scored`} />;
  }
  const verify = reading && "fresh" in reading ? reading : null;
  const v = (
    <>
      {level === null ? PLACEHOLDER : <EstimateText estimate={level} />} of {scored}
      {verify && ` ${VERIFY_STRATEGY_LABELS[verify.strategy]}`}
      {verify?.held != null && (
        <span className={sideTone(verify.held ? "above" : "below")}> — {verify.held ? "held" : "dropped"} ({verify.fitness_difference?.point ?? PLACEHOLDER})</span>
      )}
    </>
  );
  return <Fact k={k} hint={hint} v={v} />;
}

const Fact = ({ k, v, hint }: { k: string; v: ReactNode; hint: string }) => (
  <div className="inspector-row">
    <span className="inspector-key">{k}</span>
    <Term className="inspector-val" content={hint}>
      {v}
    </Term>
  </div>
);
