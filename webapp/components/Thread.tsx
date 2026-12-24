// The page: a conversation, its boxes in the order they were asked for, and the line they are asked on. On a wide
// screen the list of conversations stands left of it and the box drawn large right of it.

import { useEffect, useRef, useState, type ReactNode, type RefObject } from "react";
import { commands, failurePasses, healthRead, meRead } from "@/lib/api";
import { TONES, type Said } from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { failureOf, readyData, useRead } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import type { ReadFailure } from "@/lib/read-cache";
import { RunProvider, useDash, useRun, useSubject, useTree } from "@/lib/run";
import { SetupProvider, useSetup } from "@/lib/setup";
import { useAuth } from "@/lib/state/auth";
import { ACCOUNT_BOXES, boxId, draftOf, goTo, look, openThread, ref, revealed, STANDING, usePlace, useScreen, useWide, YOU, type BoxRef } from "@/lib/thread";
import { Box, type Where } from "./box";
import { KINDS } from "./boxes";
import { liveSentence } from "./boxes/run";
import { SignIn } from "./Gates";
import { Conversations, Start } from "./Home";
import { AccountLine, DraftLine, HomeLine, RunLine } from "./Line";
import { Act, Icon, IconButton, Reading, Say } from "./ui";

export function App() {
  const { status } = useAuth();
  const { subject } = usePlace();
  const wide = useWide();
  if (status === "loading")
    return (
      <main className="middle">
        <p className="quiet wait" role="status">
          Looking up who you are
        </p>
      </main>
    );
  if (status === "unauthed")
    return (
      <main className="middle is-door">
        <SignIn />
      </main>
    );
  return (
    <div className="app">
      {wide ? (
        <nav className="side" aria-label="Conversations">
          <Conversations />
        </nav>
      ) : null}
      <Open key={subject} subject={subject} />
    </div>
  );
}

function Open({ subject }: { subject: string | null }) {
  const draft = draftOf(subject);
  if (subject === null) return <Home />;
  if (subject === YOU)
    return (
      <Conversation name="You" line={<AccountLine />}>
        {ACCOUNT_BOXES}
      </Conversation>
    );
  if (draft !== null)
    return (
      <SetupProvider draftId={draft}>
        <DraftThread />
      </SetupProvider>
    );
  return <RunOf subject={subject} />;
}

function Home() {
  const wide = useWide();
  const { unread } = useScreen();
  return (
    <main className="middle">
      <Alert own={null} />
      <div className="thread">
        {unread ? <Say said={{ tone: "attention", label: "That link is from an older version of this page.", sub: "Pick the conversation from the list." }} /> : null}
        <Start />
        {wide ? null : <Conversations />}
      </div>
      <HomeLine />
    </main>
  );
}

const SETUP = [ref("setup")];
const OPEN_SETUP = { setup: false };
function DraftThread() {
  const { draft, read } = useSetup();
  return (
    <Conversation name={draft?.held.slug ?? "New"} line={<DraftLine />} failure={failureOf(read)} folds={OPEN_SETUP}>
      {SETUP}
    </Conversation>
  );
}

// `bare` is the same thread with nothing round it, as a chat host draws it.
export function RunOf({ subject, standing = STANDING, bare = false }: { subject: string; standing?: readonly BoxRef[]; bare?: boolean }) {
  const { read, address, campaign } = useSubject(subject);
  if (address === null || campaign === null) {
    const gone = read === null || failureOf(read)?.kind === "gone";
    return (
      <main className="middle">
        <div className="thread">
          {gone ? (
            <Say said={{ tone: "attention", label: bare ? "The run this box drew is gone. Ask for another in the chat." : "This campaign no longer exists.", sub: "What a deleted campaign measured stays in the archive." }}>
              {bare ? null : <Act label="Back to all of them" onPress={() => openThread(null)} />}
            </Say>
          ) : (
            <Reading read={read} what="this conversation">
              {() => null}
            </Reading>
          )}
        </div>
      </main>
    );
  }
  return (
    <RunProvider address={address} campaign={campaign}>
      <RunThread standing={standing} bare={bare} />
    </RunProvider>
  );
}

