// The one place to act: type, or press what fits the moment. What is typed is looked up among everything this
// conversation can show; the presses come from what the server offers now.

import { useRef, useState, type ReactNode } from "react";
import { datasetIndexRead } from "@/lib/api";
import { STOP_REASON_INFO } from "@/lib/api/types";
import { liftOf } from "@/lib/derivations";
import { fmtDuration } from "@/lib/format";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { armKey, useDash, usePipeline, useTree } from "@/lib/run";
import { useSetup } from "@/lib/setup";
import { openBox, openThread, usePlace, YOU, type BoxKind } from "@/lib/thread";
import { useHeldOut, useRunControl } from "./acts";
import { startable, useBring } from "./Home";
import { ASKS } from "./boxes/asks";
import { words } from "./boxes/knobs";
import { inOrder } from "./boxes/nodes";
import { Failure, IconButton, List, Quiet, type Row } from "./ui";

interface Chip {
  key: string;
  label: string;
  onPress: () => void;
  main?: boolean;
  busy?: boolean;
  off?: boolean;
}
interface Found extends Row {
  // What else its reader may call it.
  also?: string;
}

const boxFound = (kind: BoxKind): Found => ({ key: kind, line: ASKS[kind].ask, also: ASKS[kind].also, onPress: () => openBox(kind) });
const boxChip = (kind: BoxKind): Chip => ({ key: kind, label: ASKS[kind].chip, onPress: () => openBox(kind) });

function find(all: readonly Found[], text: string): Found[] {
  const said = text.toLowerCase().split(/\s+/).filter(Boolean);
  const of = (f: Found) => `${typeof f.line === "string" ? f.line : ""} ${typeof f.sub === "string" ? f.sub : ""} ${f.lead ?? ""} ${f.also ?? ""}`.toLowerCase();
  return all.filter((f) => said.every((w) => of(f).includes(w)));
}

const SHOWN = 7;
function AskLine({ chips, all, placeholder, said, onText }: { chips: readonly Chip[]; all: readonly Found[]; placeholder: string; said?: ReactNode; onText?: ((text: string) => void) | null }) {
  const [text, setText] = useState("");
  const [on, setOn] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const typed = text.trim();
  const found = typed === "" ? all : find(all, typed);
  const done = () => {
    setText("");
    setOn(false);
    input.current?.blur();
  };
  const press = (f: Found) => {
    done();
    f.onPress?.();
  };
  const send = () => {
    if (typed === "") return;
    if (onText) {
      onText(typed);
      return done();
    }
    if (found[0]) press(found[0]);
  };
  return (
    <div
      className="ask-line"
      role="search"
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) setOn(false);
      }}
      onKeyDown={(e) => {
        if (e.key === "Escape") done();
      }}
    >
      {on && !onText ? (
        <div className="found" aria-live="polite">
          {found.length === 0 ? <Quiet>Nothing here goes by that. This line finds things and opens them; it answers no questions.</Quiet> : <List key={typed} name="What you can ask" head={SHOWN} rows={found.map((f) => ({ ...f, onPress: () => press(f) }))} />}
        </div>
      ) : null}
      {said ? <div className="line-said">{said}</div> : null}
      <div className="chips" role="group" aria-label="What you can do now">
        {chips.map((c) => (
          <button key={c.key} type="button" className={c.main ? "act is-main" : "act"} disabled={c.off || c.busy} aria-busy={c.busy || undefined} onClick={c.onPress}>
            {c.label}
          </button>
        ))}
      </div>
      <div className="line-in">
        <input
          ref={input}
          type="text"
          value={text}
          placeholder={placeholder}
          aria-label={placeholder}
          enterKeyHint="go"
          autoComplete="off"
          onFocus={() => setOn(true)}
          onChange={(e) => {
            setText(e.target.value);
            setOn(true);
          }}
          onKeyDown={(e) => {
            if (e.key === "Enter") send();
          }}
        />
        {typed === "" ? null : <IconButton icon="send" label={onText ? "Send" : "Open the first"} onPress={send} />}
      </div>
    </div>
  );
}

function useConversationsFound(): Found[] {
  const { started } = useRegistry();
  return started.map((c) => ({ key: c.address, line: c.label, sub: c.state.status.label, also: c.tags.map((t) => t.label).join(" "), onPress: () => openThread(c.address) }));
}

const YOURS: readonly BoxKind[] = ["profile", "usage", "keys", "activity", "preferences", "storage", "app"];

export function HomeLine() {
  const bring = useBring();
  const datasets = shownData(useRead(datasetIndexRead()))?.datasets ?? [];
  const conversations = useConversationsFound();
  const { running, started } = useRegistry();
  const chips: Chip[] = started.filter((c) => running.some((r) => r.parent === c.address)).map((c) => ({ key: c.address, label: `Running: ${c.label}`, onPress: () => openThread(c.address) }));
  const all: Found[] = [
    ...conversations,
    ...datasets.filter(startable).map((d) => ({ key: `data.${d.name}`, line: `Start from ${d.title ?? d.name}`, sub: d.summary, also: d.name, onPress: () => bring.dataset(d.name) })),
    { key: YOU, line: "Your account", also: YOURS.map((k) => ASKS[k].also).join(" "), onPress: () => openThread(YOU) },
  ];
  return <AskLine chips={chips} all={all} placeholder="Find a conversation or some examples" said={<Failure failure={bring.failure} />} />;
}

export function AccountLine() {
  const conversations = useConversationsFound();
  return <AskLine chips={[]} all={[...YOURS.map(boxFound), ...conversations]} placeholder="Find a setting or a conversation" />;
}

