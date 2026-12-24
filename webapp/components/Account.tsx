import { useState } from "react";
import { Button, Choice, Copy, Dialog, Facts, Failure, Field, Fold, Line, Lines, Reading, Said, Section, Select, Sheet, Tick } from "@/components/ui";
import {
  ACCOUNT,
  activityRead,
  apiTokensRead,
  archiveDatasetsRead,
  bulletinsRead,
  commands,
  couponRead,
  healthRead,
  machineStatusRead,
  meRead,
  mintApiToken,
  patchUserSettings,
  postLogout,
  quotaRead,
  revokeApiToken,
  userSettingsRead,
  workspaceStorageRead,
} from "@/lib/api";
import {
  ACTIVITY_WINDOW_INFO,
  ARCHIVE_MODE_INFO,
  KEY_SOURCE_LABELS,
  type ActivityGroupBy,
  type ActivityWindow,
  type ArchiveReport,
  type CouponStatus,
  type MeResponse,
  type MintedToken,
} from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { BRAND } from "@/lib/brand";
import { formatDiagnostics, useIncidents } from "@/lib/diagnostics";
import { useCommand } from "@/lib/hooks/useCommand";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { ago, bytes, count } from "@/lib/format";
import { useMay } from "@/lib/state/run";
import { applyTheme, useTheme } from "@/lib/theme";

type Mode = keyof typeof ARCHIVE_MODE_INFO;
const PROVIDERS: Record<string, string> = { google: "Google", github: "GitHub" };
const provider = (p: string) => PROVIDERS[p] ?? p;

/** What is left of the host's allowance, and what your own keys paid: the one figure this page leads with. */
function Allowance({ coupon }: { coupon: CouponStatus }) {
  const { headline, used_share, host_key_spend, own_key_spend } = coupon;
  return (
    <section aria-label="Allowance">
      <div className="result">
        <div>
          <span className={/\d/.test(headline.value ?? "") ? "giant" : "large"}>{headline.value ?? "unknown"}</span>
          <span className="quiet">{headline.label}</span>
        </div>
      </div>
      {used_share !== null && (
        <span className="bar" aria-hidden="true">
          <i className={headline.tone === "warn" ? "hot" : undefined} style={{ transform: `scaleX(${used_share})` }} />
        </span>
      )}
      {headline.detail && <p className="quiet">{headline.detail}</p>}
      {host_key_spend.caveats.map((c) => (
        <p key={c} className="quiet">
          {c}
        </p>
      ))}
      <p>
        On your own keys: <span className="num">{own_key_spend.bill}</span>
      </p>
    </section>
  );
}

/** What is at work and what waits its turn; your own waiting run can be taken back. */
function AtWork() {
  const may = useMay();
  const quota = shownData(useRead(quotaRead()));
  const machine = shownData(useRead(machineStatusRead()));
  const cmd = useCommand<"cancel">("queue", ACCOUNT);
  if (!quota) return null;
  return (
    <Section title="At work">
      <Facts
        rows={[
          ["Running at once", `${quota.concurrent_running} of ${quota.max_concurrent_cycles}`],
          ["Waiting", quota.concurrent_queued],
          ["Started today", `${quota.campaigns_today} of ${quota.max_campaigns_per_day}`],
        ]}
      />
      {machine && machine.queue.length > 0 && (
        <Lines label="Waiting their turn">
          {machine.queue.map((j) => (
            <Line
              key={j.job_id}
              mark={j.position}
              title={j.mine ? j.what : "Somebody else’s run"}
              side={
                j.mine && may("cancel-queued") ? (
                  <Button disabled={cmd.pending !== null} onClick={() => void cmd.run("cancel", () => commands["cancel-queued"]({ job_id: j.job_id }))}>
                    Take it back
                  </Button>
                ) : undefined
              }
            />
          ))}
        </Lines>
      )}
      <Failure failure={cmd.failure} />
    </Section>
  );
}

