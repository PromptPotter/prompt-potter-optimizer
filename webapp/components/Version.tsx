import { Fragment, useState } from "react";
import { Axis, Button, Choice, Copy, Facts, Failure, Field, Fold, Line, Lines, Plain, Reading, Said, Section, Sheet, Text, useOpen } from "@/components/ui";
import { commands, mintCommandId, roundRead, type VerifyStrategy } from "@/lib/api";
import {
  ARM_END_INFO,
  CELL_SET_NAME_WORDS,
  PASS_REFUSAL_INFO,
  VERIFY_STRATEGY_LABELS,
  type HierarchyCandidate,
  type VerifyReading,
} from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { goTo, hold, useAddress } from "@/lib/nav";
import { count, sampleTag, value, versionName } from "@/lib/format";
import { fieldsOf, movedOf, promptText, useAlong } from "@/lib/prompt";
import { parseCap } from "@/lib/refusal";
import { useRun } from "@/lib/state/run";
import { Flipped } from "./Rows";
import { Verdict } from "./Verdict";

/** The change this version is: the fields it touched, its own words marked, the rest folded. */
function Change({ version }: { version: HierarchyCandidate }) {
  const run = useRun();
  const { along, read } = useAlong(run, version);
  if (along === null)
    return (
      <Reading read={read} what="its prompt">
        {() => <p className="quiet">Its words are not on file.</p>}
      </Reading>
    );
  const last = along.length - 1;
  const fields = fieldsOf(along);
  const touched = fields.filter((f) => last > 0 && f.steps[last]?.text !== f.steps[last - 1]?.text);
  const moved = movedOf(along.slice(-2));
  return (
    <>
      <div className="stack">
        {(last === 0 ? fields : touched).map((f) => (
          <div key={f.id}>
            <h4 className="quiet">
              {f.label}
              {new Set(fields.map((x) => x.node)).size > 1 && ` · ${f.node}`}
            </h4>
            {f.field === "shots" ? <Plain text={f.steps[last]?.text ?? ""} /> : <Text steps={f.steps.slice(last === 0 ? 0 : -2)} />}
          </div>
        ))}
        {moved.length > 0 && (
          <Facts rows={moved.map((m) => [m.id, `${m.was} → ${m.now}`] as const)} />
        )}
        {last > 0 && touched.length === 0 && moved.length === 0 && <p>It changed no word and no setting: the same prompt, asked again.</p>}
      </div>
      {last > 0 && (
        <Fold title="The whole prompt, and its settings">
          {fields.map((f) => (
            <div key={f.id}>
              <h4 className="quiet">{f.label}</h4>
              <Text steps={f.steps} />
            </div>
          ))}
          <Facts rows={Object.entries(along[last]?.config ?? {}).filter(([id]) => !fields.some((f) => f.id === id))} />
          <Copy text={promptText(fields)}>Copy this version</Copy>
        </Fold>
      )}
    </>
  );
}

function Verified({ verify }: { verify: VerifyReading }) {
  return (
    <>
      <Facts
        rows={[
          [`Asked again, ${VERIFY_STRATEGY_LABELS[verify.strategy]}`, verify.label],
          ["This time", verify.fresh.fitness?.text ?? "not read"],
          ["Before", verify.recorded.fitness?.text ?? "not read"],
          verify.fitness_difference && ["Difference", verify.fitness_difference.text],
        ]}
      />
      {verify.held !== null && <p>{verify.held ? "It held up." : "It did not hold up."}</p>}
    </>
  );
}

