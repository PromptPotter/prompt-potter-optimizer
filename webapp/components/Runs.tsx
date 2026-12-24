import { useState, type ReactNode } from "react";
import { Button, Choice, Dialog, Failure, Field, Fold, Line, Lines, Reading, Said, Section, Sheet, useOpen } from "@/components/ui";
import { ACCOUNT, bulletinsRead, commands, datasetIndexRead, hierarchyRead, machineStatusRead, originsRead } from "@/lib/api";
import { postDraftFromDataset, postDraftFromOrigin } from "@/lib/api/ingest";
import { STOP_REASON_PLAIN_WORDS, type DraftCampaignWire, type HierarchyResponse, type StartedCampaign } from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { go, useAddress, type SheetAt } from "@/lib/nav";
import { ago, count } from "@/lib/format";
import { cx } from "@/lib/cx";
import { useMay } from "@/lib/state/run";
import { AccountSheet } from "./Account";
import { useCols } from "./Columns";

type Entry = HierarchyResponse["entries"][number];

const FILES = ".csv,.tsv,.tab,.txt,.json,.jsonl,.ndjson,.xlsx,.xlsm,.xls,.ods,text/csv,application/json";
const opened = (d: DraftCampaignWire) => go({ draft: d.draft_id });

/** A name another data set holds already: the one refusal whose next step is a choice. */
interface Taken {
  file: File;
  slug: string;
  suggested: string;
}

/** Your examples, as a file or as text: the one thing a search cannot start without. */
function Drop() {
  const [taken, setTaken] = useState<Taken | null>(null);
  const [over, setOver] = useState(false);
  const cmd = useCommand<"upload" | "dataset">("start", ACCOUNT);
  const upload = async (file: File, slug: string | null) => {
    const r = await cmd.run("upload", () => commands["ingest-upload"]({ file, slug }), opened);
    const d = r.ok || r.failure?.code !== "slug_collision" ? null : r.failure.details;
    if (typeof d?.slug !== "string" || typeof d.suggested_slug !== "string") return;
    cmd.clear();
    setTaken({ file, slug: d.slug, suggested: d.suggested_slug });
  };
  const pick = (f: File | undefined) => {
    if (f) void upload(f, null);
  };
  return (
    <div className="stack">
      <label
        className={cx("drop", over && "over")}
        onDragOver={(e) => {
          e.preventDefault();
          setOver(true);
        }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setOver(false);
          pick(e.dataTransfer.files[0]);
        }}
      >
        <input
          type="file"
          className="vh"
          accept={FILES}
          disabled={cmd.pending !== null}
          onChange={(e) => {
            pick(e.target.files?.[0]);
            e.target.value = "";
          }}
        />
        <strong>{cmd.pending === "upload" ? "Reading your file…" : "Choose a file of examples"}</strong>
        <span className="quiet">One row each: what goes in, and the right answer. CSV, Excel, JSON.</span>
      </label>
      <Fold title="Or paste them">
        <Field
          label="A header line, then one example a line"
          rows={5}
          value=""
          clears
          placeholder={"question,answer\nIs a whale a fish?,no"}
          onType={(t) => (pasted.current = t)}
          onCommit={() => undefined}
        />
        <Button onClick={() => pasted.current.trim() !== "" && void upload(new File([pasted.current], "pasted.csv", { type: "text/csv" }), null)}>Use these</Button>
      </Fold>
      <Failure failure={cmd.failure} />
      {taken && (
        <Dialog
          title={`You already have examples named ${taken.slug}.`}
          onClose={() => setTaken(null)}
          foot={
            <>
              <Button main onClick={() => (setTaken(null), void upload(taken.file, taken.suggested))}>
                Keep both, name this {taken.suggested}
              </Button>
              <Button onClick={() => (setTaken(null), void cmd.run("dataset", () => postDraftFromDataset(taken.slug), opened))}>Use the ones you have</Button>
              <Button onClick={() => setTaken(null)}>Cancel</Button>
            </>
          }
        >
          <p>What should happen to {taken.file.name}?</p>
        </Dialog>
      )}
    </div>
  );
}
// What stands in the paste box: read at the press alone, so no keystroke draws the page again.
const pasted = { current: "" };

const TIERS = { yours: "Examples you have", install: "Try it on ours", research: "To study optimizers" } as const;