function RunThread({ standing, bare }: { standing: readonly BoxRef[]; bare: boolean }) {
  const { campaign, cycle, read } = useTree();
  const { dash } = useDash();
  const live = dash?.live === true;
  return (
    <Conversation
      name={campaign?.label ?? "…"}
      state={live ? <LiveLine /> : null}
      line={bare ? null : <RunLine />}
      failure={failureOf(read)}
      said={dash?.said ?? null}
      largest={bare ? null : "run"}
      bare={bare}
      folds={{ setup: true, run: !live, answer: live || cycle === null }}
    >
      {standing}
    </Conversation>
  );
}

// The run's sentence at the top of the screen while its own box is out of sight.
function LiveLine() {
  const { dash } = useDash();
  const [seen, setSeen] = useState(true);
  useEffect(() => {
    const box = document.querySelector('[data-box="run"]');
    if (!box) return;
    const watch = new IntersectionObserver(([e]) => setSeen(e?.isIntersecting ?? true));
    watch.observe(box);
    return () => watch.disconnect();
  }, []);
  return seen || !dash ? null : (
    <button type="button" className="top-live" onClick={() => goTo("run")}>
      {liveSentence(dash)}
    </button>
  );
}

const NO_FOLDS: Readonly<Record<string, boolean>> = {};
function Conversation({
  name,
  state = null,
  line,
  failure = null,
  said = null,
  largest = null,
  bare = false,
  folds = NO_FOLDS,
  children,
}: {
  name: string;
  state?: ReactNode;
  line: ReactNode;
  failure?: ReadFailure | null;
  said?: Said | null;
  // The box drawn beside the thread while its reader has picked none.
  largest?: string | null;
  bare?: boolean;
  folds?: Readonly<Record<string, boolean>>;
  children: readonly BoxRef[];
}) {
  const place = usePlace();
  const wide = useWide() && !bare;
  const [index, setIndex] = useState(false);
  const boxes = [...children, ...place.boxes.filter((b) => !children.some((s) => boxId(s) === boxId(b)))];
  const asked = place.big ?? (wide ? largest : null);
  const big = boxes.find((b) => boxId(b) === asked) ?? null;
  const thread = useRef<HTMLDivElement>(null);
  useReveal(thread);
  const draw = (box: BoxRef, where: Where) => {
    const standing = children.includes(box);
    return <Box key={boxId(box)} id={boxId(box)} box={box} def={KINDS[box.kind]} where={where} folded={folds[boxId(box)] ?? standing} standing={standing} wide={wide} />;
  };
  return (
    <>
      <main className="middle" inert={big !== null && !wide}>
        {bare ? null : (
          <header className="top">
            {wide ? null : <IconButton icon="home" label="All conversations" onPress={() => openThread(null)} />}
            <h1>
              <button type="button" className="top-name" aria-expanded={index} onClick={() => setIndex(!index)}>
                <span>{name}</span>
                <Icon name="fold" />
              </button>
            </h1>
            {state}
            {index ? <Index boxes={boxes} onDone={() => setIndex(false)} /> : null}
          </header>
        )}
        <Alert own={said} failure={failure} />
        <Look />
        <div className="thread" ref={thread}>
          {boxes.map((b) => draw(b, b === big ? "away" : "thread"))}
        </div>
        {line}
      </main>
      {big ? <aside className={wide ? "beside" : "over"}>{draw(big, wide ? "beside" : "full")}</aside> : null}
    </>
  );
}

// Every box by its question and its answer: the way back up a long thread.
function Index({ boxes, onDone }: { boxes: readonly BoxRef[]; onDone: () => void }) {
  return (
    <ul className="index list" aria-label="What this conversation holds">
      {boxes.map((b) => {
        const { Ask, Line } = KINDS[b.kind];
        return (
          <li key={boxId(b)}>
            <button
              type="button"
              className="row"
              onClick={() => {
                goTo(boxId(b));
                onDone();
              }}
            >
              <span className="line">
                <span>
                  <Ask k={b.key} />
                </span>
                <small>
                  <Line k={b.key} />
                </small>
              </span>
            </button>
          </li>
        );
      })}
    </ul>
  );
}