/** Ask this version some examples it has not seen: costs money, so it is asked for by name and can be called off. */
function CheckAgain({ version }: { version: HierarchyCandidate }) {
  const run = useRun();
  const cmd = useCommand<"verify" | "cancel">("verify", version.address);
  const stop = useCommand<"cancel">("verify-cancel", version.address);
  const [n, setN] = useState("20");
  const [strategy, setStrategy] = useState<VerifyStrategy>("random");
  const [sent, setSent] = useState<string | null>(null);
  const [said, setSaid] = useState<string | null>(null);
  const admission = run.cycle.facts.verify;
  if (admission === null || !run.may("verify-candidate")) return null;
  const cap = parseCap(n, { integer: true, exclusive_minimum: 0 });
  const go = () => {
    const id = mintCommandId();
    setSent(id);
    void cmd.run(
      "verify",
      () =>
        commands["verify-candidate"](
          {
            address: run.address,
            candidate_id: version.facts.reading.arm.key,
            strategy,
            ...("value" in cap ? { samples: cap.value } : {}),
          },
          id,
        ),
      (r) =>
        setSaid("already_measured" in r ? `It has already been asked every example there is (${r.already_measured}).` : (r.refusal ?? null)),
    );
  };
  return (
    <Fold title="Check it again on other examples">
      <p className="quiet">Costs as many answers as you ask for, on this run&rsquo;s limit.</p>
      <Choice
        label="Which examples"
        options={(Object.entries(VERIFY_STRATEGY_LABELS) as [VerifyStrategy, string][]).map(([v, label]) => ({ value: v, label }))}
        value={strategy}
        onPick={setStrategy}
      />
      <Field label="How many" value={n} type="number" onType={setN} onCommit={setN} check={(t) => ("refused" in parseCap(t, { integer: true, exclusive_minimum: 0 }) ? "A whole number above zero." : null)} />
      {admission.refusal && <p className="quiet">{PASS_REFUSAL_INFO[admission.refusal]}</p>}
      <div className="acts">
        <Button disabled={!admission.can_run || cmd.pending !== null || "refused" in cap} onClick={go}>
          {cmd.pending ? "Asking…" : "Check it"}
        </Button>
        {cmd.pending && sent && (
          <Button disabled={stop.pending !== null} onClick={() => void stop.run("cancel", () => commands["cancel"]({ command_id: sent }))}>
            Call it off
          </Button>
        )}
      </div>
      {said && <Said label={said} />}
      <Failure failure={cmd.failure ?? stop.failure} />
    </Fold>
  );
}