/** A provider's key of your own: what it answers is billed to you and never to the allowance. */
function Keys({ coupon }: { coupon: CouponStatus }) {
  const may = useMay();
  const cmd = useCommand<"set" | "remove">("keys", ACCOUNT);
  const [dropping, setDropping] = useState<string | null>(null);
  return (
    <>
      <p className="quiet">With a key of yours a provider bills you, never the allowance.</p>
      {coupon.routes.map((r) => (
        <Section key={r.provider} title={r.provider} aside={r.payer ? KEY_SOURCE_LABELS[r.payer] : undefined}>
          {r.key && (
            <p>
              Your key ending <code>{r.key.last4}</code>, added {ago(r.key.added_at)}{" "}
              {may("remove-api-key") && (
                <Button danger disabled={cmd.pending !== null} onClick={() => setDropping(r.provider)}>
                  Remove
                </Button>
              )}
            </p>
          )}
          {may("set-api-key") && (
            <Field
              label={r.key ? "Replace it" : "Your key"}
              type="password"
              value=""
              clears
              disabled={cmd.pending !== null}
              hint="Press Enter to save. It is never shown again."
              onCommit={(secret) => void cmd.run("set", () => commands["set-api-key"]({ provider: r.provider, secret: secret.trim() }))}
            />
          )}
        </Section>
      ))}
      <Failure failure={cmd.failure} />
      {dropping !== null && (
        <Dialog
          title={`Remove your ${dropping} key?`}
          onClose={() => setDropping(null)}
          foot={
            <>
              <Button danger disabled={cmd.pending !== null} onClick={() => void cmd.run("remove", () => commands["remove-api-key"]({ provider: dropping }), () => setDropping(null))}>
                Remove it
              </Button>
              <Button onClick={() => setDropping(null)}>Keep it</Button>
            </>
          }
        >
          <p>Runs go on with the host&rsquo;s key where it has one for {dropping}, and count against your allowance.</p>
          <Failure failure={cmd.failure} />
        </Dialog>
      )}
    </>
  );
}

function Tokens() {
  const may = useMay();
  const cmd = useCommand<"mint" | "revoke">("tokens", ACCOUNT);
  const [minted, setMinted] = useState<MintedToken | null>(null);
  const [scopes, setScopes] = useState<ReadonlySet<string> | null>(null);
  const held = shownData(useRead(apiTokensRead()));
  if (!held) return null;
  const chosen = scopes ?? new Set(held.grantable);
  const turn = (s: string) => setScopes(chosen.has(s) ? new Set([...chosen].filter((c) => c !== s)) : new Set([...chosen, s]));
  return (
    <Fold title="Let a program of yours use this account">
      <p className="quiet">A token acts as you, within what you allow it.</p>
      {minted && (
        <Said tone="attention" label={`Copy ${minted.token.name} now: it is shown this once.`}>
          <code>{minted.secret}</code>
          <Copy text={minted.secret}>Copy it</Copy>
        </Said>
      )}
      {held.grantable.length > 0 && may("mint-api-token") && (
        <>
          <Choice label="What it may do" options={held.grantable.map((s) => ({ value: s, label: s }))} value={chosen} onPick={turn} disabled={cmd.pending !== null} />
          <Field
            key={minted?.token.id}
            label="Name a new one"
            hint="Press Enter to make it."
            value=""
            clears
            disabled={cmd.pending !== null || chosen.size === 0}
            onCommit={(n) => n.trim() !== "" && void cmd.run("mint", () => mintApiToken(n.trim(), [...chosen]), setMinted)}
          />
        </>
      )}
      <Lines label="Tokens">
        {held.tokens.map((t) => (
          <Line
            key={t.id}
            title={t.name}
            faded={t.revoked_at !== null}
            sub={`${t.scopes.join(", ")} · ${t.revoked_at === null ? `made ${ago(t.created_at)}` : `ended ${ago(t.revoked_at)}`}`}
            side={
              t.revoked_at === null && may("revoke-api-token") ? (
                <Button danger disabled={cmd.pending !== null} aria-label={`End ${t.name}`} onClick={() => void cmd.run("revoke", () => revokeApiToken(t.id))}>
                  End it
                </Button>
              ) : undefined
            }
          />
        ))}
      </Lines>
      <Failure failure={cmd.failure} />
    </Fold>
  );
}

const SERIES = {
  spend: { label: "Money", of: "series_spend", peak: "peak_spend_usd", say: (n: number) => `$${n.toFixed(4)}` },
  requests: { label: "Answers", of: "series_requests", peak: "peak_requests", say: (n: number) => n.toLocaleString() },
  tokens: { label: "Tokens", of: "series_tokens", peak: "peak_tokens", say: (n: number) => n.toLocaleString() },
} as const;

