// The account's conversation: who you are here, what is left, whose keys pay, where the money went, how it looks.

import { useState } from "react";
import { ACCOUNT, commands, deleteApiKey, mintApiToken, patchUserSettings, putApiKey, revokeApiToken } from "@/lib/api";
import { activityRead, apiTokensRead, archiveDatasetsRead, bulletinsRead, couponRead, healthRead, machineStatusRead, meRead, quotaRead, userSettingsRead, workspaceStorageRead } from "@/lib/api/reads";
import { ACTIVITY_WINDOW_INFO, ARCHIVE_MODE_INFO, KEY_SOURCE_LABELS, LIFECYCLE_STATUS_LABELS, SLOT_BOUND_WORDS, type ActivityGroupBy, type ActivityResponse, type ActivityWindow, type ArchiveMode, type ArchiveReport, type MeResponse, type MintedToken, type ProviderRoute } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { BRAND } from "@/lib/brand";
import { softwareApplicationLd } from "@/lib/brand-of";
import { formatDiagnostics, useIncidents } from "@/lib/diagnostics";
import { filled, fmtAgo, fmtBytes, unitCount } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { useAccountFiles } from "@/lib/run";
import { applyTheme, readStoredTheme, useThemeVersion } from "@/lib/theme";
import { asks, type BoxDef } from "../box";
import { Legal, useSignOut } from "../Gates";
import { Bulletin } from "../Home";
import { Act, Bars, Copy, Failure, Field, Fig, Figs, Fold, List, Pre, Quiet, Reading, Say } from "../ui";
import { ASKS } from "./asks";
import { Leaves } from "./keep";

const providerName = (p: string) => ({ google: "Google", github: "GitHub" })[p] ?? p;

// ── Who you are here ──────────────────────────────────────────────────────────────────────────

function ProfileLine() {
  const me = readyData(useRead(meRead()));
  return <>{me === null ? "…" : (me.name ?? me.email ?? "This computer's own workspace")}</>;
}
function ProfileBody() {
  const signOut = useSignOut("account-session");
  return (
    <Reading read={useRead(meRead())} what="your profile">
      {(me) => (
        <>
          {me.provider ? (
            <Figs>
              <Fig name="Signed in with" value={providerName(me.provider)} />
              <Fig name="Address" value={me.email ?? "none shared"} />
            </Figs>
          ) : (
            <Quiet>This server runs without sign-in, so whoever can reach it works in this one workspace.</Quiet>
          )}
          {me.connected_accounts.length > 1 ? <List name="Ways you sign in" rows={me.connected_accounts.map((a) => ({ key: a.provider, line: providerName(a.provider), fig: a.email ?? "no address" }))} /> : null}
          {me.provider && me.available_providers.length > 0 ? <Quiet>Signing in with {me.available_providers.map(providerName).join(" or ")} opens another account: they do not join.</Quiet> : null}
          {me.provider ? (
            <div className="acts">
              <Act label="Sign out" busy={signOut.busy && "Signing out"} onPress={signOut.out} />
              <Quiet>What is running keeps running.</Quiet>
            </div>
          ) : null}
          <Fold name="What you may do here">
            {me.capabilities.length > 0 ? <Quiet>{me.capabilities.join(", ")}</Quiet> : <Quiet>You can read what is here, and change nothing. Whoever runs this server can allow more.</Quiet>}
            <Copy text={me.user_id} label="Copy your account's id" />
          </Fold>
          <Erase me={me} />
        </>
      )}
    </Reading>
  );
}

