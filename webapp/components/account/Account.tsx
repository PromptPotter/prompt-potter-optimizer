// The account: who is signed in, what is left to spend, the keys that pay, and this device's look.

import { useState } from "react";
import { ACCOUNT, activityRead, commands, couponRead, healthRead, meRead, patchUserSettings, postLogout, quotaRead, userSettingsRead } from "@/lib/api";
import { ACCOUNT_TAB_INFO, ACTIVITY_WINDOW_INFO, SLOT_BOUND_WORDS, type ActivityBucket, type ActivityGroupBy, type ActivityWindow, type MeResponse } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";
import { BRAND } from "@/lib/brand";
import { softwareApplicationLd } from "@/lib/brand-of";
import { formatDiagnostics, useIncidents } from "@/lib/diagnostics";
import { cssPct, filled, fmtAgo, fmtCompact, fmtPlotted } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useMachineStatus } from "@/lib/hooks/useMachineStatus";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { openDoc } from "@/lib/state/workspace";
import { applyTheme, readStoredTheme, seriesVar, useThemeVersion } from "@/lib/theme";
import { useAuth } from "@/lib/state/auth";
import { Button, Check, Copy, FailureLine, Fold, ReadState, Rows, Segments, Select, SignInPrompt } from "@/components/ui";
import { ApiTokens, ProviderKeys } from "./Keys";
import { Storage } from "./Storage";
import { BulletinList } from "./Bulletins";

const TABS = wordKeys(ACCOUNT_TAB_INFO);
type Tab = (typeof TABS)[number];

export function Account({ tab }: { tab: string | null }) {
  const { status } = useAuth();
  const on = TABS.find((t) => t === tab) ?? "profile";
  return (
    <div className="start">
      <Segments label="Account" value={on} options={TABS.map((value) => ({ value, label: ACCOUNT_TAB_INFO[value].label }))} onChange={(t) => openDoc("account", t)} />
      {status === "unauthed" && on !== "about" && on !== "preferences" ? <SignInPrompt message="Sign in to see your account." /> : <Body on={on} authed={status === "authed"} />}
    </div>
  );
}

function Body({ on, authed }: { on: Tab; authed: boolean }) {
  switch (on) {
    case "profile":
      return <Profile />;
    case "usage":
      return <Usage />;
    case "keys":
      return <><ProviderKeys /><ApiTokens /></>;
    case "activity":
      return <Activity />;
    case "preferences":
      return <Preferences authed={authed} />;
    case "storage":
      return <Storage />;
    case "about":
      return <About authed={authed} />;
  }
}

const providerName = (p: string) => (p === "google" ? "Google" : p === "github" ? "GitHub" : p);

function Profile() {
  return (
    <ReadState read={useRead(meRead())} subject="your profile">
      {(me) => (
        <>
          <div>
            <h1>{me.name ?? me.email ?? "Local workspace"}</h1>
            <p>{me.provider ? `Signed in with ${providerName(me.provider)}.` : "Sign-in is off on this server, so whoever can reach it acts as this workspace. Put it behind a sign-in before sharing its address."}{me.access_state !== "active" && " This account is blocked."}</p>
          </div>
          <Rows
            items={[
              { key: "email", label: "Email", value: me.email ?? "none", note: me.email === null && me.provider ? `${providerName(me.provider)} did not share a verified address. Add one there and sign in again.` : "Where notices about this account go." },
              { key: "id", label: "Account id", note: <span className="mono">{me.user_id}</span>, act: <Copy data={me.user_id}>Copy</Copy> },
              ...me.connected_accounts.map((a) => ({ key: a.provider, label: `Signs in with ${providerName(a.provider)}`, value: a.email ?? "no address shared" })),
            ]}
          />
          {me.provider && me.available_providers.length > 0 && <p className="quiet">Also offered here: {me.available_providers.map(providerName).join(", ")}. Accounts do not link: signing in with one of them opens a separate account.</p>}
          <Fold title="What this account may do" glance={me.capabilities.length === 0 ? "read only" : String(me.capabilities.length)}>
            <p className="quiet">{me.capabilities.length === 0 ? "It can read what it already has but cannot start, steer or change anything. Whoever runs this server grants access." : "The server enforces these; the list reflects them."}</p>
            <ul>{me.capabilities.map((c) => <li key={c} className="mono">{c}</li>)}</ul>
          </Fold>
          <Session me={me} />
          <Deletion me={me} />
        </>
      )}
    </ReadState>
  );
}