/** Money, answers and tokens over a stretch of time, stacked by model or key; a press on a bar reads it. */
function Activity() {
  const [span, setSpan] = useState<ActivityWindow>("1d");
  const [by, setBy] = useState<ActivityGroupBy>("model");
  const [what, setWhat] = useState<keyof typeof SERIES>("spend");
  const [at, setAt] = useState<number | null>(null);
  const { of, peak, say } = SERIES[what];
  return (
    <>
      <Choice label="Over" options={wordRows(ACTIVITY_WINDOW_INFO).map(([value, i]) => ({ value, label: i.label }))} value={span} onPick={(w) => (setAt(null), setSpan(w))} />
      <Choice label="What" options={(Object.keys(SERIES) as (keyof typeof SERIES)[]).map((value) => ({ value, label: SERIES[value].label }))} value={what} onPick={setWhat} />
      <Choice<ActivityGroupBy> label="Split" options={[{ value: "model", label: "by model" }, { value: "api_key", label: "by key" }]} value={by} onPick={setBy} />
      <Reading read={useRead(activityRead(span, by))} what="what was asked">
        {(a) => {
          const top = a[peak];
          const bucket = at === null ? null : a.buckets[at];
          if (top === null || a.total_requests === 0) return <p className="quiet">Nothing asked in this time.</p>;
          return (
            <>
              <p className="num">
                {a.bill} · {count(a.total_requests, "answer")} · {count(a.total_tokens, "token")}
              </p>
              <div className="columns" role="group" aria-label={SERIES[what].label}>
                {a.buckets.map((b, i) => (
                  <button key={i} type="button" aria-pressed={at === i} aria-label={`Part ${i + 1} of ${a.buckets.length}`} onClick={() => setAt(at === i ? null : i)}>
                    {a.series_labels.map((l, k) => {
                      const v = b[of][l];
                      return v !== undefined && v > 0 && <i key={l} data-series={k % 4} style={{ height: `${(100 * v) / top}%` }} />;
                    })}
                  </button>
                ))}
              </div>
              <Facts
                rows={a.series_labels.map((l, k) => [
                  <span key={l}>
                    <i className="key" data-series={k % 4} /> {l}
                  </span>,
                  bucket ? (bucket[of][l] !== undefined ? say(bucket[of][l]) : "none") : null,
                ])}
              />
              {!bucket && <p className="quiet">Press a bar to read it.</p>}
            </>
          );
        }}
      </Reading>
    </>
  );
}

/** Packing, restoring or deleting stored answers: what it would do is always read before it is done. */
function Compaction() {
  const may = useMay();
  const [mode, setMode] = useState<Mode>("compact");
  const [dataset, setDataset] = useState("");
  const [preview, setPreview] = useState<ArchiveReport | null>(null);
  const [done, setDone] = useState<ArchiveReport | null>(null);
  const cmd = useCommand<"look" | "do">("archive", ACCOUNT);
  const held = shownData(useRead(archiveDatasetsRead()));
  if (!may("compact-archive")) return null;
  const { sentence, irreversible } = ARCHIVE_MODE_INFO[mode];
  // What was read for one mode and data set is no consent to another.
  const pick = (m: Mode, d: string) => {
    setMode(m);
    setDataset(d);
    setPreview(null);
    setDone(null);
    cmd.clear();
  };
  const send = async (apply: boolean) => {
    const r = await cmd.run(apply ? "do" : "look", () => commands["compact-archive"]({ mode, apply, ...(dataset !== "" && { dataset }) }));
    if (apply || !r.ok) setPreview(null);
    if (r.ok) (apply ? setDone : setPreview)(r.value);
  };
  const report = done ?? preview;
  const blocked = report !== null && report.archive_writers > 0;
  return (
    <Fold title="Make room">
      <Choice label="What to do" options={wordRows(ARCHIVE_MODE_INFO).map(([value, i]) => ({ value, label: i.label }))} value={mode} onPick={(m) => pick(m, dataset)} />
      <p className="quiet">{sentence}</p>
      <Select label="Answers on" value={dataset} options={[{ value: "", label: "every data set" }, ...(held?.labels ?? []).map((l) => ({ value: l, label: l }))]} onPick={(d) => pick(mode, d)} />
      {report && (
        <>
          {report.notes.map((n) => (blocked ? <Said key={n} tone="warn" label={n} /> : <p key={n}>{n}</p>))}
          {!blocked && (
            <Facts
              rows={[
                [report.bytes_freed < 0 ? (done ? "Took" : "Would take") : done ? "Freed" : "Would free", bytes(Math.abs(report.bytes_freed))],
                ["Files", report.files_touched],
                ["Answers", report.rows_moved],
              ]}
            />
          )}
        </>
      )}
      <div className="acts">
        <Button disabled={cmd.pending !== null} onClick={() => void send(false)}>
          {cmd.pending === "look" ? "Looking…" : "See what it would do"}
        </Button>
        {preview && !blocked && preview.files_touched > 0 && (
          <Button main={!irreversible} danger={irreversible} disabled={cmd.pending !== null} onClick={() => void send(true)}>
            {cmd.pending === "do" ? "Working…" : irreversible ? "Delete them for good" : "Do it"}
          </Button>
        )}
      </div>
      <Failure failure={cmd.failure} />
    </Fold>
  );
}

