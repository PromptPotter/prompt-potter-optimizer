import { Axis, Button, Copy, Failure, Fold, Line, Lines, Plain, Reading, Said, Section, Sheet, Text, useOpen } from "@/components/ui";
import { commands } from "@/lib/api";
import { CAP_AXIS_INFO, PHASE_DOING_WORDS, RUN_PHASE_INFO, STOP_REASON_PLAIN_WORDS } from "@/lib/api/types";
import { capText, refusalText, stopStep } from "@/lib/refusal";
import { useCommand } from "@/lib/hooks/useCommand";
import { useCycleEvents } from "@/lib/hooks/useCycleEvents";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { go, patch, useAddress } from "@/lib/nav";
import { ago, clock, count, secs, versionName } from "@/lib/format";
import { fieldsOf, movedOf, promptText, useAlong } from "@/lib/prompt";
import { below, leaderOf, resultOf, useRun } from "@/lib/state/run";
import { Notices } from "./Runs";
import { Verdict, sideTone } from "./Verdict";
import { Race } from "./Versions";

function Result() {
  const run = useRun();
  const { pair, unseen } = resultOf(run);
  const live = run.dash?.live === true;
  const leader = leaderOf(run);
  if (pair?.state !== "read") {
    const own = leader?.facts.reading.own?.fitness ?? null;
    if (own === null) return null;
    return (
      <div>
        <div className="result">
          <div>
            <span className="giant">{own.point}</span>
            <span className="quiet">your prompt{own.n !== null && `, right on ${count(own.n, "example")}`}</span>
          </div>
        </div>
        <Axis est={own} span={[0, 1]} />
        {!live && pair && leader?.facts.standing !== "origin" && <Verdict pair={pair} />}
      </div>
    );
  }
  const h = pair.headline;
  const tone = sideTone(pair);
  return (
    <section aria-label="Result">
      <div className="result">
        <div>
          <span className="giant was">{h.rate_a_text}</span>
          <span className="quiet">your prompt</span>
        </div>
        <div>
          <span className={tone === "gain" ? "giant gain" : "giant"}>{h.rate_b_text}</span>
          <span className="quiet">{live ? "best so far" : "this prompt"}</span>
        </div>
      </div>
      <p>
        Right on {count(pair.coverage.shared, "example")} {unseen ? "the search never saw." : "it was tried on."}
      </p>
      <Verdict pair={pair} />
    </section>
  );
}

/** What the run is doing, or why it is not: one line, its next step on it. */
function State() {
  const run = useRun();
  const { status, stop, admission } = run.cycle.state;
  const { dash } = run;
  const said = run.cycle.said;
  const info = RUN_PHASE_INFO[status.run_phase];
  const refused = admission.refused_with ? refusalText(admission.refused_with) : null;
  const rounds = dash?.caps.caps.find((c) => c.axis === "rounds");
  if (dash?.held_call) return <Said {...dash.held_call} />;
  if (dash && info.walks) {
    return (
      <div role="status">
        <p>
          <strong>{PHASE_DOING_WORDS[dash.phase]}</strong>
        </p>
        {rounds?.fill != null && (
          <span className="bar" aria-hidden="true">
            <i style={{ transform: `scaleX(${rounds.fill})` }} />
          </span>
        )}
        <p className="quiet num">
          {dash.round > 0 ? `Round ${dash.round}` : "Before round 1"}
          {rounds?.armed != null && ` of ${rounds.armed}`}
          {dash.round > 0 && run.cycle.facts.standing?.worked_s != null && `, begun after ${secs(run.cycle.facts.standing.worked_s)}`}
        </p>
        {dash.said && <Said {...dash.said} />}
        {dash.backpressure && <Said tone="warn" label={dash.backpressure.detail} />}
        {run.cycle.state.stop && <p className="quiet">{dash.pausing_note}</p>}
      </div>
    );
  }
  if (said && status.run_phase !== "terminal") return <Said {...said} />;
  if (status.tone === "warn" || status.tone === "danger")
    return (
      <Said
        tone={status.tone}
        label={stop?.stop_reason ? STOP_REASON_PLAIN_WORDS[stop.stop_reason] : status.label}
        sub={stop ? stopStep(stop, admission.stop_acts) : null}
        detail={[stop?.said, refused].filter(Boolean).join("\n") || null}
      />
    );
  return (
    <div role="status">
      <p className="quiet">
        {status.glyph} {status.run_phase === "terminal" ? "Finished" : status.label}
        {stop?.at ? ` ${ago(stop.at)}` : ""}
        {refused ? `. ${refused}` : ""}
      </p>
    </div>
  );
}