function Known() {
  const read = useRead(datasetIndexRead());
  const origins = readyData(useRead(originsRead()))?.origins ?? [];
  const cmd = useCommand<"open">("start", ACCOUNT);
  return (
    <>
      <Failure failure={cmd.failure} />
      <Reading read={read} what="the examples on this machine">
        {({ datasets }) =>
          (Object.keys(TIERS) as (keyof typeof TIERS)[]).map((tier) => {
            const rows = datasets.filter((d) => d.tier === tier);
            if (rows.length === 0) return null;
            return (
              <Section key={tier} title={TIERS[tier]}>
                <Lines>
                  {rows.map((d) => (
                    <Line
                      key={d.name}
                      title={d.title ?? d.name}
                      sub={d.refusal?.message ?? d.summary}
                      value={d.n_samples !== null ? <span className="quiet">{count(d.n_samples, "example")}</span> : null}
                      disabled={d.refusal !== null || cmd.pending !== null}
                      onPress={() => void cmd.run("open", () => postDraftFromDataset(d.name), opened)}
                    />
                  ))}
                </Lines>
              </Section>
            );
          })
        }
      </Reading>
      {origins.length > 0 && (
        <Fold title="Start from a prompt you ran before">
          <Lines>
            {origins.map((o) => (
              <Line
                key={o.origin_id}
                title={o.label}
                sub={`${o.dataset_name}, ${count(o.n_campaigns, "run")}`}
                value={o.origin_fitness_text}
                disabled={cmd.pending !== null}
                onPress={() => void cmd.run("open", () => postDraftFromOrigin(o.origin_id), opened)}
              />
            ))}
          </Lines>
        </Fold>
      )}
    </>
  );
}

export function NewSheet() {
  return (
    <Sheet title="Improve a prompt">
      <Drop />
      <Known />
    </Sheet>
  );
}

/** Beside the first page on a wide screen: what one starts from. An empty app asks for a file on its page already. */
export function Beside() {
  const list = readyData(useRead(hierarchyRead()));
  if (list?.entries.length !== 0) return <NewSheet />;
  return (
    <Sheet title="No examples at hand?">
      <Known />
    </Sheet>
  );
}

/** A run's own result, or what it is doing: the figure that answers "what came out". */
function outcome(c: StartedCampaign): ReactNode {
  const fig = (k: string) => c.figures.find((f) => f.key === k);
  const bench = fig("bench");
  if (bench?.value?.includes("→")) return <span className={bench.tone === "success" ? "gain" : undefined}>{bench.value}</span>;
  if (c.state.status.tone === "live") return "running";
  const lift = fig("lift");
  return lift?.value?.includes("pts") ? <span className="quiet">{lift.value.split(" [")[0]}</span> : null;
}

function RunLine({ c }: { c: StartedCampaign }) {
  const dataset = c.tags.find((t) => t.kind === "dataset")?.label;
  const optimizer = c.tags.find((t) => t.kind === "optimizer")?.label;
  const { status, stop } = c.state;
  const troubled = status.tone === "warn" || status.tone === "danger";
  const spent = c.figures.find((f) => f.key.startsWith("spend"))?.value;
  return (
    <Line
      mark={<span className={`tone-${status.tone} said-mark`}>{status.glyph}</span>}
      href={`#/${c.address}`}
      title={c.label}
      sub={
        <>
          {troubled && stop?.stop_reason ? STOP_REASON_PLAIN_WORDS[stop.stop_reason] : status.run_phase === "terminal" ? ago(c.span.last_at) : status.label}
          {[dataset !== c.label && dataset, optimizer, spent, c.children.length > 1 && `${count(c.children.length - 1, "branch", "branches")}`]
            .filter(Boolean)
            .map((t) => ` · ${t}`)
            .join("")}
        </>
      }
      value={outcome(c)}
    />
  );
}

function Drafts({ entries }: { entries: Entry[] }) {
  const cmd = useCommand<"discard">("start", ACCOUNT);
  const drafts = entries.filter((e) => e.entry_kind === "unstarted");
  if (drafts.length === 0) return null;
  return (
    <Section title="Not started yet">
      <Failure failure={cmd.failure} />
      <Lines>
        {drafts.map((d) => (
          <Line
            key={d.address}
            title={d.label}
            sub={ago(d.span.last_at)}
            href={`#/d/${d.address}`}
            side={
              <button
                type="button"
                className="icon"
                aria-label={`Throw away ${d.label}`}
                title={d.delete.says}
                disabled={cmd.pending !== null}
                onClick={() => void cmd.run("discard", () => commands["discard-draft"]({ draft_id: d.address }))}
              >
                ×
              </button>
            }
          />
        ))}
      </Lines>
    </Section>
  );
}