function Storage() {
  return (
    <>
      <Reading read={useRead(workspaceStorageRead())} what="what takes space">
        {(s) => (
          <>
            <p className="num">{bytes(s.total_bytes)} in all</p>
            <Lines label="What takes space">
              {s.campaigns.map((c) => (
                <Line key={c.campaign_id} title={c.campaign_id} href={`#/${c.campaign_id}`} sub={c.lifecycle_status === "active" ? c.dataset_name : `${c.dataset_name} · ${c.lifecycle_status}`} value={bytes(c.on_disk.total)} />
              ))}
              <Line title="Stored answers" sub={s.archive_home_owner === "tenant" ? "Yours, used again wherever the same question comes" : "Shared by everybody on this server"} value={bytes(s.archive_home_bytes)} />
              {s.unowned_inner_trees?.map((t) => <Line key={t.key} title={t.key} sub="Left by an inner run whose outer run is gone" value={bytes(t.bytes)} />)}
              <Line title="Everything else" value={bytes(s.other_bytes)} />
            </Lines>
          </>
        )}
      </Reading>
      <Compaction />
    </>
  );
}

function Leave({ me }: { me: MeResponse }) {
  const may = useMay();
  const out = useCommand<"logout">("account-session", ACCOUNT);
  const erase = useCommand<"delete">("account-deletion", ACCOUNT);
  const [asking, setAsking] = useState(false);
  const [typed, setTyped] = useState("");
  const confirm = me.email ?? me.user_id;
  // Nothing asks after the session; leaving the page is how its end is read back.
  const left = () => {
    window.location.href = "/login";
  };
  if (!me.provider) return <p className="quiet">Sign-in is off on this server, so whoever can reach it acts as this workspace.</p>;
  return (
    <>
      <div className="acts">
        <Button disabled={out.pending !== null} onClick={() => void out.run("logout", postLogout, left)}>
          {out.pending ? "Signing out…" : "Sign out"}
        </Button>
        {me.deletable && may("delete-account") && (
          <Button danger onClick={() => setAsking(true)}>
            Delete this account
          </Button>
        )}
      </div>
      <p className="quiet">Runs go on while you are signed out.</p>
      <Failure failure={out.failure} />
      {asking && (
        <Dialog
          title="Delete this account?"
          onClose={() => setAsking(false)}
          foot={
            <>
              <Button danger disabled={typed.trim() !== confirm || erase.pending !== null} onClick={() => void erase.run("delete", () => commands["delete-account"]({ user_id: me.user_id }), left)}>
                {erase.pending ? "Deleting…" : "Delete it for good"}
              </Button>
              <Button onClick={() => setAsking(false)}>Keep it</Button>
            </>
          }
        >
          <p>Its runs, data and keys go with it. This cannot be undone.</p>
          <Field label={`Type ${confirm} to confirm`} value="" onType={setTyped} onCommit={() => undefined} />
          <Failure failure={erase.failure} />
        </Dialog>
      )}
    </>
  );
}

