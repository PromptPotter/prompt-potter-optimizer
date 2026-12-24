import { useState } from "react";
import { Button, Choice, Dialog, Facts, Failure, Field, Fold, Line, Lines, Said, Section, Sheet, Tick } from "@/components/ui";
import { commands } from "@/lib/api";
import {
  CAP_AXIS_INFO,
  LOOKAHEAD_WORDS,
  RUN_PHASE_INFO,
  SPEND_KIND_BOUGHT_WORDS,
  SPEND_KIND_LABELS,
  type CapAxis,
  type CapReading,
  type MeteredSpend,
  type SpendByRound,
} from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { wordKeys } from "@/lib/api/words";
import { count } from "@/lib/format";
import { capText, parseCap, type Cap } from "@/lib/refusal";
import { useRun } from "@/lib/state/run";

const LIMIT: Record<CapAxis, string> = { usd: "Money", tokens: "Tokens", rounds: "Rounds", wall_clock_s: "Time" };

/** One limit: how much of it is used, and what it stops. */
function Used({ cap }: { cap: CapReading }) {
  const axis = CAP_AXIS_INFO[cap.axis];
  const line = (key: string) => cap.lines.find((l) => l.key === key)?.label;
  return (
    <Line
      title={LIMIT[cap.axis]}
      sub={line("used")}
      value={cap.armed === null ? "no limit" : `of ${capText(axis, cap.armed)}`}
      under={
        cap.fill !== null && (
          <span className="bar" aria-hidden="true">
            <i className={cap.fill >= 1 && cap.axis !== "rounds" ? "hot" : undefined} style={{ transform: `scaleX(${Math.min(1, cap.fill)})` }} />
          </span>
        )
      }
    />
  );
}

type Typed = Partial<Record<CapAxis, string>>;

/** The limits as fields: one send of what was changed alone, asked again where it would end the run. */
function Change({ caps, overshoot }: { caps: readonly CapReading[]; overshoot: boolean }) {
  const run = useRun();
  const cmd = useCommand<"set-limits">("limits", run.address);
  const [typed, setTyped] = useState<Typed>({});
  const [over, setOver] = useState<boolean | null>(null);
  const [asking, setAsking] = useState(false);
  const refusedWhy = run.mayNot("set-limits");
  if (!run.may("set-limits")) return refusedWhy ? <Said {...refusedWhy} /> : null;
  const shown = (c: CapReading) => (c.asked === null ? "" : String(c.asked / CAP_AXIS_INFO[c.axis].scale));
  const changed = caps.flatMap((c): { cap: CapReading; to: Cap }[] => {
    const text = typed[c.axis];
    return text === undefined || text.trim() === shown(c) ? [] : [{ cap: c, to: parseCap(text, CAP_AXIS_INFO[c.axis]) }];
  });
  const wrong = changed.some((c) => "refused" in c.to);
  const ends = changed.filter((c) => "value" in c.to && c.cap.used !== null && c.to.value <= c.cap.used);
  const moved = over !== null && over !== overshoot;
  const send = () => {
    setAsking(false);
    const budget = Object.fromEntries(changed.map(({ cap, to }) => [cap.axis, "value" in to ? to.value : ("unbounded" as const)]));
    void cmd.run(
      "set-limits",
      () => commands["set-limits"]({ address: run.address, budget, ...(moved && { overshoot: over }) }),
      () => {
        setTyped({});
        setOver(null);
      },
    );
  };
  return (
    <div className="stack">
      <div className="fields pair">
        {caps.map((c) => {
          const axis = CAP_AXIS_INFO[c.axis];
          return (
            <Field
              key={`${c.axis}${c.asked}`}
              label={`${LIMIT[c.axis]}, in ${axis.unit}`}
              type="number"
              value={typed[c.axis] ?? shown(c)}
              placeholder="no limit"
              check={(t) => ("refused" in parseCap(t, axis) ? "It cannot be that." : null)}
              onType={(t) => setTyped((now) => ({ ...now, [c.axis]: t }))}
              onCommit={(t) => setTyped((now) => ({ ...now, [c.axis]: t }))}
            />
          );
        })}
      </div>
      <Tick
        label={
          <>
            Count the average price of a call against the limit, not the highest
            <span className="line-sub">More calls fit under it. One that costs more than the average can go a little past it.</span>
          </>
        }
        checked={over ?? overshoot}
        onTick={setOver}
      />
      <div className="acts">
        <Button disabled={wrong || (changed.length === 0 && !moved) || cmd.pending !== null} onClick={() => (ends.length > 0 ? setAsking(true) : send())}>
          {cmd.pending ? "Setting…" : "Set the limits"}
        </Button>
      </div>
      <p className="quiet">Empty means no limit. The run takes them up at its next round.</p>
      <Failure failure={cmd.failure} />
      {asking && (
        <Dialog
          title="This ends the run"
          onClose={() => setAsking(false)}
          foot={
            <>
              <Button danger onClick={send}>
                Set it and end the run
              </Button>
              <Button onClick={() => setAsking(false)}>Keep the limits</Button>
            </>
          }
        >
          {ends.map(({ cap }) => (
            <p key={cap.axis}>
              {LIMIT[cap.axis]}: {cap.lines.find((l) => l.key === "used")?.label} already. It stops after this round.
            </p>
          ))}
        </Dialog>
      )}
    </div>
  );
}