function Session({ me }: { me: MeResponse }) {
  const cmd = useCommand<"logout">("account-session", ACCOUNT);
  if (!me.provider) return null;
  const signOut = () => void cmd.run("logout", postLogout, () => { window.location.href = "/login"; });
  return (
    <div>
      <Button onClick={signOut} disabled={cmd.pending !== null}>{cmd.pending !== null ? "Signing out…" : "Sign out"}</Button>
      <p className="quiet">Ends this browser&rsquo;s session. Runs keep running.</p>
      <FailureLine failure={cmd.failure} />
    </div>
  );
}

// Erasure on request: the account's own act, behind its address typed out; the host deletes any but its own.
function Deletion({ me }: { me: MeResponse }) {
  const deletes = useFiles("account")("delete-account");
  const cmd = useCommand<"delete">("account-deletion", ACCOUNT);
  const [typed, setTyped] = useState("");
  if (!me.provider || !me.deletable || !deletes) return null;
  const confirm = me.email ?? me.user_id;
  const busy = cmd.pending !== null;
  const erase = () => void cmd.run("delete", () => commands["delete-account"]({ user_id: me.user_id }), () => { window.location.href = "/login"; });
  return (
    <Fold title="Delete this account">
      <div className="form">
        <p>Deleting erases this account for good: its runs, keys, bill, tokens and sign-ins. Stop its runs first.</p>
        <div className="field">
          <label htmlFor="erase">Type {confirm} to confirm</label>
          <input id="erase" value={typed} disabled={busy} spellCheck={false} autoComplete="off" onChange={(e) => setTyped(e.target.value)} />
        </div>
        <div><Button variant="danger" onClick={erase} disabled={busy || typed !== confirm}>{busy ? "Deleting…" : "Delete account"}</Button></div>
        <FailureLine failure={cmd.failure} />
      </div>
    </Fold>
  );
}

function Usage() {
  const coupon = useRead(couponRead());
  const quota = useRead(quotaRead());
  return (
    <>
      <ReadState read={coupon} subject="your allowance">
        {(c) => {
          const held = c.routes.filter((r) => r.key !== null).length;
          return (
            <section>
              <p className="big">{c.headline.value}</p>
              <p>On the host&rsquo;s keys. {c.headline.detail}</p>
              {c.used_share !== null && <div className="meter" aria-hidden="true"><i style={{ transform: `scaleX(${c.used_share})` }} /></div>}
              {c.host_key_spend.caveats.map((line) => <p key={line} className="said tone-warn">{line}</p>)}
              <Rows items={[{ key: "own", label: "On your own keys", value: c.own_key_spend.bill, note: held === 0 ? "You hold no key here." : `${held} ${held === 1 ? "key" : "keys"} held. Billed to you, never drawn from the allowance.`, onPress: () => openDoc("account", "keys") }]} />
            </section>
          );
        }}
      </ReadState>
      <ReadState read={quota} subject="your usage">
        {(q) => (
          <section>
            <h2>Runs at once</h2>
            <p>{q.concurrent_running} running and {q.concurrent_queued} waiting, of the {q.max_concurrent_cycles} this account may run at the same time. A start past that waits in line and begins by itself when one ends.</p>
            {q.bound !== null && <p className="said tone-warn">{filled(SLOT_BOUND_WORDS[q.bound], q)}</p>}
            <p className="quiet">{q.campaigns_today} of {q.max_campaigns_per_day} starts used today; the count begins again at midnight UTC. Whoever runs this server sets both.</p>
          </section>
        )}
      </ReadState>
      <Machine />
    </>
  );
}