function Facts() {
  const run = useRun();
  const open = useOpen();
  const s = run.cycle.facts.standing;
  const usd = run.dash?.caps.caps.find((c) => c.axis === "usd");
  const spent = usd?.lines.find((l) => l.key === "used")?.label ?? run.cycle.figures.find((f) => f.key.startsWith("spend"))?.value;
  return (
    <nav className="runfacts num" aria-label="What is behind it">
      <a {...open("versions")}>
        {s && s.candidates_tested > 0 ? `${count(s.candidates_tested, "version")} tried` : "Versions"}
        {s && s.improved > 0 && `, ${s.improved} better`}
      </a>
      <a {...open("examples")}>Examples</a>
      <a {...open("money")}>
        {spent ?? "Money"}
        {usd?.armed != null && ` of ${capText(CAP_AXIS_INFO.usd, usd.armed)}`}
      </a>
      <a {...open("pipeline")}>How it works</a>
    </nav>
  );
}

function Prompt() {
  const run = useRun();
  const open = useOpen();
  const leader = leaderOf(run);
  const { along, read } = useAlong(run, leader);
  if (!leader) return null;
  if (along === null) return <Reading read={read} what="the prompt">{() => null}</Reading>;
  const whole = fieldsOf(along);
  const grew = (f: (typeof whole)[number]) => f.steps.some((s) => s.text !== f.steps[0]?.text);
  // What the search changed comes first: it is what the reader paid for. The copy keeps the prompt's own order.
  const fields = [...whole.filter(grew), ...whole.filter((f) => !grew(f))];
  const moved = movedOf(along);
  const nodes = new Set(fields.map((f) => f.node));
  const added = along.length > 1;
  return (
    <Section title={added ? "The prompt" : "Your prompt"}>
      {added && <p className="quiet">Underlined: added by the search. Press it to see why.</p>}
      <div className="stack doc">
        {fields.map((f, i) => (
          <div key={f.id} className={added && !grew(f) ? "kept" : undefined}>
            {added && !grew(f) && (i === 0 || grew(fields[i - 1]!)) && <h3>As you gave it</h3>}
            {nodes.size > 1 && fields[i - 1]?.node !== f.node && <h4>{f.node}</h4>}
            <h4 className="quiet">{f.label}</h4>
            {f.field === "shots" ? <Plain text={f.steps.at(-1)?.text ?? ""} /> : <Text steps={f.steps} />}
          </div>
        ))}
        {moved.length > 0 && (
          <Lines label="Settings that changed">
            {moved.map((m) => (
              <Line key={m.id} title={m.id} sub={`was ${m.was}`} value={m.now} to={["version", m.version]} />
            ))}
          </Lines>
        )}
        {run.may("fork-cycle") && (
          <p>
            <a className="btn" {...open("write", below(leader.address))}>
              Change it by hand
            </a>
          </p>
        )}
      </div>
    </Section>
  );
}

/** What a running run says of its round, and the choice it waits for: it asks nothing more until that is answered. */
function Asks() {
  const run = useRun();
  const { at } = useAddress();
  const { notices, decision } = useCycleEvents(at === null ? run.address : null);
  const cmd = useCommand<string>("decision", run.address);
  return (
    <>
      {decision && (
        <Section title="It waits for you">
          <p>{decision.lead}</p>
          {decision.facts.map((f) => (
            <Said {...f} key={f.key} />
          ))}
          {decision.reasons.map((r) => (
            <p key={r} className="quiet">
              {r}
            </p>
          ))}
          <div className="acts">
            {decision.actions.map((a) => (
              <Button
                key={a.label}
                main={a.variant === "primary"}
                danger={a.variant === "danger"}
                disabled={cmd.pending !== null}
                onClick={() => void cmd.run(a.label, () => commands[a.kind]({ address: run.address, ...a.payload }))}
              >
                {cmd.pending === a.label ? "Sending…" : a.label}
              </Button>
            ))}
          </div>
          <Failure failure={cmd.failure} />
        </Section>
      )}
      {notices
        .filter((n) => n.tone !== "quiet")
        .map((n) => (
          <Said {...n} key={n.key} />
        ))}
    </>
  );
}