/** One version: what it changed, on what evidence, what that did to the examples, and how far to believe it. */
export function VersionSheet({ at }: { at: string }) {
  const run = useRun();
  const open = useOpen();
  const { held } = useAddress();
  const version = run.versions.get(at) ?? null;
  const flying = run.dash?.current_round.candidates.find((c) => `r${c.reading.arm.round}/${c.reading.arm.key}` === at) ?? null;
  const reading = flying?.reading ?? version?.facts.reading ?? null;
  const round = Number(at.slice(1, at.indexOf("/")));
  const view = shownData(useRead(reading && !flying ? roundRead(run.address, round, run.seen.at) : null));
  if (reading === null)
    return (
      <Sheet title="A version">
        <Failure failure={{ message: "This run has no such version." }} />
      </Sheet>
    );
  const arm = flying ?? view?.candidates.find((c) => c.reading.arm.key === reading.arm.key) ?? null;
  const origin = version?.facts.standing === "origin";
  const vs = reading.vs_reference;
  // What the pair was read against, as the server chose it: not always the version it was written from.
  const ref = vs?.a?.address.arm ?? null;
  const against = ref ? run.versions.get(`r${ref.round}/${ref.key}`) : undefined;
  const grounded = arm?.evidence_grounding;
  const own = reading.own?.fitness ?? null;
  const name = versionName(reading.arm.label);
  const pin = version?.address ?? null;
  return (
    <Sheet
      title={name.charAt(0).toUpperCase() + name.slice(1)}
      aside={own && <strong className="num">{own.point}</strong>}
      foot={
        <>
          <a className="btn main" {...open("write", at)}>
            Change it and run
          </a>
          {pin && <Button onClick={() => hold(pin)}>{held.includes(pin) ? "Let go" : "Compare"}</Button>}
        </>
      }
    >
      <p>{reading.changes_description || (origin ? "The prompt you started from." : "It says nothing about what it changed.")}</p>
      {version && <Change version={version} />}
      {grounded && (
        <Section title="Why it tried this" aside={grounded.row !== null ? sampleTag(grounded.row) : undefined}>
          <blockquote className="quote">{grounded.citation}</blockquote>
        </Section>
      )}
      {reading.end && <Said tone={ARM_END_INFO[reading.end].tone} label={ARM_END_INFO[reading.end].sentence} />}
      {arm?.validation_failures.map((f, i) => (
        <Said key={i} tone="danger" label={`${f.axis ?? "It"}: ${f.value} — ${f.reason.replaceAll("_", " ")}`} sub={f.allowed.length > 0 ? `Allowed: ${f.allowed.join(", ")}` : null} />
      ))}
      {vs && (
        <Section title={ref ? `Against ${versionName(ref.label)}` : "Against the one before"}>
          <Verdict pair={vs} />
        </Section>
      )}
      {version && !origin && <Flipped version={version} against={against ?? null} />}
      {version && version.children.length > 0 && (
        <Section title="The runs it was measured by" aside={count(version.children.length, "run")}>
          <Lines>
            {version.children.flatMap((c) =>
              c.children.map((i) => (
                <Line
                  key={i.address}
                  mark={c.status.glyph}
                  title={c.label}
                  sub={c.caveat?.label ?? c.status.label}
                  value={i.label}
                  onPress={() => goTo(i.address)}
                />
              )),
            )}
          </Lines>
        </Section>
      )}
      {reading.verify && (
        <Section title="Checked again">
          <Verified verify={reading.verify} />
        </Section>
      )}
      {version && <CheckAgain version={version} />}
      <Fold title="Every number of it">
        {own && <Axis est={own} span={[0, 1]} />}
        <Facts
          rows={[
            own && ["Right answers", own.text],
            reading.own?.composite && ["Score it is chosen by", reading.own.composite.text],
            reading.bench?.level && ["On the examples kept aside", reading.bench.level.text],
            reading.on_origin_panel && ["On the start's own examples", value(reading.on_origin_panel.rate)],
            reading.samples.count && [reading.samples.count.label, reading.samples.count.value],
            ["Examples answered", `${value(reading.samples.scored)} of ${value(reading.samples.expected)}`],
            reading.samples.cached !== null && ["Already on file, not paid again", String(reading.samples.cached)],
            reading.tokens && ["Tokens in / out", `${reading.tokens.input_text} / ${reading.tokens.output_text}`],
            reading.prefix?.share_text && ["Prompt cache", reading.prefix.share_text],
            reading.spend && ["Cost", reading.spend.reading],
            reading.criterion_reads !== "" && ["Scored by", reading.criterion_reads],
            vs?.state === "read" && ["Compared", CELL_SET_NAME_WORDS[vs.cell_set.name]],
            ["Its name in every file", <code key="k">{`${reading.arm.label} · ${reading.arm.key}`}</code>],
          ]}
        />
        {version && version.facts.variations.length > 0 && (
          <p className="quiet">
            Written by{" "}
            {version.facts.variations.map((v, i) => (
              <Fragment key={i}>
                {i > 0 && ", "}
                {v.node} ({v.loci.join(", ")})
              </Fragment>
            ))}
          </p>
        )}
        {version?.facts.donor_note && <p className="quiet">{version.facts.donor_note}</p>}
        {version?.facts.gene_sources?.map((g, i) => (
          <p key={i} className="quiet">
            {[g.source, g.note].filter(Boolean).join(": ")}
          </p>
        ))}
      </Fold>
      {!origin && arm && arm.built_from.length > 0 && (
        <Lines label="What wrote it">
          {arm.built_from.map((b) => (
            <Line key={`${b.call_id}${b.item}`} title="Read the call that wrote it" sub={`${b.node} · ${b.item}`} to={["step", `${b.node}@${round}:${b.call_id}`]} />
          ))}
        </Lines>
      )}
      {!flying && version && <a className="btn" {...open("examples", at)}>Every example it was asked</a>}
    </Sheet>
  );
}