// Erasure on request, behind the account's own address typed out.
function Erase({ me }: { me: MeResponse }) {
  const deletes = useAccountFiles()("delete-account");
  const cmd = useCommand<"delete">("account-deletion", ACCOUNT);
  const [typed, setTyped] = useState("");
  if (!me.provider || !me.deletable || !deletes) return null;
  const confirm = me.email ?? me.user_id;
  return (
    <Fold name="Delete this account">
      <p>It erases the account for good: its campaigns, keys, bill, tokens and sign-ins. Stop its runs first.</p>
      <label className="field">
        <span>Type {confirm} to go on</span>
        <input value={typed} spellCheck={false} autoComplete="off" disabled={cmd.pending !== null} onChange={(e) => setTyped(e.target.value)} />
      </label>
      <Act
        label="Delete account"
        busy={cmd.pending !== null && "Deleting"}
        off={typed === confirm ? null : "The address has to match."}
        failure={cmd.failure}
        onPress={() =>
          void cmd.run(
            "delete",
            () => commands["delete-account"]({ user_id: me.user_id }),
            () => {
              window.location.href = "/login";
            },
          )
        }
      />
    </Fold>
  );
}
export const profile: BoxDef = { Ask: asks(ASKS.profile.ask), Line: ProfileLine, Body: ProfileBody };

// ── What is left ──────────────────────────────────────────────────────────────────────────────

function UsageLine() {
  const said = readyData(useRead(couponRead()))?.headline;
  return (
    <>
      {said ? said.label : "…"}
      {said?.value ? `: ${said.value}` : ""}
    </>
  );
}
function UsageBody() {
  const machine = useRead(machineStatusRead());
  const cmd = useCommand<string>("account-queue", ACCOUNT);
  const may = useAccountFiles();
  return (
    <>
      <Reading read={useRead(couponRead())} what="your allowance">
        {(c) => (
          <>
            {c.used_share === null ? null : <meter min={0} max={1} value={Math.min(1, c.used_share)} aria-label="Of the allowance, used" />}
            <Quiet>{c.headline.detail}</Quiet>
            <Figs>
              <Fig name="On the host's keys" value={c.host_key_spend.bill} note={c.host_key_spend.caveats.join(" ")} />
              <Fig name="On your own keys" value={c.own_key_spend.bill} note="never taken from the allowance" />
            </Figs>
          </>
        )}
      </Reading>
      <Reading read={useRead(quotaRead())} what="your limits">
        {(q) => (
          <>
            <Figs>
              <Fig name="Runs at once" value={`${q.concurrent_running} of ${q.max_concurrent_cycles}`} note={q.concurrent_queued > 0 ? `${q.concurrent_queued} waiting` : null} />
              <Fig name="Started today" value={`${q.campaigns_today} of ${q.max_campaigns_per_day}`} note="starts again at midnight UTC" />
            </Figs>
            {q.bound ? <Say said={{ tone: "attention", label: filled(SLOT_BOUND_WORDS[q.bound], q) }} /> : null}
          </>
        )}
      </Reading>
      <Reading read={machine} what="what this server is doing">
        {(m) => (
          <>
            <h3>
              This server: {m.occupied} of {m.ceiling} running
            </h3>
            <List name="Running now" empty="Nothing of yours is running." rows={m.running.map((j) => ({ key: j.job_id, line: j.what, sub: j.mine ? null : j.user, tone: "live", fig: j.stage === "running" ? fmtAgo(j.started_at) : j.stage }))} />
            {m.queue.map((q) => (
              <Say key={q.job_id} said={{ tone: "attention", label: `${q.what} waits, number ${q.position} in line.`, sub: "It starts by itself." }}>
                {q.mine && may("cancel-queued") ? <Act label="Take it back" busy={cmd.pending === q.job_id && "Taking it back"} onPress={() => void cmd.run(q.job_id, () => commands["cancel-queued"]({ job_id: q.job_id }))} /> : null}
              </Say>
            ))}
            <Failure failure={cmd.failure} />
          </>
        )}
      </Reading>
    </>
  );
}
export const usage: BoxDef = { Ask: asks(ASKS.usage.ask), Line: UsageLine, Body: UsageBody };

// ── Whose keys pay ────────────────────────────────────────────────────────────────────────────

