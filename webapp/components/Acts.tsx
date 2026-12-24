import { useState } from "react";
import { Button, Choice, Copy, Dialog, Facts, Failure, Field, Fold, Line, Lines, Said, Section, Sheet, Tick } from "@/components/ui";
import { campaignStorageRead, commands, hierarchyRead, mintCommandId, namedStartRead } from "@/lib/api";
import { PASS_REFUSAL_INFO, type CommandPayloads, type StartedCampaign } from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { bytes, count } from "@/lib/format";
import { go } from "@/lib/nav";
import { parseCap, refusalText } from "@/lib/refusal";
import { useRun } from "@/lib/state/run";

const WHOLE = { integer: true, exclusive_minimum: 0 };

/** On from where it stands, by a chosen number of rounds. */
function Further() {
  const run = useRun();
  const { admission } = run.cycle.state;
  const [rounds, setRounds] = useState("1");
  const start = useLaunch<"start-run">("rounds", run.address, (address) => address !== run.address && go({ run: address }));
  if (admission.offers === null || admission.offers === "pause") return null;
  const cap = parseCap(rounds, WHOLE);
  const why = refusalText(admission.refusal);
  return (
    <Section title="Search on, then stop">
      <Field
        label="How many rounds"
        value={rounds}
        type="number"
        onType={setRounds}
        onCommit={setRounds}
        hint="It stops by itself after these."
        check={(t) => ("value" in parseCap(t, WHOLE) ? null : "A whole number above zero.")}
      />
      <Button
        disabled={why !== null || !("value" in cap) || start.sending !== null || start.waiting}
        onClick={() => "value" in cap && void start.send("start-run", () => commands["start-run"]({ address: run.address, ...admission.payload, step_rounds: cap.value }))}
      >
        {start.sending !== null || start.waiting ? "Starting…" : "value" in cap ? `Run ${count(cap.value, "round")}` : "Run"}
      </Button>
      {why !== null && <p className="quiet">{why}</p>}
      <Failure failure={start.failure} />
    </Section>
  );
}

/** The start and the pick on the examples no version was chosen on: the proof a result rests on. */
function HeldOut() {
  const run = useRun();
  const { bench } = run.cycle.facts;
  const cmd = useCommand<"held-out">("held-out", run.address);
  const stop = useCommand<"cancel">("held-out-cancel", run.address);
  const [sent, setSent] = useState<string | null>(null);
  if (bench === null || !run.may("held-out")) return null;
  if (bench.refusal === "graded" || bench.refusal === "no_holdout") return null;
  const ask = () => {
    const id = mintCommandId();
    setSent(id);
    void cmd.run("held-out", () => commands["held-out"]({ campaign_id: run.campaign.address }, id));
  };
  return (
    <Section title="Check it on examples it never saw" aside={count(bench.bench_size, "example")}>
      <p className="quiet">Your prompt and the best one both answer them, so the gain is not one the search only happened to find.</p>
      {bench.scored !== null && bench.expected !== null && (
        <p role="status" className="num">
          {bench.scored} of {bench.expected} answered
        </p>
      )}
      <div className="acts">
        <Button disabled={!bench.can_run || cmd.pending !== null} onClick={ask}>
          {cmd.pending ? "Asking…" : "Check it"}
        </Button>
        {cmd.pending && sent && (
          <Button disabled={stop.pending !== null} onClick={() => void stop.run("cancel", () => commands["cancel"]({ command_id: sent }))}>
            Call it off
          </Button>
        )}
      </div>
      {bench.refusal && <p className="quiet">{PASS_REFUSAL_INFO[bench.refusal]}</p>}
      <Failure failure={cmd.failure ?? stop.failure} />
    </Section>
  );
}

/** The same start under a new name and on a new draw of examples, its price said before it is paid. */
function Again() {
  const run = useRun();
  const [name, setName] = useState(`${run.campaign.label.replace(/[^A-Za-z0-9_-]+/g, "-")}-2`);
  const launch = useLaunch<"mint-campaign">("again", run.address, (address) => go({ run: address }));
  const asked = run.dataset !== null && name !== "" ? { dataset_name: run.dataset, roots: [{ label: name, from_: run.campaign.address }] } : null;
  const start = useRead(asked && namedStartRead(asked as CommandPayloads["mint-campaign"]));
  const said = readyData(start);
  const press = said?.press ?? null;
  return (
    <Fold title="Run it again, to see if it comes out the same">
      <p className="quiet">The same prompt and set-up, on a new draw of the examples.</p>
      <Field label="Its name" value={name} hint="Letters, digits, - and _" onCommit={(t) => setName(t.trim())} check={(t) => (/^[A-Za-z0-9_-]+$/.test(t.trim()) ? null : "Letters, digits, - and _ only.")} />
      {start.status === "failed" ? <Failure failure={start.failure} /> : said?.refusal ? <Said tone="warn" label={refusalText(said.refusal)} /> : <p role="status">{said ? said.costs : "Working out what it may cost…"}</p>}
      <Button disabled={press === null || launch.sending !== null || launch.waiting} onClick={() => press && void launch.send("mint-campaign", () => commands["mint-campaign"](press as CommandPayloads["mint-campaign"]))}>
        {launch.sending !== null || launch.waiting ? (launch.said ?? "Starting…") : "Start it"}
      </Button>
      <Failure failure={launch.failure} />
    </Fold>
  );
}

