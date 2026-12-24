// Home: where a conversation starts, and the list of the ones there are.

import { useEffect, useState } from "react";
import { ACCOUNT, bulletinsRead, commands, couponRead, datasetIndexRead, originsRead, postDraftFromDataset, postDraftFromOrigin, userSettingsRead } from "@/lib/api";
import { START_BLOCK_WORDS, type DatasetIndexEntry, type DraftCampaignWire, type ServedBulletin, type StartedCampaign, type UnstartedCampaign } from "@/lib/api/types";
import { figureOf, liftOf, refusalText, tagLabel, tagValue } from "@/lib/derivations";
import { fmtAgo, unitCount } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { useActivePointer, useRegistry } from "@/lib/hooks/useRegistry";
import { createModuleStore } from "@/lib/state/module-store";
import { draftSubject, openThread, usePlace, useWide, YOU } from "@/lib/thread";
import { PotterMark } from "./brand/PotterMark";
import { Act, Failure, Fold, Icon, List, Markdown, Quiet, Reading, Say, type Row } from "./ui";

const ACCEPT = ".csv,.tsv,.tab,.txt,.json,.jsonl,.ndjson,.xlsx,.xlsm,.xls,.ods,text/csv,application/json";

// The name a file would take is taken: whose file it is, and the two names it may go by.
const taken = createModuleStore<{ clash: { file: File; slug: string; suggested: string } | null }>({ clash: null });

// The three ways in: a file, data the server has, an earlier start. Each answers a draft, whose conversation opens.
export function useBring() {
  const cmd = useCommand<"bring">("bring", ACCOUNT);
  const clash = taken.useStore((s) => s.clash);
  const open = (post: () => Promise<DraftCampaignWire>) => cmd.run("bring", post, (draft) => openThread(draftSubject(draft.draft_id)));
  const file = (f: File, slug: string | null = null) => {
    taken.set({ clash: null });
    void open(() => commands["ingest-upload"]({ file: f, slug })).then((r) => {
      const was = !r.ok && r.failure?.code === "slug_collision" ? r.failure.details : null;
      if (typeof was?.slug === "string" && typeof was.suggested_slug === "string") taken.set({ clash: { file: f, slug: was.slug, suggested: was.suggested_slug } });
    });
  };
  return {
    busy: cmd.pending !== null,
    failure: clash === null ? cmd.failure : null,
    clash,
    file,
    dataset: (name: string) => void open(() => postDraftFromDataset(name)),
    origin: (id: string) => void open(() => postDraftFromOrigin(id)),
    let: () => taken.set({ clash: null }),
  };
}
type Bring = ReturnType<typeof useBring>;

function FileButton({ bring, children, main = false }: { bring: Bring; children: string; main?: boolean }) {
  return (
    <label className={main ? "act is-main" : "act"} aria-busy={bring.busy || undefined}>
      <Icon name="file" />
      {bring.busy ? "Reading it" : children}
      <input
        type="file"
        className="sr"
        accept={ACCEPT}
        disabled={bring.busy}
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) bring.file(f);
          e.target.value = "";
        }}
      />
    </label>
  );
}