export function DraftLine() {
  const { draft, edit, resolve, held, start, starting, previewed, form, saving, thinking } = useSetup();
  const price = previewed?.price ?? null;
  const roots = form?.compared.roots.length ?? 0;
  const ready = held === null && starting === null;
  const open = draft?.readiness.gaps.length ?? NaN;
  // Until the task is said, what is typed here is the task.
  const tasks = draft !== null && !draft.held.raw_task_description && draft.readiness.gaps.some((g) => g.field === "task_description");
  const all: Found[] = [boxFound("nodes"), ...(draft?.active_steps ?? []).map((s) => ({ key: s, line: `What does ${words(s)} do?`, onPress: () => openBox("node", `target.${s}`) })), { key: "home", line: "All conversations", onPress: () => openThread(null) }];
  return (
    <AskLine
      placeholder={tasks ? "Say what it should do with each example" : "Find a step to look at"}
      onText={tasks ? (text) => void edit({ raw_task_description: text }).then((ok) => ok && resolve(true)) : null}
      all={all}
      said={
        starting !== null ? (
          <Quiet>{starting}</Quiet>
        ) : held !== null ? (
          <Quiet>{thinking ? "Potter is reading your examples." : open > 0 ? `It can start once ${open === 1 ? "one question is" : `${open} questions are`} answered.` : held}</Quiet>
        ) : price ? (
          <p>{[price.usd_text === null ? null : `At most ${price.usd_text}`, price.wall_clock_s === null ? null : `at most ${fmtDuration(price.wall_clock_s)}`].filter(Boolean).join(", ")}</p>
        ) : null
      }
      chips={[{ key: "start", label: starting !== null ? "Starting" : roots > 1 ? `Start ${roots} runs` : "Start", onPress: start, main: true, off: !ready || saving, busy: starting !== null }, boxChip("nodes")]}
    />
  );
}

export function RunLine() {
  const run = useRunControl();
  const held = useHeldOut();
  const { cycle, candidates, campaign } = useTree();
  const { dash } = useDash();
  const { served } = usePipeline();
  const conversations = useConversationsFound();
  const { boxes } = usePlace();
  const facts = cycle?.facts ?? null;
  const live = dash?.live === true;
  const pick = facts?.standing?.selection ?? null;
  const better = pick !== null && pick.round > 0;
  const read = facts?.bench ? liftOf(facts.bench.vs_origin) : null;
  const grades = held.offered && !live && held.why === null;
  const stop = cycle?.state.stop?.stop_reason ?? null;
  const concluded = stop !== null && STOP_REASON_INFO[stop].outcome === "success";
  const isOpen = (kind: BoxKind) => boxes.some((b) => b.kind === kind);

  const chips: Chip[] = [];
  if (held.grading) {
    if (held.stop) chips.push({ key: "stop", label: "Stop the check", onPress: held.stop, busy: held.stopping });
  } else if (grades) chips.push({ key: "grade", label: `Check on ${held.size === null ? "" : `${held.size} `}unseen examples`, onPress: held.grade, main: true });
  if (better && !live) chips.push({ key: "take", label: "Take this prompt", onPress: () => openBox("take"), main: !grades && !held.grading });
  if (run.offers) chips.push({ key: "run", label: run.busy ?? (run.offers === "pause" ? "Pause" : run.offers === "resume" || !concluded ? "Go on" : "Run more rounds"), onPress: run.press, main: !grades && (live || !better), busy: run.busy !== null });
  if (run.step && run.busy === null) chips.push({ key: "step", label: "Just one more round", onPress: run.step });
  if (better && pick) chips.push({ key: "why", label: `Why ${pick.label}?`, onPress: () => openBox("candidate", armKey(pick)) });
  for (const kind of (live ? ["speed", "rows", "nodes", "money"] : ["rows", "compare", "money"]) as BoxKind[]) if (!isOpen(kind)) chips.push(boxChip(kind));

  const all: Found[] = [
    ...(["answer", "run", "setup", "rows", "nodes", "family", "money", "speed", "compare", "history", "take", "files", "about"] as const).map(boxFound),
    ...candidates.map((c) => {
      const { arm, role, changes_description } = c.facts.reading;
      return { key: c.address, line: role === "origin" ? "How good is my own prompt?" : `Why ${arm.label}?`, sub: changes_description, also: "candidate prompt", onPress: () => openBox("candidate", armKey(arm)) };
    }),
    ...(["target", "optimizer"] as const).flatMap((scope) =>
      inOrder((scope === "target" ? served?.view : served?.optimizer_setup.view) ?? null).map((n) => ({ key: `${scope}.${n.id}`, line: `What does ${words(n.id)} do?`, sub: n.description, also: "step node", onPress: () => openBox("node", `${scope}.${n.id}`) })),
    ),
    ...conversations.filter((c) => c.key !== campaign?.address),
  ];
  return (
    <AskLine
      placeholder="Ask for anything here"
      all={all}
      chips={chips}
      said={
        <>
          {run.note ? <Quiet>{run.note}</Quiet> : null}
          {run.offers === null && run.refusal ? <Quiet>{run.refusal}</Quiet> : null}
          {held.grading ? <Quiet>Checking on examples the search never saw{held.count ? `: ${held.count}` : ""}</Quiet> : null}
          {!live && read === null && better && held.offered && held.why ? <Quiet>{held.why}</Quiet> : null}
          <Failure failure={run.failure ?? held.failure} />
        </>
      }
    />
  );
}