/** What the host says to everybody, and what the machine is busy with. On a run's page only what must be seen. */
export function Notices({ urgent }: { urgent?: boolean }) {
  const bulletins = readyData(useRead(bulletinsRead()))?.bulletins ?? [];
  const machine = readyData(useRead(machineStatusRead()));
  const cmd = useCommand<"dismiss">("notices", ACCOUNT);
  const { unknown } = useAddress();
  const fresh = bulletins.filter((b) => !b.dismissed && (urgent !== true || b.pops_up));
  if (fresh.length === 0 && !machine?.notice && !unknown) return null;
  return (
    <div>
      {unknown && <Said tone="attention" label="This link names something this page does not have. Here is the rest of it." />}
      {fresh.map((b) => (
        <Said key={b.id} tone={b.pops_up ? "attention" : "quiet"} label={b.text} sub={ago(b.posted_at)}>
          <Button disabled={cmd.pending !== null} onClick={() => void cmd.run("dismiss", () => commands["dismiss-bulletin"]({ bulletin_id: b.id }))}>
            I have read it
          </Button>
        </Said>
      ))}
      {machine?.notice && <Said {...machine.notice} />}
      <Failure failure={cmd.failure} />
    </div>
  );
}

type Shown = "all" | "running" | "put away";

export function RunsPage() {
  const read = useRead(hierarchyRead());
  const open = useOpen();
  const may = useMay();
  const [find, setFind] = useState("");
  const [shown, setShown] = useState<Shown>("all");
  const cols = useCols();
  const entries = read.status === "ready" ? read.data.entries : [];
  const nothing = read.status === "ready" && entries.length === 0;
  const account = (
    <a className="icon" {...open("account")} aria-label="Your account">
      ☰
    </a>
  );
  if (nothing)
    return (
      <Sheet title="PromptPotter" aside={account}>
        <Notices />
        <div className="hello">
          <h1>A better prompt, and proof that it is better.</h1>
          <p>
            Give it examples with the right answers. It rewrites your prompt, tries every version on them, and keeps the one that answers more of them right. Then it checks
            that one on examples it never saw.
          </p>
        </div>
        <Drop />
        <div className="phone">
          <Known />
        </div>
      </Sheet>
    );
  return (
    <Sheet
      title="Your runs"
      aside={account}
      foot={
        may("ingest-upload") && cols === 1 ? (
          <a className="btn main" {...open("new")}>
            Improve a prompt
          </a>
        ) : undefined
      }
    >
      <Notices />
      <Reading read={read} what="your runs">
        {(list) => {
          const runs = list.entries.filter((e): e is StartedCampaign => e.entry_kind === "campaign");
          const needle = find.trim().toLowerCase();
          const has = (c: StartedCampaign) => `${c.label} ${c.address} ${c.tags.map((t) => t.label).join(" ")}`.toLowerCase().includes(needle);
          const rows = runs
            .filter((c) => (shown === "put away") === (c.facts.lifecycle !== "active"))
            .filter((c) => shown !== "running" || c.state.status.tone === "live")
            .filter(has);
          return (
            <>
              {list.unreadable.map((u) => (
                <Said key={u.campaign_id} tone="danger" label={`${u.campaign_id} cannot be read.`} detail={u.fault} />
              ))}
              <Drafts entries={list.entries} />
              {(runs.length > 6 || runs.some((c) => c.facts.lifecycle !== "active")) && (
                <Fold title={needle !== "" || shown !== "all" ? `Showing ${[shown !== "all" && shown, needle].filter(Boolean).join(", ")}` : "Find one"}>
                  <Field label="Find" value={find} onType={setFind} onCommit={setFind} placeholder="a name, a data set, an optimizer" />
                  <Choice<Shown> label="Which runs" options={(["all", "running", "put away"] as const).map((s) => ({ value: s, label: s }))} value={shown} onPick={setShown} />
                </Fold>
              )}
              <Lines label="Your runs">
                {rows.map((c) => (
                  <RunLine key={c.address} c={c} />
                ))}
              </Lines>
              {rows.length === 0 && runs.length > 0 && <p className="quiet">None like this.</p>}
              {runs.length > 1 && (
                <p>
                  <a className="btn" href={`#/${rows[0]?.address ?? runs[0]!.address}/compare`}>
                    Compare runs
                  </a>
                </p>
              )}
            </>
          );
        }}
      </Reading>
    </Sheet>
  );
}

/** What can stand beside a page that is no run's. */
export function HomeSheet({ at: { id, key } }: { at: SheetAt }): ReactNode {
  if (id === "account") return <AccountSheet tab={key} />;
  if (id === "new") return <NewSheet />;
  return (
    <Sheet title="Not here">
      <p>This belongs to a run. Open one of your runs to see it.</p>
    </Sheet>
  );
}