const Share = ({ of, most }: { of: number; most: number }) =>
  most > 0 && (
    <span className="share" aria-hidden="true">
      <i style={{ transform: `scaleX(${of / most})` }} />
    </span>
  );

/** What the money bought, largest share drawn longest; a kind nothing was sent for is left out, never a zero row. */
function Bought({ spend }: { spend: MeteredSpend }) {
  const kinds = wordKeys(SPEND_KIND_BOUGHT_WORDS).flatMap((k) => {
    const at = spend.kinds[k];
    return at?.sent ? [{ k, at }] : [];
  });
  const most = Math.max(...kinds.map(({ at }) => at.billed_usd));
  return (
    <Section title="What it bought">
      {kinds.length === 0 && <p className="quiet">Nothing was asked yet.</p>}
      <Lines label="What the money bought">
        {kinds.map(({ k, at }) => (
          <Line
            key={k}
            title={SPEND_KIND_BOUGHT_WORDS[k]}
            sub={count(at.tokens, "token")}
            value={at.billed_usd_text}
            under={<Share of={at.billed_usd} most={most} />}
          />
        ))}
      </Lines>
      <Fold title="Exactly how it is counted">
        <p>{spend.billed_beside_incurred}</p>
        {spend.replay_line && <p>{spend.replay_line}</p>}
        <p>{spend.buckets_line}</p>
        <Facts
          rows={kinds.flatMap(({ k, at }) => [
            [`${SPEND_KIND_LABELS[k]}, priced at our rate`, at.rate_priced_usd_text] as const,
            at.reasoning_tokens !== null && ([`${SPEND_KIND_LABELS[k]}, thinking`, count(at.reasoning_tokens, "token")] as const),
            at.prefix.share_text !== null && ([`${SPEND_KIND_LABELS[k]}, prompt reused by the provider`, at.prefix.share_text] as const),
          ])}
        />
      </Fold>
    </Section>
  );
}

/** Round by round: a bar a round, its served reading under it. */
function Rounds({ by }: { by: SpendByRound }) {
  const most = Math.max(...by.billed_usd);
  return (
    <Section title="Round by round">
      {by.empty !== null ? (
        <p className="quiet">{by.empty}</p>
      ) : (
        <Lines label="Spent in each round">
          {by.rounds.map((r, i) => (
            <Line
              key={r}
              title={r === 0 ? "Your prompt" : `Round ${r}`}
              value={by.billed_text[i]}
              under={<Share of={by.billed_usd[i]!} most={most} />}
            />
          ))}
        </Lines>
      )}
      {by.empty === null && (
        <Fold title="By kind">
          {by.readings.map((r) => (
            <p key={r} className="quiet">
              {r}
            </p>
          ))}
        </Fold>
      )}
    </Section>
  );
}