// Everything in flight on the machine the caller may see; a waiting launch of its own is withdrawn by its job id.
function Machine() {
  const machine = readyData(useMachineStatus());
  const cmd = useCommand<string>("account-queue", ACCOUNT);
  const cancels = useFiles("account")("cancel-queued");
  if (machine === null) return null;
  return (
    <section>
      <h2>This machine</h2>
      <p>{machine.occupied} of {machine.ceiling} places taken, {machine.queued} waiting.</p>
      <Rows
        items={[
          ...machine.running.map((j) => ({ key: j.job_id, label: j.what, value: j.stage === "running" ? fmtAgo(j.started_at) : j.stage, note: `${j.user}, ${j.slot === null ? "no place" : `place ${j.slot}`}` })),
          ...machine.queue.map((q) => ({
            key: q.job_id,
            label: q.what,
            value: `number ${q.position} in line`,
            note: fmtAgo(q.created_at),
            act: cancels && q.mine ? <Button disabled={cmd.pending !== null} onClick={() => void cmd.run(q.job_id, () => commands["cancel-queued"]({ job_id: q.job_id }))}>{cmd.pending === q.job_id ? "Cancelling…" : "Cancel"}</Button> : undefined,
          })),
        ]}
      />
      <FailureLine failure={cmd.failure} />
    </section>
  );
}

function Activity() {
  const [span, setSpan] = useState<ActivityWindow>("1d");
  const [by, setBy] = useState<ActivityGroupBy>("model");
  return (
    <>
      <div className="field-row">
        <Select aria-label="How far back" value={span} options={wordKeys(ACTIVITY_WINDOW_INFO).map((id) => ({ value: id, label: ACTIVITY_WINDOW_INFO[id].label }))} onChange={setSpan} />
        <Select aria-label="Split by" value={by} options={[{ value: "model", label: "Split by model" }, { value: "api_key", label: "Split by key" }]} onChange={setBy} />
      </div>
      <ReadState read={useRead(activityRead(span, by))} subject="activity" empty={(d) => (d.total_requests === 0 ? <p>No model was asked anything in the {ACTIVITY_WINDOW_INFO[span].label.toLowerCase()}. Look further back, or start a run.</p> : null)}>
        {(d) => (
          <>
            <Bars title="Spent" total={d.bill} labels={d.series_labels} buckets={d.buckets} of={(b) => b.series_spend} peak={d.peak_spend_usd} text={(v) => fmtPlotted("usd", v)} />
            <Bars title="Calls" total={d.total_requests.toLocaleString()} labels={d.series_labels} buckets={d.buckets} of={(b) => b.series_requests} peak={d.peak_requests} text={(v) => v.toLocaleString()} />
            <Bars title="Tokens" total={fmtCompact(d.total_tokens)} labels={d.series_labels} buckets={d.buckets} of={(b) => b.series_tokens} peak={d.peak_tokens} text={fmtCompact} />
            <p className="quiet">{d.series_labels.map((l, i) => <span key={l}><i className="swatch" style={{ background: seriesVar(i) }} />{l} </span>)}</p>
          </>
        )}
      </ReadState>
    </>
  );
}

// One stack a bucket on the served peak; the bucket under the finger or cursor reads in words.
function Bars({ title, total, labels, buckets, of, peak, text }: { title: string; total: string; labels: string[]; buckets: ActivityBucket[]; of: (b: ActivityBucket) => Record<string, number>; peak: number | null; text: (v: number) => string }) {
  const [at, setAt] = useState<number | null>(null);
  const bucket = at === null ? undefined : buckets[at];
  const parts = bucket === undefined ? [] : labels.flatMap((l) => { const v = of(bucket)[l]; return v === undefined || v <= 0 ? [] : [`${l} ${text(v)}`]; });
  const move = (by: number) => setAt((v) => Math.min(buckets.length - 1, Math.max(0, (v ?? buckets.length) + by)));
  return (
    <section>
      <h2>{title}: {total}</h2>
      {peak !== null && peak > 0 && (
        <div
          className="bars"
          role="slider"
          tabIndex={0}
          aria-label={`${title} over time`}
          aria-valuemin={1}
          aria-valuemax={buckets.length}
          aria-valuenow={(at ?? buckets.length - 1) + 1}
          aria-valuetext={parts.join(", ") || "none"}
          onPointerMove={(e) => { const r = e.currentTarget.getBoundingClientRect(); setAt(Math.min(buckets.length - 1, Math.max(0, Math.floor(((e.clientX - r.left) / r.width) * buckets.length)))); }}
          onKeyDown={(e) => { if (e.key === "ArrowLeft") move(-1); else if (e.key === "ArrowRight") move(1); }}
        >
          {buckets.map((b, i) => (
            <span key={i} className={at === i ? "is-on" : undefined}>
              {labels.map((l, k) => { const v = of(b)[l]; return v === undefined || v <= 0 ? null : <i key={l} style={{ height: cssPct(v / peak), background: seriesVar(k) }} />; })}
            </span>
          ))}
        </div>
      )}
      <p className="quiet">{bucket === undefined ? "Touch a bar to read it." : `${buckets.indexOf(bucket) + 1} of ${buckets.length}: ${parts.join(", ") || "none"}`}</p>
    </section>
  );
}