/** The next act in words, and the rest behind `…`. */
function Bar() {
  const run = useRun();
  const open = useOpen();
  const { admission, status } = run.cycle.state;
  const cmd = useCommand<"pause">("run", run.address);
  const start = useLaunch<"start-run">("run", run.address, (address) => address !== run.address && go({ run: address }));
  const { along } = useAlong(run, leaderOf(run));
  const { pair } = resultOf(run);
  const busy = cmd.pending !== null || start.sending !== null || start.waiting;
  const refusal = refusalText(admission.refusal);
  const act =
    admission.offers === "pause"
      ? () => void cmd.run("pause", () => commands["pause"]({ address: run.address }))
      : () => void start.send("start-run", () => commands["start-run"]({ address: run.address, ...admission.payload }));
  const better = sideTone(pair) === "gain" && admission.offers !== "pause";
  const press = admission.offers !== null && (
    <Button main={!better} disabled={busy || refusal !== null} onClick={act}>
      {busy ? (admission.offers === "pause" ? "Pausing…" : "Starting…") : admission.offers === "start" && status.tone !== "warn" && status.tone !== "danger" ? "Search further" : admission.label}
    </Button>
  );
  return (
    <>
      <Failure failure={cmd.failure ?? start.failure} />
      {refusal && <p className="quiet">{refusal}</p>}
      {along && better && (
        <Copy main text={promptText(fieldsOf(along))}>
          Copy the prompt
        </Copy>
      )}
      {press}
      <a className="btn" {...open("acts")} aria-label="Everything else you can do">
        …
      </a>
    </>
  );
}

/** Looked at as it stood at a step of its log, or under a what-if: said on top, with the way back to now. */
function Seen() {
  const { at, lens, samples } = useAddress();
  const run = useRun();
  if (at === null && lens === null && samples === null) return null;
  return (
    <Said
      tone="attention"
      label={at !== null ? `You are looking back${run.dash ? `, at step ${run.dash.at_offset} of its log` : ""}.` : "Read another way, not as the run read it."}
      sub={lens ?? (samples ? `On ${count(samples.length, "example")} alone.` : null)}
    >
      <Button onClick={() => patch({ at: null, lens: null, samples: null })}>{at !== null ? "Back to now" : "Read it as it ran"}</Button>
    </Said>
  );
}

export function RunPage() {
  const run = useRun();
  const spawn = run.cycle.facts.spawn;
  const live = run.dash !== null && RUN_PHASE_INFO[run.cycle.state.status.run_phase].walks;
  const outer = run.address.includes("~") ? run.address.slice(0, run.address.lastIndexOf("~")) : null;
  const warned = run.dash?.recent_backend_warnings.at(-1);
  return (
    <Sheet
      title={run.campaign.label}
      back={
        <a className="icon" href={outer ? `#/${outer}` : "#/"} aria-label={outer ? "The run around this one" : "All runs"}>
          ←
        </a>
      }
      foot={<Bar />}
    >
      <Notices urgent />
      {run.lost !== null && <Said tone="warn" label={run.lost} sub="These are the last figures it sent." />}
      <Seen />
      <State />
      {live && <Asks />}
      {live && warned && (
        <Fold title={`The model's provider is struggling: ${clock(warned.timestamp)}`}>
          <p className="quiet">{warned.detail}</p>
        </Fold>
      )}
      <Result />
      {live && (
        <div className="phone">
          <Race />
        </div>
      )}
      <Facts />
      {spawn && (
        <Said {...spawn.said}>
          <Button onClick={() => go({ run: spawn.parent })}>See where it came from</Button>
        </Said>
      )}
      {run.dash?.successor && <Said {...run.dash.successor} />}
      <Prompt />
      {!live && leaderOf(run)?.facts.standing !== "origin" && (
        <p className="quiet">
          It stands on {versionName(leaderOf(run)?.label ?? "")}
          {run.cycle.facts.standing?.changes ? `: ${run.cycle.facts.standing.changes}` : "."}
        </p>
      )}
    </Sheet>
  );
}

/** The run drawn inside a chat: its page without a press that would change it, each fact opening its sheet in place. */
export function RunBox() {
  const run = useRun();
  const live = run.dash !== null && RUN_PHASE_INFO[run.cycle.state.status.run_phase].walks;
  return (
    <div className="sheet-body">
      <h2>{run.campaign.label}</h2>
      <State />
      <Result />
      {live && <Race />}
      <Facts />
      <Fold title="Read the prompt">
        <Prompt />
      </Fold>
    </div>
  );
}

/** The same three things from across a room. */
export function RunLarge() {
  const run = useRun();
  const { climb } = run.cycle;
  return (
    <>
      <h1>{run.campaign.label}</h1>
      <Result />
      <State />
      {climb && <p className="quiet">{climb.label}</p>}
    </>
  );
}
