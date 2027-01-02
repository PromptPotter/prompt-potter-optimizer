import { Fragment, useState, type ReactNode } from "react";
import { QuestionPane } from "@/components/measurements/QuestionPane";
import { SamplesPane } from "@/components/measurements/SamplesPane";
import { NodePane } from "@/components/node-surface/NodePane";
import { OptimizerPane } from "@/components/pipeline/OptimizerPane";
import { RoundPane } from "@/components/pipeline/RoundPane";
import { CandidatePane, ElementPane } from "@/components/searchpoint/CandidatePane";
import { EvidencePane } from "@/components/searchpoint/EvidencePane";
import { CandidatesPane, FiguresPane } from "@/components/searchpoint/FiguresPane";
import { NewCandidate } from "@/components/searchpoint/NewCandidate";
import { MenuItem, Pane, PaneColumn, type DrawBox, type Reading } from "@/components/ui";
import { BEST } from "@/lib/address";
import { boxId, stands, WORD_KINDS, type BoxKind, type Thing } from "@/lib/boxes";
import { useKeys } from "@/lib/hooks/useKeys";
import { PHONE, useMediaQuery } from "@/lib/hooks/useMediaQuery";
import { closeBox, takeOut, useBoxes } from "@/lib/state/arrangement";
import { ChartId } from "@/lib/state/chart";
import { setDevice } from "@/lib/state/view-state";
import { choose, letGo, openPage, usePage, type Turn } from "@/lib/state/workspace";
import { ChartPane, FilesPane } from "./lazy-panes";

// How one kind of thing is read: what it is called, how it scrolls, and its drawing of the one it is `of`, which may
// `turn` to another of its kind where it stands.
interface Kind {
  label: string;
  reading: Reading;
  body: (of: string, turn: Turn) => ReactNode;
}

// THE list of readings, whoever draws one: the panel, a box, a host's page. Which a host may draw is the
// server's (`host_surface.py::HostView`).
export const BOX_KINDS: Record<BoxKind, Kind> = {
  figures: { label: "Figures", reading: "document", body: () => <FiguresPane /> },
  chart: { label: "Chart", reading: "plot", body: (of) => <ChartId value={Number(of)}><ChartPane /></ChartId> },
  candidate: { label: "Candidate", reading: "document", body: (of) => <CandidatePane of={of} /> },
  element: { label: "Element", reading: "document", body: (of) => <ElementPane of={of} /> },
  new: { label: "New candidate", reading: "document", body: () => <Pane><NewCandidate alone /></Pane> },
  round: { label: "Round", reading: "document", body: (of, turn) => <RoundPane of={of} turn={turn} /> },
  question: { label: "Question", reading: "document", body: (of, turn) => <QuestionPane of={of} turn={turn} /> },
  node: { label: "Node", reading: "document", body: (of) => <NodePane of={of} /> },
  candidates: { label: "All candidates", reading: "document", body: () => <CandidatesPane /> },
  questions: { label: "Questions", reading: "rows", body: () => <SamplesPane /> },
  optimizer: { label: "Optimizer", reading: "graph", body: () => <OptimizerPane /> },
  evidence: { label: "Evidence", reading: "document", body: () => <EvidencePane /> },
  files: { label: "Files", reading: "rows", body: () => <FilesPane /> },
};

// What a box draws at its place; the figures and the best prompt never close, and a chart's own ⋯ closes it.
export const drawBox: DrawBox = (box) => {
  const { label, reading } = BOX_KINDS[box.kind];
  const stays = box.kind === "figures" || box.kind === "chart" || boxId(box) === boxId(BEST);
  return {
    title: box.kind === "chart" ? `${label} ${box.of}` : label,
    reading,
    onClose: stays ? null : () => closeBox(box),
    body: <Kept {...box} />,
  };
};

// A box holds the thing it was opened with; the next one turned to in it is its own.
function Kept({ kind, of }: Thing) {
  const [at, setAt] = useState(of);
  return BOX_KINDS[kind].body(at, setAt);
}

// THE one thing pressed, in the panel. Its ✕ and Esc let go of it.
export function Pressed({ thing }: { thing: Thing }) {
  const boxes = useBoxes();
  const phone = useMediaQuery(PHONE);
  const moves = usePage().id === "campaign" && !phone;
  const { kind, of } = thing;
  const { label, reading, body } = BOX_KINDS[kind];
  useKeys({ Escape: letGo });
  const keep = () => {
    takeOut(thing);
    letGo();
  };
  const menu = moves && !stands(boxes, boxId(thing)) && <MenuItem onClick={keep}>Keep it beside</MenuItem>;
  return (
    <PaneColumn value={{ title: label, reading, menu, onClose: letGo }}>
      <Fragment key={kind}>{body(of, (to) => choose({ kind, of: to }))}</Fragment>
    </PaneColumn>
  );
}

const DOORS: ReadonlyMap<string, () => void> = new Map([
  ["chat", () => openPage("chat")],
  ["campaign", () => openPage("campaign")],
  ["account", () => openPage("account")],
  ["optimizer", () => setDevice({ optimizerOpen: true })],
  [BOX_KINDS.candidates.label.toLowerCase(), () => (setDevice({ candidatesOpen: true }), openPage("campaign"))],
  ...WORD_KINDS.map((kind): [string, () => void] => [BOX_KINDS[kind].label.toLowerCase(), () => choose({ kind, of: "" })]),
]);

// Opens what a person names, a page or a reading of the run, by its label. False, and nothing opened, where it names none.
export function openNamed(text: string): boolean {
  const open = DOORS.get(text.trim().toLowerCase());
  open?.();
  return open !== undefined;
}
