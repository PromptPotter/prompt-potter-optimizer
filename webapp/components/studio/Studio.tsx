// The app: a bar, the picture with its sentence, the one document about the place in it, and the run's controls.

import { lazy, Suspense, useEffect, useRef } from "react";
import type { DocKind } from "@/lib/address";
import { nodeOfKey } from "@/lib/address";
import { cx } from "@/lib/cx";
import { ThreadProvider } from "@/lib/state/chat-thread";
import { IngestFlowProvider } from "@/lib/state/ingest-flow";
import { useAuth } from "@/lib/state/auth";
import { navigate, openDoc, setViewKeys, closeDoc, pickCandidate, useAt, useCheckin, useOpenDoc, useOuter, usePins, useViewed, useViewedListing } from "@/lib/state/workspace";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { shownData } from "@/lib/hooks/useRead";
import { PotterMark } from "@/components/brand/PotterMark";
import { Button, IconBack, IconPerson, IconPlus, Loading, ReadState, Segments, SignInPrompt } from "@/components/ui";
import { CandidateDoc, CellDoc } from "@/components/doc/Candidate";
import { RoundDoc, RunDoc } from "@/components/doc/Run";
import { RowDoc, RowsDoc } from "@/components/doc/RowsDoc";
import { Runs } from "@/components/list/Runs";
import { Picture } from "@/components/picture/Picture";
import { Stack, useCompared } from "@/components/picture/Stack";
import { stepOut } from "@/components/picture/steps";
import { useScene, type Scene } from "@/components/picture/useScene";
import { Headline } from "./Headline";
import { Transport } from "./Transport";
import { Trouble } from "./Trouble";

const Steps = lazy(() => import("@/components/doc/Steps").then((m) => ({ default: m.StepsDoc })));
const NodeDoc = lazy(() => import("@/components/doc/Node").then((m) => ({ default: m.NodeDoc })));
const Bill = lazy(() => import("@/components/doc/Money").then((m) => ({ default: m.BillDoc })));
const Limits = lazy(() => import("@/components/doc/Money").then((m) => ({ default: m.LimitsDoc })));
const Log = lazy(() => import("@/components/doc/Record").then((m) => ({ default: m.LogDoc })));
const FilesDoc = lazy(() => import("@/components/doc/Record").then((m) => ({ default: m.FilesDoc })));
const Compare = lazy(() => import("@/components/doc/Compare").then((m) => ({ default: m.CompareDoc })));
const Steer = lazy(() => import("@/components/doc/Steer").then((m) => ({ default: m.SteerDoc })));
const Account = lazy(() => import("@/components/account/Account").then((m) => ({ default: m.Account })));
const Start = lazy(() => import("@/components/start/Start").then((m) => ({ default: m.Start })));

const SWITCH: { value: DocKind; label: string }[] = [
  { value: "run", label: "Result" },
  { value: "rows", label: "Examples" },
  { value: "steps", label: "Optimizer" },
  { value: "node", label: "Pipeline" },
  { value: "bill", label: "Money" },
  { value: "log", label: "Log" },
  { value: "compare", label: "Compare" },
];

// The document of the place the address names; nothing named is the run itself.
export function DocOf({ scene }: { scene: Scene }) {
  const open = useOpenDoc();
  const { picked, round } = scene;
  const key = open?.key ?? null;
  switch (open?.kind) {
    case "rows":
      return <RowsDoc scene={scene} />;
    case "row":
      return key === null ? null : <RowDoc scene={scene} position={Number(key)} />;
    case "cell":
      return key === null ? null : <CellDoc scene={scene} answer={key} />;
    case "steps":
      return <Steps scene={scene} round={key === null ? round : Number(key)} />;
    case "node":
      return <NodeDoc scene={scene} node={key === null ? null : nodeOfKey(key)} />;
    case "bill":
      return <Bill scene={scene} round={key === null ? null : Number(key)} />;
    case "limits":
      return <Limits scene={scene} />;
    case "log":
      return <Log scene={scene} />;
    case "files":
      return <FilesDoc scene={scene} path={key} />;
    case "compare":
      return <Compare scene={scene} />;
    case "steer":
      return <Steer scene={scene} />;
  }
  if (picked) return <CandidateDoc key={picked.address} scene={scene} column={picked} />;
  if (round !== null && open?.kind !== "run") return <RoundDoc scene={scene} round={round} />;
  return <RunDoc scene={scene} />;
}