// A file dropped anywhere on the page is brought.
function useDrop(onFile: (file: File) => void): boolean {
  const [over, setOver] = useState(false);
  useEffect(() => {
    const move = (e: DragEvent) => {
      e.preventDefault();
      setOver(e.type === "dragover");
      const f = e.type === "drop" ? e.dataTransfer?.files[0] : undefined;
      if (f) onFile(f);
    };
    for (const t of ["dragover", "dragleave", "drop"] as const) window.addEventListener(t, move);
    return () => {
      for (const t of ["dragover", "dragleave", "drop"] as const) window.removeEventListener(t, move);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return over;
}

export const startable = (d: DatasetIndexEntry): boolean => d.start_block === null && d.refusal === null;
const whyNot = (d: DatasetIndexEntry): string | null => (d.refusal ? refusalText(d.refusal) : d.start_block ? START_BLOCK_WORDS[d.start_block] : null);

export function Start() {
  const bring = useBring();
  const over = useDrop(bring.file);
  const { read, started } = useRegistry();
  const fresh = read.status === "ready" && started.length === 0;
  const wide = useWide();
  return (
    <section className="start">
      {fresh ? <PotterMark size={48} /> : null}
      <h1>{over ? "Let go to bring it" : fresh ? "Bring some examples. Get a better prompt." : "Start another one"}</h1>
      {fresh ? <p>Any table will do: one column with what your prompt reads, one with the right answer. Potter asks what it cannot tell, says what it may cost, and starts only when you do.</p> : null}
      <div className="acts">
        <FileButton bring={bring} main={fresh}>
          Bring a file
        </FileButton>
      </div>
      <Clash bring={bring} />
      <Failure failure={bring.failure} />
      {read.status === "loading" ? null : <Held bring={bring} open={fresh || wide} />}
      <News />
      {fresh ? <Example /> : null}
    </section>
  );
}

function Clash({ bring }: { bring: Bring }) {
  const { clash } = bring;
  if (clash === null) return null;
  return (
    <Say said={{ tone: "attention", label: `You already have examples named ${clash.slug}.` }}>
      <Act label="Use those" onPress={() => (bring.let(), bring.dataset(clash.slug))} />
      <Act label={`Keep both, name this ${clash.suggested}`} onPress={() => bring.file(clash.file, clash.suggested)} />
      <Act label="Leave it" onPress={bring.let} />
    </Say>
  );
}

const HEAD = 4;
// Data the server has, what cannot start among it with its reason, and the starts made before.
function Held({ bring, open }: { bring: Bring; open: boolean }) {
  const datasets = useRead(datasetIndexRead());
  const origins = shownData(useRead(originsRead())) ?? null;
  return (
    <>
      <Fold name="Or start from examples already here" open={open}>
        <Reading read={datasets} what="what is here">
          {({ datasets: all }) => {
            const row = (d: DatasetIndexEntry): Row => ({
              key: d.name,
              line: d.title ?? d.name,
              sub: whyNot(d) ?? d.summary,
              fig: d.n_samples ?? undefined,
              onPress: startable(d) ? () => bring.dataset(d.name) : undefined,
            });
            const [can, cannot] = [all.filter(startable), all.filter((d) => !startable(d))];
            return (
              <>
                <List name="Examples to start from" head={HEAD} rows={can.map(row)} empty="Nothing is here yet." />
                {cannot.length > 0 ? (
                  <Fold name={`${cannot.length} that cannot start`}>
                    <List name="What cannot start" rows={cannot.map(row)} />
                  </Fold>
                ) : null}
              </>
            );
          }}
        </Reading>
      </Fold>
      {origins !== null && origins.origins.length > 0 ? (
        <Fold name="Or go again from an earlier start">
          <List
            name="Earlier starts"
            head={HEAD}
            rows={origins.origins.map((o) => ({
              key: o.origin_id,
              line: o.label || o.dataset_name,
              sub: `${o.n_samples === null ? "" : `${unitCount(o.n_samples, "example")}, `}used ${unitCount(o.n_campaigns, "time")}, ${fmtAgo(o.created_at)}`,
              fig: o.origin_fitness_text ?? "?",
              onPress: () => bring.origin(o.origin_id),
            }))}
          />
        </Fold>
      ) : null}
    </>
  );
}

// The host's own run, to look at while there is none of one's own.
function Example() {
  const on = shownData(useRead(userSettingsRead()))?.demo_mode_enabled === true;
  const { active } = useActivePointer();
  return on && active !== null ? (
    <div className="acts">
      <Act label="Watch an example run" onPress={() => openThread(active)} />
    </div>
  ) : null;
}

function News() {
  const bulletins = shownData(useRead(bulletinsRead()))?.bulletins.filter((b) => b.pops_up && !b.dismissed) ?? [];
  return bulletins.map((b) => <Bulletin key={b.id} bulletin={b} />);
}
export function Bulletin({ bulletin: b }: { bulletin: ServedBulletin }) {
  const cmd = useCommand<"dismiss">(`bulletin-${b.id}`, ACCOUNT);
  return (
    <div className="news">
      <Quiet>
        <Icon name="news" /> From the host, {fmtAgo(b.posted_at)}
      </Quiet>
      <Markdown text={b.text} />
      {b.dismissed ? null : <Act label="Put it away" busy={cmd.pending !== null && "Putting it away"} failure={cmd.failure} onPress={() => void cmd.run("dismiss", () => commands["dismiss-bulletin"]({ bulletin_id: b.id }))} />}
    </div>
  );
}

function rowOf(c: StartedCampaign, on: boolean): Row {
  const line = c.children.find((x) => x.address === c.facts.live_cycle);
  const lift = line?.facts.bench ? liftOf(line.facts.bench.vs_origin) : null;
  const { status } = c.state;
  return {
    key: c.address,
    tone: status.tone,
    line: c.label,
    // What came out where something did, else where it stands.
    sub: [lift ? `${lift.rate_a_text} → ${lift.rate_b_text} right` : status.label, figureOf(c, "spend_lifetime")?.value ?? figureOf(c, "spend")?.value, fmtAgo(c.span.last_at)].filter(Boolean).join(", "),
    on,
    onPress: () => openThread(c.address),
  };
}

// Every conversation, the newest first; those compared with one another stand together under their name.
export function Conversations() {
  const { read, started, unstarted, unreadable } = useRegistry();
  const { subject } = usePlace();
  const wide = useWide();
  const open = started.filter((c) => c.facts.lifecycle === "active");
  const away = started.filter((c) => c.facts.lifecycle === "archived");
  const groups = new Map<string, StartedCampaign[]>();
  for (const c of open) {
    const shared = tagValue(c, "campaign");
    const key = shared !== null && open.filter((o) => tagValue(o, "campaign") === shared).length > 1 ? shared : "";
    groups.set(key, [...(groups.get(key) ?? []), c]);
  }
  const isOn = (c: StartedCampaign) => subject === c.address || c.children.some((x) => x.address === subject);
  return (
    <section className="conversations">
      {wide ? (
        <button type="button" className="act" aria-current={subject === null || undefined} onClick={() => openThread(null)}>
          <Icon name="file" /> New conversation
        </button>
      ) : null}
      <Reading read={read} what="your conversations">
        {() => (
          <>
            <List name="Being set up" rows={unstarted.map((u) => draftRow(u, subject))} />
            {[...groups].map(([name, rows]) => (
              <section key={name} aria-label={name || "Conversations"}>
                {name ? <h2>{name}</h2> : null}
                <List name={name || "Conversations"} head={20} rows={rows.map((c) => rowOf(c, isOn(c)))} />
              </section>
            ))}
            {unreadable.map((u) => (
              <Say key={u.campaign_id} said={{ tone: "warn", label: `${u.campaign_id} could not be read`, sub: u.fault }} />
            ))}
            {away.length > 0 ? (
              <Fold name={`Put away: ${away.length}`}>
                <List name="Put away" rows={away.map((c) => rowOf(c, isOn(c)))} />
              </Fold>
            ) : null}
          </>
        )}
      </Reading>
      <Foot on={subject === YOU} />
    </section>
  );
}

const draftRow = (u: UnstartedCampaign, subject: string | null): Row => ({
  key: u.address,
  tone: "attention",
  line: u.label,
  sub: [tagLabel(u, "dataset"), "being set up", fmtAgo(u.span.last_at)].filter(Boolean).join(", "),
  on: subject === draftSubject(u.address),
  onPress: () => openThread(draftSubject(u.address)),
});

function Foot({ on }: { on: boolean }) {
  const allowance = readyData(useRead(couponRead()));
  return (
    <List name="Your account" rows={[{ key: YOU, line: "You", sub: allowance ? [allowance.headline.label, allowance.headline.value].filter(Boolean).join(" ") : "Money, keys, settings", on, onPress: () => openThread(YOU) }]} />
  );
}