function KeysLine() {
  const c = readyData(useRead(couponRead()));
  if (c === null) return <>…</>;
  const held = c.routes.filter((r) => r.key !== null);
  return <>{held.length === 0 ? "The host's. You hold none here" : `Yours, for ${held.map((r) => r.provider).join(", ")}`}</>;
}
function KeysBody() {
  const cmd = useCommand<string>("account-keys", ACCOUNT);
  return (
    <>
      <p>A key you hold pays for every call to its provider, and takes nothing from the host&apos;s allowance.</p>
      <Reading read={useRead(couponRead())} what="your keys">
        {(c) => <>{c.routes.map((r) => <Key key={r.provider} route={r} cmd={cmd} />)}</>}
      </Reading>
      <Failure failure={cmd.failure} />
      <Quiet>A key is kept on this server and sent only to its provider. Only its last four characters are ever shown again.</Quiet>
      <Tokens />
    </>
  );
}
function Key({ route: { provider, payer, key }, cmd }: { route: ProviderRoute; cmd: ReturnType<typeof useCommand<string>> }) {
  const may = useAccountFiles();
  const busy = cmd.pending === provider;
  if (key === null) {
    const now = payer === null ? "No key: nothing is sent to it." : `Uses the ${KEY_SOURCE_LABELS[payer]}.`;
    return may("set-api-key") ? (
      <Field name={provider} kind="secret" value="" placeholder="Paste a key, then Enter" hint={now} off={cmd.pending !== null} onCommit={(secret) => void cmd.run(provider, () => putApiKey(provider, secret))} />
    ) : (
      <Fig name={provider} value={now} />
    );
  }
  return (
    <div className="kept">
      <Fig name={provider} value={`…${key.last4}`} note={`yours, added ${fmtAgo(key.added_at)}`} />
      {may("remove-api-key") ? <Act label={`Remove the ${provider} key`} busy={busy && "Removing"} ask="Adding it back means pasting the whole key again." onPress={() => void cmd.run(provider, () => deleteApiKey(provider))} /> : null}
    </div>
  );
}

function Tokens() {
  const may = useAccountFiles();
  const cmd = useCommand<string>("account-tokens", ACCOUNT);
  const read = useRead(apiTokensRead());
  const [minted, setMinted] = useState<MintedToken | null>(null);
  const [scopes, setScopes] = useState<readonly string[] | null>(null);
  const held = readyData(read);
  if (read.status === "ready" && held === null) return null;
  const chosen = scopes ?? held?.grantable ?? [];
  return (
    <Fold name="Let a program act for you">
      <Reading read={read} what="your tokens">
        {(tokens) =>
          tokens === null ? null : (
            <>
              {minted ? (
                <Say said={{ tone: "attention", label: `Copy ${minted.token.name} now: it is shown this once.` }}>
                  <Pre>{minted.secret}</Pre>
                  <Copy text={minted.secret} />
                </Say>
              ) : null}
              {tokens.grantable.length > 0 && may("mint-api-token") ? (
                <>
                  {tokens.grantable.map((s) => (
                    <Field key={s} name={`It may ${s.replaceAll(/[-_:]/g, " ")}`} kind="tick" value={String(chosen.includes(s))} onCommit={(v) => setScopes(v === "true" ? [...chosen, s] : chosen.filter((x) => x !== s))} />
                  ))}
                  <Field key={minted?.token.id} name="A new token's name" value="" off={cmd.pending !== null || chosen.length === 0} placeholder="Name it, then Enter" check={(t) => t.trim() !== ""} onCommit={(name) => void cmd.run("mint", () => mintApiToken(name.trim(), [...chosen]), setMinted)} />
                </>
              ) : null}
              {tokens.tokens.map((t) => (
                <div key={t.id} className="kept">
                  <Fig name={t.name} value={t.scopes.join(", ")} note={t.revoked_at === null ? `made ${fmtAgo(t.created_at)}` : `ended ${fmtAgo(t.revoked_at)}`} />
                  {t.revoked_at === null && may("revoke-api-token") ? <Act label={`End ${t.name}`} busy={cmd.pending === t.id && "Ending"} ask="A program that uses it stops working at once." onPress={() => void cmd.run(t.id, () => revokeApiToken(t.id))} /> : null}
                </div>
              ))}
            </>
          )
        }
      </Reading>
      <Failure failure={cmd.failure} />
    </Fold>
  );
}
export const keys: BoxDef = { Ask: asks(ASKS.keys.ask), Line: KeysLine, Body: KeysBody };