function View({ scene }: { scene: Scene }) {
  const open = useOpenDoc();
  const at = useAt();
  const compared = useCompared(scene.address);
  const docs = useRef<HTMLDivElement>(null);
  const flow = useRef<HTMLDivElement>(null);
  const place = `${open?.kind ?? ""}.${open?.key ?? ""} ${scene.picked?.address ?? ""} ${scene.round ?? ""}`;
  const was = useRef(place);
  const seen = useRef(scene.address);
  // A new place starts at its own top: what the reader pressed stands right under the picture.
  useEffect(() => {
    if (was.current === place) return;
    was.current = place;
    const moved = seen.current !== scene.address;
    seen.current = scene.address;
    docs.current?.scrollTo({ top: 0 });
    const stage = flow.current?.querySelector<HTMLElement>(".stage");
    if (!moved && flow.current && stage && docs.current && getComputedStyle(docs.current).overflowY !== "auto") {
      const top = docs.current.offsetTop - stage.offsetHeight;
      if (flow.current.scrollTop > top) flow.current.scrollTo({ top });
    }
  }, [place, scene.address]);
  const go = (kind: DocKind) => {
    if (kind !== "run") return openDoc(kind);
    if (scene.picked) pickCandidate(null);
    closeDoc();
    setViewKeys({ round: null });
  };
  const inPlace = open === null && (scene.picked !== null || scene.round !== null);
  const on: DocKind | null = inPlace ? null : open === null ? "run" : open.kind === "row" || open.kind === "cell" ? "rows" : open.kind === "files" ? "log" : open.kind;
  return (
    <div className="flow" ref={flow}>
      <Headline scene={scene} />
      <div className="stage">{open?.kind === "compare" && compared.length > 1 ? <Stack runs={compared} /> : <Picture key={scene.address} scene={scene} still={at !== null} />}</div>
      <main className="docs" ref={docs} id="main-content">
        <nav className="docs-switch" aria-label="About this run">
          <Segments label="About this run" value={on} options={SWITCH} onChange={go} />
        </nav>
        <Suspense fallback={<Loading />}><DocOf scene={scene} /></Suspense>
      </main>
    </div>
  );
}

function Inner() {
  const viewed = useViewed();
  const scene = useScene();
  const checkin = useCheckin();
  const open = useOpenDoc();
  const listing = useViewedListing();
  const pins = usePins();
  const { status } = useAuth();
  const { read, entries } = useRegistry();
  const wall = open?.kind === "all" || open?.kind === "account";
  const running = scene !== null && !wall && checkin === null;
  const inner = useOuter() !== null;
  const entered = running && (inner || open !== null || scene.picked !== null || scene.round !== null);
  const nothing = !running && !wall && checkin === null && viewed === null;
  const listed = shownData(read) !== null;

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape" || e.defaultPrevented) return;
      const el = e.target as HTMLElement;
      if (el.closest("input,textarea,select,[role=dialog]")) return;
      stepOut();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const name = open?.kind === "account" ? "Your account" : open?.kind === "all" ? "All runs" : checkin ? "New run" : (listing?.label ?? "PromptPotter");
  const under = running ? [inner ? scene.cycle?.label : null, scene.cycle?.state.status.label].filter(Boolean).join(" · ") : "";
  return (
    <div className={cx("studio", entered && "is-in")}>
      <div className="studio-top">
        <Trouble />
        <header className="bar">
          {entered || wall || checkin ? (
            <Button variant="icon" aria-label="One step back out" onClick={() => (wall ? (viewed || checkin ? closeDoc() : navigate(null)) : checkin ? navigate(null, { open: { kind: "all", key: null } }) : stepOut())}><IconBack /></Button>
          ) : (
            <span className="bar-mark"><PotterMark size={32} /></span>
          )}
          <button type="button" className="bar-name" onClick={() => openDoc("all")} aria-label={`${name}. Open the list of all runs`}>
            <b>{name}</b>
            <small>{under ? `${under} · ` : ""}{pins.length > 0 ? `${pins.length} to compare · ` : ""}{entries.length > 0 ? `all ${entries.length} runs` : "all runs"}</small>
          </button>
          {status === "authed" && <Button variant="icon" aria-label="New run" onClick={() => navigate({ draftId: null })}><IconPlus /></Button>}
          <Button variant="icon" aria-label="Your account" onClick={() => openDoc("account")}><IconPerson /></Button>
        </header>
      </div>
      {running ? (
        <View scene={scene} />
      ) : (
        <main className="flow is-wall" id="main-content">
          <Suspense fallback={<Loading />}>
            {open?.kind === "account" ? (
              <Account tab={open.key} />
            ) : open?.kind === "all" ? (
              <Runs />
            ) : checkin ? (
              <Start />
            ) : status === "unauthed" ? (
              <SignInPrompt message="Your runs open once you sign in." />
            ) : nothing && listed ? (
              <Start />
            ) : (
              <ReadState read={read} subject="your runs">{() => <Loading />}</ReadState>
            )}
          </Suspense>
        </main>
      )}
      {running && <Transport scene={scene} />}
    </div>
  );
}

export function Studio() {
  return (
    <ThreadProvider>
      <IngestFlowProvider>
        <Inner />
      </IngestFlowProvider>
    </ThreadProvider>
  );
}
