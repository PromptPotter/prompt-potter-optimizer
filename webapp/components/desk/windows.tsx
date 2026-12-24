import { lazy, Suspense, type ReactNode } from "react";
import { Loading } from "@/components/ui";
import type { WindowKind } from "@/lib/desk";
import { useCheckin } from "@/lib/state/workspace";
import { ResultWindow } from "@/components/windows/Result";

const later = (load: () => Promise<{ default: () => ReactNode }>) => {
  const Loaded = lazy(load);
  return function Later() {
    return <Suspense fallback={<Loading />}><Loaded /></Suspense>;
  };
};
const keyed = (load: () => Promise<{ default: (p: { id: string | null }) => ReactNode }>) => {
  const Loaded = lazy(load);
  return function Keyed(id: string | null) {
    return <Suspense fallback={<Loading />}><Loaded id={id} /></Suspense>;
  };
};

// Every window the app can show: its name, the question it answers (what the Open menu says of it), whether it
// can stay on one subject, and its body. What draws a plot or an editor loads on its first use.
export const WINDOWS: Record<WindowKind, { title: string; says: string; pins: boolean; body: (key: string | null) => ReactNode }> = {
  run: { title: "Result", says: "What came out, and what to do next", pins: true, body: () => <ResultWindow /> },
  race: { title: "Candidates", says: "Who wins, round by round", pins: true, body: later(() => import("@/components/windows/Race").then((m) => ({ default: m.RaceWindow }))) },
  why: { title: "Candidate", says: "One candidate: its idea, what it fixed and broke", pins: true, body: later(() => import("@/components/windows/Candidate").then((m) => ({ default: m.CandidateWindow }))) },
  rows: { title: "Examples", says: "Which examples still fail", pins: true, body: later(() => import("@/components/measurements/MeasurementsPane").then((m) => ({ default: () => <m.MeasurementsPane /> }))) },
  answer: { title: "Answer", says: "One answer, step by step", pins: true, body: keyed(() => import("@/components/windows/Answer").then((m) => ({ default: ({ id }) => <m.AnswerWindow answer={id} /> }))) },
  nodes: { title: "Pipeline", says: "The steps from question to answer, and the optimizer", pins: true, body: later(() => import("@/components/windows/Pipeline").then((m) => ({ default: m.PipelineWindow }))) },
  node: { title: "Step", says: "One step: its prompt, its settings, its calls", pins: true, body: keyed(() => import("@/components/node-surface/NodePane").then((m) => ({ default: ({ id }) => <m.NodePane nodeKey={id} /> }))) },
  steer: { title: "Change by hand", says: "Edit a candidate and go on from it", pins: false, body: later(() => import("@/components/windows/Steer").then((m) => ({ default: m.SteerWindow }))) },
  money: { title: "Money", says: "What it cost, and when it must stop", pins: true, body: later(() => import("@/components/windows/Money").then((m) => ({ default: m.MoneyWindow }))) },
  compare: { title: "Compare", says: "Several runs or candidates: who won, and is it fair", pins: false, body: later(() => import("@/components/windows/Compare").then((m) => ({ default: m.CompareWindow }))) },
  log: { title: "Log", says: "What the run said, and its files", pins: true, body: later(() => import("@/components/windows/Log").then((m) => ({ default: m.LogWindow }))) },
  runs: { title: "Runs", says: "Every run, and what came out", pins: false, body: later(() => import("@/components/windows/Runs").then((m) => ({ default: m.RunsWindow }))) },
  account: { title: "Account", says: "Keys, usage, storage, you", pins: false, body: keyed(() => import("@/components/account/AccountView").then((m) => ({ default: ({ id }) => <m.AccountView tab={id} /> }))) },
};

// Under a check-in the first window is the set-up, not a result.
export function useWindowTitle() {
  const setUp = useCheckin() !== null;
  return (kind: WindowKind) => (setUp && kind === "run" ? "Set up a run" : WINDOWS[kind].title);
}