// ── Where the money went ──────────────────────────────────────────────────────────────────────

function ActivityLine() {
  const a = readyData(useRead(activityRead("1mo", "model")));
  return a === null ? <>…</> : <>{a.bill} in the past month</>;
}
function ActivityBody() {
  const [span, setSpan] = useState<ActivityWindow>("1mo");
  const [by, setBy] = useState<ActivityGroupBy>("model");
  return (
    <>
      <Field name="Over" kind="choice" value={span} choices={wordRows(ACTIVITY_WINDOW_INFO).map(([value, { label }]) => ({ value, label }))} onCommit={(v) => setSpan(v as ActivityWindow)} />
      <Field name="Split by" kind="choice" value={by} choices={[{ value: "model", label: "Model" }, { value: "api_key", label: "Key" }]} onCommit={(v) => setBy(v as ActivityGroupBy)} />
      <Reading read={useRead(activityRead(span, by))} what="your activity">
        {(a) => <Spent key={span + by} activity={a} />}
      </Reading>
    </>
  );
}
const LANES = [
  { value: "spend", label: "Dollars" },
  { value: "requests", label: "Calls" },
  { value: "tokens", label: "Tokens" },
] as const;
function Spent({ activity: a }: { activity: ActivityResponse }) {
  const [lane, setLane] = useState<(typeof LANES)[number]["value"]>("spend");
  const [picked, setPicked] = useState<string | null>(null);
  if (a.total_requests === 0) return <Quiet>No model was called in that time.</Quiet>;
  const text = (v: number) => (lane === "spend" ? `$${v.toPrecision(2)}` : v.toLocaleString("en"));
  const bars = a.buckets.map((b, i) => {
    const parts = Object.entries(lane === "spend" ? b.series_spend : lane === "requests" ? b.series_requests : b.series_tokens).filter(([, v]) => v > 0);
    return { key: String(i), value: parts.length === 0 ? 0 : parts.reduce((n, [, v]) => n + v, 0), text: parts.length === 0 ? "nothing" : parts.map(([name, v]) => `${name} ${text(v)}`).join(", ") };
  });
  return (
    <>
      <Figs>
        <Fig name="Paid" value={a.bill} />
        <Fig name="Calls" value={a.total_requests.toLocaleString("en")} />
        <Fig name="Tokens" value={a.total_tokens.toLocaleString("en")} />
      </Figs>
      <Field name="Drawn in" kind="choice" value={lane} choices={LANES} onCommit={(v) => setLane(v as typeof lane)} />
      <Bars name={`${a.window}, oldest first`} groups={[{ key: "all", label: "oldest to newest", bars }]} picked={picked} onPick={setPicked} />
      <p aria-live="polite">{bars.find((b) => b.key === picked)?.text ?? "Press a bar to read it."}</p>
    </>
  );
}
export const activity: BoxDef = { Ask: asks(ASKS.activity.ask), Line: ActivityLine, Body: ActivityBody };

// ── How it looks ──────────────────────────────────────────────────────────────────────────────