function Who({ me }: { me: MeResponse }) {
  return (
    <>
      <Facts
        rows={[
          ["Email", me.email ?? (me.provider ? `${provider(me.provider)} shared none` : "none, sign-in is off")],
          ...me.connected_accounts.map((a) => [`Signed in with ${provider(a.provider)}`, a.email ?? "no address shared"] as const),
          ["Account id", <code key="id">{me.user_id}</code>],
          ["May do", me.capabilities.length > 0 ? me.capabilities.join(", ") : "read only; whoever runs this server grants more"],
        ]}
      />
      {me.provider && me.available_providers.length > 0 && (
        <p className="quiet">
          Also offered here: {me.available_providers.map(provider).join(", ")}. Accounts do not link: signing in with one of them opens a separate account.
        </p>
      )}
      <Copy text={me.user_id}>Copy the id</Copy>
      <Leave me={me} />
    </>
  );
}

function Look() {
  const may = useMay();
  const theme = useTheme();
  const settings = shownData(useRead(userSettingsRead()));
  const cmd = useCommand<"settings">("preferences", ACCOUNT);
  return (
    <Section title="How it looks">
      <Choice label="Light or dark" options={[{ value: "light", label: "Light" }, { value: "dark", label: "Dark" }]} value={theme} onPick={applyTheme} />
      {settings && (
        <Tick
          label="Follow the host’s example run while I have none"
          checked={settings.demo_mode_enabled}
          disabled={cmd.pending !== null || !may("set-user-settings")}
          onTick={(on) => void cmd.run("settings", () => patchUserSettings({ demo_mode_enabled: on }))}
        />
      )}
      <Failure failure={cmd.failure} />
    </Section>
  );
}

function About() {
  const version = readyData(useRead(healthRead()))?.version ?? null;
  const release = readyData(useRead(meRead()))?.release ?? null;
  const past = readyData(useRead(bulletinsRead()))?.bulletins.filter((b) => b.dismissed) ?? [];
  const incidents = useIncidents();
  return (
    <>
      <p>{BRAND.description}</p>
      <Facts
        rows={[
          ["Version", version ?? "unknown"],
          ["Powered by", BRAND.provider.name],
          ["Published by", BRAND.publisher.name],
          BRAND.verification !== "verified" && ["Who made it", "self-declared, not verified by a signature"],
        ]}
      />
      {release && (release.state === "newer" || release.state === "unknown") && <Said {...release.said} />}
      <nav className="acts" aria-label="About">
        <a href={BRAND.url}>Home</a>
        <a href={BRAND.supportUrl}>Support</a>
        <a href={BRAND.license}>Licence</a>
        <a href={BRAND.legal.terms}>Terms</a>
        <a href={BRAND.legal.privacy}>Privacy</a>
        <a href={BRAND.legal.imprint}>Imprint</a>
      </nav>
      <p>
        {incidents.length === 0 ? "No request failed in the last day." : `${count(incidents.length, "kind")} of failure in the last day.`} The report holds ids and addresses, never your data.
      </p>
      <Copy text={() => formatDiagnostics({ version })}>Copy a report for support</Copy>
      {past.length > 0 && (
        <Lines label="Announcements you have read">
          {past.map((b) => (
            <Line key={b.id} title={b.text} sub={ago(b.posted_at)} />
          ))}
        </Lines>
      )}
    </>
  );
}

/** The account on one page: what is left, what is at work, and the rest folded; a link names the fold it opens. */
export function AccountSheet({ tab }: { tab: string | null }) {
  const me = useRead(meRead());
  const coupon = useRead(couponRead());
  return (
    <Sheet title="Your account" aside={shownData(me)?.name ?? undefined}>
      <Reading read={coupon} what="your allowance">
        {(c) => (
          <>
            <Allowance coupon={c} />
            <AtWork />
            <Fold title="Use your own keys" open={tab === "keys"}>
              <Keys coupon={c} />
            </Fold>
          </>
        )}
      </Reading>
      <Fold title="What was spent, over time" open={tab === "activity"}>
        <Activity />
      </Fold>
      <Tokens />
      <Fold title="What takes space" open={tab === "storage"}>
        <Storage />
      </Fold>
      <Look />
      <Section title="You">
        <Reading read={me} what="your account">
          {(m) => <Who me={m} />}
        </Reading>
      </Section>
      <Section title="About">
        <About />
      </Section>
    </Sheet>
  );
}