// Another moment, another set of examples or another rule than the run's own: said over the thread until it is left.
function Look() {
  const { at, samples, lens } = usePlace();
  if (at === null && samples === null && lens === null) return null;
  return (
    <div className="look">
      {at !== null ? (
        <Say said={{ tone: "attention", label: "This is the run as it stood earlier." }}>
          <Act label="Back to now" onPress={() => look({ at: null })} />
        </Say>
      ) : null}
      {samples !== null ? (
        <Say said={{ tone: "attention", label: `Every number here is read on ${samples.length} picked examples only.` }}>
          <Act label="All examples again" onPress={() => look({ samples: null })} />
        </Say>
      ) : null}
      {lens !== null ? (
        <Say said={{ tone: "attention", label: "What if it had been scored by another rule? Nothing here was run that way.", sub: lens }}>
          <Act label="Its own rule again" onPress={() => look({ lens: null })} />
        </Say>
      ) : null}
    </div>
  );
}

// The loudest thing that is wrong, in one line, with the one press that helps.
function Alert({ own, failure = null }: { own: Said | null; failure?: ReadFailure | null }) {
  const listed = failureOf(useRegistry().read);
  const page = readyData(useRead(healthRead()))?.webapp ?? null;
  const release = readyData(useRead(meRead()))?.release ?? null;
  const lost = failure ?? listed;
  const row = (label: string, sub: string | null): Said => ({ key: "connection", tone: "danger", label, value: null, sub, detail: null });
  const connection =
    lost === null || lost.kind === "gone"
      ? null
      : lost.kind === "transient"
        ? row("The connection to the server is lost.", "What you see is the last that arrived. It tries again by itself.")
        : row(lost.message, failurePasses(lost.kind) ? "It tries again by itself." : null);
  const loud = own && (own.tone === "danger" || own.tone === "warn") ? own : null;
  const said = connection ?? [loud, page, release?.state === "security" ? release.said : null].filter((r) => r !== null).sort((a, b) => TONES.indexOf(b.tone) - TONES.indexOf(a.tone))[0];
  if (!said) return null;
  return (
    <div className="alert" aria-live="polite">
      <Say said={said}>{said === loud && said.key === "round_critical" ? <PauseIt /> : null}</Say>
    </div>
  );
}
function PauseIt() {
  const { address } = useRun();
  const { dash } = useDash();
  const cmd = useCommand<"pause">("alert", address);
  return dash?.admission.offers === "pause" ? <Act label="Pause it" main busy={cmd.pending !== null && "Pausing"} failure={cmd.failure} onPress={() => void cmd.run("pause", () => commands.pause({ address }))} /> : null;
}

// Goes to the box just asked for, or to where the thread was left, and holds it there while the boxes above are
// still arriving; the reader's own scroll ends that.
const HOLDS_MS = 2500;
function useReveal(thread: RefObject<HTMLDivElement | null>): void {
  const { reveal } = useScreen();
  useEffect(() => {
    const el = thread.current;
    if (reveal === null || el === null) return;
    const move = () => {
      if ("y" in reveal) return window.scrollTo(0, reveal.y);
      document.querySelector(`[data-box="${CSS.escape(reveal.box)}"]`)?.scrollIntoView({ block: "start" });
    };
    move();
    const grown = new ResizeObserver(move);
    grown.observe(el);
    const done = () => {
      grown.disconnect();
      revealed();
    };
    const timer = setTimeout(done, HOLDS_MS);
    const ends = ["wheel", "touchmove", "keydown", "pointerdown"] as const;
    for (const e of ends) window.addEventListener(e, done, { once: true, passive: true });
    return () => {
      clearTimeout(timer);
      grown.disconnect();
      for (const e of ends) window.removeEventListener(e, done);
    };
  }, [reveal, thread]);
}