function PreferencesLine() {
  useThemeVersion();
  return <>{readStoredTheme() === "dark" ? "Dark" : "Light"}</>;
}
function PreferencesBody() {
  useThemeVersion();
  const may = useAccountFiles();
  const cmd = useCommand<"user-settings">("preferences", ACCOUNT);
  return (
    <>
      <Field name="Colours" kind="choice" value={readStoredTheme()} choices={[{ value: "light", label: "Light" }, { value: "dark", label: "Dark" }]} onCommit={(t) => applyTheme(t === "dark" ? "dark" : "light")} hint="Kept on this device." />
      <Reading read={useRead(userSettingsRead())} what="this setting">
        {(s) => (
          <Field
            name="Show me the host's example run while I have none"
            kind="tick"
            value={String(s.demo_mode_enabled)}
            off={cmd.pending !== null || !may("set-user-settings")}
            hint={may.refusal("set-user-settings")?.label}
            onCommit={(v) => void cmd.run("user-settings", () => patchUserSettings({ demo_mode_enabled: v === "true" }))}
          />
        )}
      </Reading>
      <Failure failure={cmd.failure} />
    </>
  );
}
export const preferences: BoxDef = { Ask: asks(ASKS.preferences.ask), Line: PreferencesLine, Body: PreferencesBody };

// ── What takes up space ───────────────────────────────────────────────────────────────────────

function StorageLine() {
  const s = readyData(useRead(workspaceStorageRead()));
  return s === null ? <>…</> : <>{fmtBytes(s.total_bytes)} in {unitCount(s.campaigns.length, "conversation")}</>;
}
function StorageBody() {
  return (
    <>
      <Reading read={useRead(workspaceStorageRead())} what="your storage">
        {(s) => (
          <>
            {s.campaigns.map((c) => (
              <Fold key={c.campaign_id} name={`${c.campaign_id}${c.lifecycle_status === "active" ? "" : `, ${LIFECYCLE_STATUS_LABELS[c.lifecycle_status].toLowerCase()}`}: ${fmtBytes(c.on_disk.total)}`}>
                <Leaves bytes={c.on_disk} />
              </Fold>
            ))}
            <Figs>
              <Fig name="Every answer ever paid for" value={fmtBytes(s.archive_home_bytes)} note={s.archive_home_owner === "tenant" ? "yours; it outlives a deleted campaign" : "shared by every account here"} />
              <Fig name="Everything else" value={fmtBytes(s.other_bytes)} />
              {(s.unowned_inner_trees ?? []).map((t) => (
                <Fig key={t.key} name={`No account's: ${t.key}`} value={fmtBytes(t.bytes)} />
              ))}
            </Figs>
          </>
        )}
      </Reading>
      {useAccountFiles()("compact-archive") ? (
        <Fold name="Make the archive smaller">
          <Archive />
        </Fold>
      ) : null}
    </>
  );
}