/** How much is asked at once: faster, for calls it may throw away. */
function Speed() {
  const run = useRun();
  const cmd = useCommand<"set-sample-lookahead">("speed", run.address);
  const l = run.dash?.lookahead;
  if (!l || !run.may("set-sample-lookahead")) return null;
  const set = (next: { cells?: number | "max"; abreast?: number | "all"; auto?: boolean }) =>
    void cmd.run("set-sample-lookahead", () =>
      commands["set-sample-lookahead"]({ address: run.address, cells: l.pressed, abreast: l.abreast, auto: l.auto, ...next }),
    );
  const busy = cmd.pending !== null;
  const locked = l.depths.every((d) => !d.pickable);
  return (
    <Section title="Speed" aside={l.max_speed ? "as fast as it goes" : l.flight === "" ? undefined : null}>
      {l.auto_refusal && <p className="quiet">{LOOKAHEAD_WORDS[l.auto_refusal]}</p>}
      <Failure failure={cmd.failure} />
      {!locked && (
        <div className="stack">
          <Tick
            label={
              <>
                As fast as it goes
                <span className="line-sub">{LOOKAHEAD_WORDS.max_speed_hint}</span>
              </>
            }
            checked={l.max_speed}
            disabled={busy}
            onTick={(on) => set(on ? { cells: "max", abreast: "all" } : { cells: 1, abreast: 1 })}
          />
          <Fold title="Set it by hand">
            <p className="quiet">Answers waited for at once, for each version</p>
            <Choice
              label="Answers waited for at once, for each version"
              options={l.depths.map((d) => ({ value: String(d.cells), label: d.label, disabled: !d.pickable }))}
              value={String(l.pressed)}
              disabled={busy}
              onPick={(v) => set({ cells: v === "max" ? "max" : Number(v) })}
            />
            <p className="quiet">Versions asked at once</p>
            <Choice
              label="Versions asked at once"
              options={l.abreasts.map((a) => ({ value: String(a.abreast), label: a.label, disabled: !a.pickable }))}
              value={String(l.abreast)}
              disabled={busy}
              onPick={(v) => set({ abreast: v === "all" ? "all" : Number(v) })}
            />
            <Tick label="Keep it for every round, not this one alone" checked={l.auto} disabled={busy || l.auto_refusal !== null} onTick={(auto) => set({ auto })} />
          </Fold>
          <p className="quiet">
            {l.flight} {l.shallow} {l.affordable}
          </p>
        </div>
      )}
    </Section>
  );
}

export function MoneySheet() {
  const run = useRun();
  const { dash } = run;
  if (!dash)
    return (
      <Sheet title="Money">
        <p className="quiet">This run has no record of its spending yet.</p>
      </Sheet>
    );
  const caps = dash.caps.caps;
  const walks = RUN_PHASE_INFO[run.cycle.state.status.run_phase].walks;
  const change = <Change caps={caps} overshoot={dash.run_limits.overshoot} />;
  return (
    <Sheet title="Money" aside={dash.live ? "counting" : undefined}>
      <Lines label="Limits">
        {caps
          .filter((c) => c.used !== null || c.armed !== null)
          .map((c) => (
            <Used key={c.axis} cap={c} />
          ))}
      </Lines>
      {dash.overshot?.said && <Said {...dash.overshot.said} />}
      {walks ? <Section title="Change the limits">{change}</Section> : <Fold title="Change the limits">{change}</Fold>}
      <Bought spend={dash.spend_metered} />
      <Rounds by={dash.spend_by_round} />
      {run.cycle.climb && (
        <Section title="What the gain cost">
          <p>{run.cycle.climb.label.replaceAll(" · ", ", ")}</p>
        </Section>
      )}
      <Speed />
    </Sheet>
  );
}