function Preferences({ authed }: { authed: boolean }) {
  useThemeVersion();
  const dark = readStoredTheme() === "dark";
  return (
    <>
      <div>
        <Check checked={dark} onChange={() => applyTheme(dark ? "light" : "dark")}>Dark, for long sessions</Check>
        <p className="quiet">Kept on this device only.</p>
      </div>
      {authed && <Exhibit />}
      {/* With its slash: the page is `app/stage/index.html`, and `StaticFiles` redirects the bare path. */}
      <div>
        <a href="/stage/" target="_blank" rel="noopener">Show a run across a room</a>
        <p className="quiet">A full screen for a phone or a TV that follows the run your account follows and leads with what it gained.</p>
      </div>
      {authed && <BulletinList />}
    </>
  );
}

function Exhibit() {
  const cmd = useCommand<"user-settings">("preferences", ACCOUNT);
  const files = useFiles("account");
  const sets = files("set-user-settings");
  return (
    <ReadState read={useRead(userSettingsRead())} subject="this setting">
      {(s) => (
        <div>
          <Check checked={s.demo_mode_enabled} disabled={cmd.pending !== null || !sets} onChange={() => void cmd.run("user-settings", () => patchUserSettings({ demo_mode_enabled: !s.demo_mode_enabled }))}>Follow the host&rsquo;s exhibit</Check>
          <p className="quiet">While you have nothing running, show the host&rsquo;s own run: one to read, never to act on.{!sets && ` ${files.refusal("set-user-settings")?.label ?? ""}`}</p>
          <FailureLine failure={cmd.failure} />
        </div>
      )}
    </ReadState>
  );
}

const Org = ({ org }: { org: { name: string; url: string } }) => <a href={org.url} target="_blank" rel="noreferrer">{org.name}</a>;

function About({ authed }: { authed: boolean }) {
  const version = readyData(useRead(healthRead()))?.version ?? null;
  // The host's alone: an account that cannot upgrade the install hears of it by the host's bulletin.
  const release = readyData(useRead(authed ? meRead() : null))?.release ?? null;
  const incidents = useIncidents();
  const verified = BRAND.verification === "verified";
  const raw = JSON.stringify(softwareApplicationLd(BRAND), null, 2);
  return (
    <>
      <div>
        <h1>{BRAND.name}</h1>
        <p>{BRAND.description}</p>
      </div>
      <Rows
        items={[
          { key: "v", label: "Version", value: version ?? "?", note: release && (release.state === "newer" || release.state === "unknown") ? `${release.said.label}${release.said.sub ? `. ${release.said.sub}` : ""}` : undefined },
          { key: "p", label: "Runs on", value: <Org org={BRAND.provider} />, note: "Who makes and operates it." },
          { key: "d", label: "Brought to you by", value: <Org org={BRAND.publisher} />, note: "Set by whoever hosts this server." },
          { key: "f", label: "Requests that failed in the last day", value: String(incidents.length), note: "Ids, codes and paths only, never measurements or prompt text. Paste it into a bug report.", act: <Copy data={() => formatDiagnostics({ version })} disabled={incidents.length === 0}>Copy</Copy> },
        ]}
      />
      <div className="sign-foot">
        <a href={BRAND.legal.privacy} target="_blank" rel="noreferrer">Data handling and legal</a>
        <a href={BRAND.license} target="_blank" rel="noreferrer">License</a>
        <a href={BRAND.supportUrl} target="_blank" rel="noreferrer">Support</a>
        <a href={BRAND.url} target="_blank" rel="noreferrer">Home page</a>
      </div>
      <Fold title="Who vouches for this" glance={verified ? "Verified" : "Self-declared"}>
        <p>{verified ? "It carries a signed credential bound to this address, verified as the page loaded." : "It declares who makes it in a record any crawler or agent can read, and in the manifest the browser reads. Nothing signs that declaration yet."}</p>
        <pre className="raw">{raw}</pre>
        <Copy data={raw}>Copy the record</Copy>
      </Fold>
    </>
  );
}