// Nothing is written until a look at the same pass has shown what would move.
function Archive() {
  const [mode, setMode] = useState<ArchiveMode>("compact");
  const [dataset, setDataset] = useState("");
  const [looked, setLooked] = useState<ArchiveReport | null>(null);
  const [done, setDone] = useState<ArchiveReport | null>(null);
  const cmd = useCommand<"look" | "apply">("archive", ACCOUNT);
  const labels = readyData(useRead(archiveDatasetsRead()))?.labels ?? [];
  const info = ARCHIVE_MODE_INFO[mode];
  // What was shown for one pass is no word for another.
  const aim = (next: ArchiveMode, scope: string) => {
    setMode(next);
    setDataset(scope);
    setLooked(null);
    setDone(null);
    cmd.clear();
  };
  const send = async (apply: boolean) => {
    const r = await cmd.run(apply ? "apply" : "look", () => commands["compact-archive"]({ mode, apply, ...(dataset === "" ? {} : { dataset }) }));
    // A pass that failed half way has made its look out of date.
    if (apply) setLooked(null);
    if (r.ok) (apply ? setDone : setLooked)(r.value);
  };
  const report = done ?? looked;
  const blocked = report !== null && report.archive_writers > 0;
  return (
    <>
      <Field name="What to do" kind="choice" value={mode} choices={wordRows(ARCHIVE_MODE_INFO).map(([value, { label }]) => ({ value, label }))} hint={info.sentence} off={cmd.pending !== null} onCommit={(m) => aim(m as ArchiveMode, dataset)} />
      <Field name="For" kind="choice" value={dataset} choices={[{ value: "", label: "Every task" }, ...labels.map((l) => ({ value: l, label: l }))]} off={cmd.pending !== null} onCommit={(d) => aim(mode, d)} />
      {report ? (
        <>
          {report.notes.map((n) => (
            <Say key={n} said={{ tone: blocked ? "warn" : "quiet", label: n }} />
          ))}
          {blocked ? null : report.files_touched === 0 ? (
            <Quiet>There is nothing to do.</Quiet>
          ) : (
            <p>
              {done ? "It" : "It would"} {report.bytes_freed < 0 ? (done ? "took" : "take") : done ? "freed" : "free"} {fmtBytes(Math.abs(report.bytes_freed))}, in {unitCount(report.files_touched, "file")} and {unitCount(report.rows_moved, "answer")}.
            </p>
          )}
        </>
      ) : null}
      <div className="acts">
        <Act label="See what it would do" busy={cmd.pending === "look" && "Looking"} onPress={() => void send(false)} />
        {looked && !blocked && looked.files_touched > 0 ? <Act label={info.irreversible ? "Delete for good" : "Do it"} main ask={info.irreversible ? info.sentence : undefined} busy={cmd.pending === "apply" && "Working"} onPress={() => void send(true)} /> : null}
      </div>
      <Failure failure={cmd.failure} />
    </>
  );
}
export const storage: BoxDef = { Ask: asks(ASKS.storage.ask), Line: StorageLine, Body: StorageBody };

// ── What this is ──────────────────────────────────────────────────────────────────────────────

function AppLine() {
  const version = readyData(useRead(healthRead()))?.version;
  return (
    <>
      {BRAND.name}
      {version ? ` ${version}` : ""}
    </>
  );
}
function AppBody() {
  const version = readyData(useRead(healthRead()))?.version ?? null;
  const release = readyData(useRead(meRead()))?.release ?? null;
  const incidents = useIncidents();
  const bulletins = readyData(useRead(bulletinsRead()))?.bulletins ?? [];
  return (
    <>
      <p>{BRAND.description}</p>
      {release && release.state !== "current" ? <Say said={release.said} /> : null}
      <Figs>
        <Fig name="Made by" value={<a href={BRAND.provider.url}>{BRAND.provider.name}</a>} />
        <Fig name="Published by" value={<a href={BRAND.publisher.url}>{BRAND.publisher.name}</a>} note={BRAND.verification === "verified" ? "checked by signature" : "its own word, not checked by a signature"} />
      </Figs>
      <p className="acts">
        <a className="act" href={BRAND.supportUrl}>
          Get help
        </a>
        <a className="act" href={BRAND.license}>
          Licence
        </a>
        <a className="act" href={BRAND.url}>
          Home page
        </a>
      </p>
      <Legal />
      {bulletins.length > 0 ? <h3>What the host announced</h3> : null}
      {bulletins.map((b) => (
        <Bulletin key={b.id} bulletin={b} />
      ))}
      <h3>If something went wrong</h3>
      <p>{incidents.length === 0 ? "Nothing failed in the last 24 hours." : `${unitCount(incidents.length, "request")} failed in the last 24 hours. The note holds ids and codes, never your data.`}</p>
      {incidents.length > 0 ? <Copy text={() => Promise.resolve(formatDiagnostics({ version }))} label="Copy the note for a bug report" /> : null}
      <Fold name="The record a machine reads">
        <Pre>{JSON.stringify(softwareApplicationLd(BRAND), null, 2)}</Pre>
      </Fold>
    </>
  );
}
export const app: BoxDef = { Ask: asks(ASKS.app.ask), Line: AppLine, Body: AppBody };