function Remove({ listed }: { listed: StartedCampaign }) {
  const [asking, setAsking] = useState(false);
  const [keep, setKeep] = useState(true);
  const cmd = useCommand<"delete">("delete-run", listed.address);
  const { says, keep_results } = listed.delete;
  return (
    <>
      <Button danger onClick={() => setAsking(true)}>
        Delete this run
      </Button>
      {asking && (
        <Dialog
          title={`Delete ${listed.label}?`}
          onClose={() => setAsking(false)}
          foot={
            <>
              <Button
                danger
                disabled={cmd.pending !== null}
                onClick={() => void cmd.run("delete", () => commands["delete-campaign"]({ campaign_id: listed.address, keep_results: keep_results !== null && keep }), () => go(null))}
              >
                {cmd.pending ? "Deleting…" : "Delete it"}
              </Button>
              <Button onClick={() => setAsking(false)}>Keep it</Button>
            </>
          }
        >
          <p>{says}</p>
          {keep_results !== null && <Tick label={`Keep its results: ${keep_results}`} checked={keep} onTick={setKeep} />}
          <Failure failure={cmd.failure} />
        </Dialog>
      )}
    </>
  );
}

/** Its name, the group it is compared in, and whether it still stands in the list. */
function Order() {
  const run = useRun();
  const { campaign } = run;
  const cmd = useCommand<"edit" | "archive" | "clean">("order", run.address);
  const listed = readyData(useRead(hierarchyRead()))?.entries.find((e): e is StartedCampaign => e.entry_kind === "campaign" && e.address === campaign.address);
  const group = campaign.tags.find((t) => t.kind === "campaign")?.value ?? "";
  const away = campaign.facts.lifecycle !== "active";
  const file = away ? "unarchive-campaign" : "archive-campaign";
  const stubs = campaign.facts.deep?.deletable_stubs ?? null;
  const edit = (part: { label: string } | { campaign: string | null }) => void cmd.run("edit", () => commands["edit-campaign"]({ campaign_id: campaign.address, ...part }));
  return (
    <Section title="Keep it in order">
      {run.may("edit-campaign") && (
        <>
          <Field label="Name" value={campaign.facts.label ?? ""} placeholder={campaign.label} onCommit={(t) => edit({ label: t.trim() })} disabled={cmd.pending !== null} />
          <Field
            label="Compared together with"
            hint="Runs under one name here are shown side by side."
            value={group}
            placeholder="a name for the group"
            onCommit={(t) => edit({ campaign: t.trim() || null })}
            check={(t) => (/^[A-Za-z0-9_-]*$/.test(t.trim()) ? null : "Letters, digits, - and _ only.")}
            disabled={cmd.pending !== null}
          />
        </>
      )}
      <div className="acts">
        {run.may(file) && (
          <Button disabled={cmd.pending !== null} onClick={() => void cmd.run("archive", () => commands[file]({ campaign_id: campaign.address }))}>
            {away ? "Bring it back" : "Put it away"}
          </Button>
        )}
        {stubs !== null && stubs > 0 && run.may("cleanup-empty-cycles") && (
          <Button disabled={cmd.pending !== null} onClick={() => void cmd.run("clean", () => commands["cleanup-empty-cycles"]({ address: run.address }))}>
            Clear {count(stubs, "branch", "branches")} that never ran
          </Button>
        )}
        {listed && run.may("delete-campaign") && <Remove listed={listed} />}
      </div>
      <Failure failure={cmd.failure} />
    </Section>
  );
}

/** Which run of this family the page shows: the line it goes on from, a fork, one steered by hand. */
function Family() {
  const run = useRun();
  const { children } = run.campaign;
  if (children.length < 2) return null;
  return (
    <Section title="Branches of this run">
      <Choice
        label="Branches"
        value={run.address}
        options={children.map((c, i) => ({ value: c.address, label: `${i === 0 ? "The first" : c.facts.mint === "fork" ? `Fork ${i}` : c.label}${c.address === run.campaign.facts.live_cycle ? ", newest" : ""}` }))}
        onPick={(address) => go({ run: address }, [{ id: "acts", key: null }])}
      />
    </Section>
  );
}

export function ActsSheet() {
  const run = useRun();
  const size = shownData(useRead(campaignStorageRead(run.campaign.address)));
  return (
    <Sheet title="What you can do">
      <Lines label="Look and take">
        <Line title="Take it away" sub="As text, a notebook, a file to deploy, a skill for an agent" to={["take"]} />
        <Line title="Compare it" sub="With other runs, or optimizer against optimizer" to={["compare"]} />
        <Line title="Everything it did, step by step" sub="Press a step to see the page as it stood then" to={["log"]} />
        <Line title="The files it wrote" value={size ? bytes(size.total) : null} to={["files"]} />
        <Line title="Show it large" sub="For a screen across the room" href={`/stage/#/${run.address}`} />
      </Lines>
      <HeldOut />
      <Further />
      <Family />
      {run.may("mint-campaign") && !run.address.includes("~") && <Again />}
      {!run.address.includes("~") && <Order />}
      <Facts
        rows={[
          ["Steered by hand", run.cycle.state.intervened ? "yes, so it cannot be repeated exactly" : "no"],
          ["Its address", <code key="a">{run.address}</code>],
        ]}
      />
      <Copy text={run.address}>Copy the address</Copy>
    </Sheet>
  );
}
