import type { ReactNode } from "react";
import { FAMILY_IDS, nodeOfKey, type FamilyId, type View } from "@/lib/address";
import type { FigureKey } from "@/lib/derivations";
import { Empty, Pane, type Reading } from "@/components/ui";
import { NodeDetail } from "@/components/node-surface/NodeDetail";
import { MeasurementsPane } from "@/components/measurements/MeasurementsPane";
import { HeatmapPane, LeaderPane, OptimizerPane } from "@/components/dashboard/layout/panes";
import { AccountView, CandidatesPane, ChatPane, ComparePane, CostStrip, FilesPane } from "./lazy-panes";

// The label is the view's command word (WCAG 2.5.3) and its pane's title; `glances` key the figures the
// masthead draws as its door. A null body is chrome's; an `authed` door is authed chrome (I4).
type Family = {
  label: string;
  reading: Reading;
  glances: readonly FigureKey[];
  body: ((key: string | null) => ReactNode) | null;
  authed?: true;
};

export const FAMILIES: Record<FamilyId, Family> = {
  chat: { label: "Chat", reading: "document", glances: ["state"], body: () => <ChatPane /> },
  leader: {
    label: "Leader",
    reading: "document",
    glances: ["selection"],
    body: () => (
      <Pane>
        <LeaderPane />
      </Pane>
    ),
  },
  // The rounds are the candidates' axis, and their steps its third lane.
  candidates: {
    label: "Candidates",
    reading: "plot",
    glances: ["candidates", "rounds"],
    body: () => <CandidatesPane />,
  },
  spend: {
    label: "Spend",
    reading: "plot",
    glances: ["spend"],
    body: () => (
      <Pane>
        <CostStrip />
      </Pane>
    ),
  },
  heatmap: {
    label: "Heatmap",
    reading: "rows",
    glances: [],
    body: () => (
      <Pane>
        <HeatmapPane />
      </Pane>
    ),
  },
  samples: {
    label: "Samples",
    reading: "rows",
    glances: [],
    body: (key) => (
      <Pane>
        <MeasurementsPane preset={{ groupBy: "sample" }} cell={key} />
      </Pane>
    ),
  },
  optimizer: {
    label: "Optimizer",
    reading: "graph",
    glances: ["optimizer"],
    body: () => (
      <Pane>
        <OptimizerPane />
      </Pane>
    ),
  },
  node: {
    label: "Node",
    reading: "document",
    glances: [],
    body: (key) => (
      <Pane>
        <NodePane nodeKey={key} />
      </Pane>
    ),
  },
  files: {
    label: "Files",
    reading: "rows",
    glances: [],
    body: () => (
      <Pane>
        <FilesPane />
      </Pane>
    ),
  },
  // Compare's surface is the Leader's to absorb (webapp-v2 § Sequence step 4); its row frames it.
  compare: {
    label: "Compare",
    reading: "rows",
    glances: [],
    body: () => (
      <Pane>
        <ComparePane />
      </Pane>
    ),
  },
  account: {
    label: "Account",
    reading: "document",
    glances: [],
    body: (key) => (
      <Pane>
        <AccountView tab={key} />
      </Pane>
    ),
    authed: true,
  },
  campaigns: { label: "Campaigns", reading: "rows", glances: [], body: null },
};

export function familyOfGlance(key: FigureKey): FamilyId | null {
  return FAMILY_IDS.find((f) => FAMILIES[f].glances.includes(key)) ?? null;
}

// The open views drawn as columns, oldest first; a chrome family draws none.
export function openColumns(views: readonly View[]): View[] {
  return views.filter((v) => FAMILIES[v.family].body !== null);
}

// Every family a column draws, in the address's order: each has a door before it is opened.
export const DOORS: readonly FamilyId[] = FAMILY_IDS.filter((f) => FAMILIES[f].body !== null);

function NodePane({ nodeKey }: { nodeKey: string | null }) {
  const node = nodeKey === null ? null : nodeOfKey(nodeKey);
  if (node === null) return <Empty className="box-full">Pick a node in a pipeline graph.</Empty>;
  return <NodeDetail node={node} />;
}

// The bottom nav, a named list of arrangements apart from the rows: a preset orders several
// families, and a phone shows its LAST family first, so the dashboard opens on its leader with the
// candidates beside it.
export const PRESETS: readonly { label: string; glyph: ReactNode; families: readonly FamilyId[] }[] = [
  {
    label: "Chat",
    glyph: (
      <path d="M2 4.5A1.5 1.5 0 0 1 3.5 3h9A1.5 1.5 0 0 1 14 4.5v5A1.5 1.5 0 0 1 12.5 11H6l-3 2.5V11H3.5A1.5 1.5 0 0 1 2 9.5z" />
    ),
    families: ["chat"],
  },
  {
    label: "Dashboard",
    glyph: <path d="M2.5 13V6.5M6.5 13V3M10.5 13V8M14 13H2" />,
    families: ["spend", "heatmap", "optimizer", "candidates", "leader"],
  },
  {
    label: "Records",
    glyph: (
      <path d="M2.5 4.5A1 1 0 0 1 3.5 3.5h2.2l1.3 1.6h5.5a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1h-9a1 1 0 0 1-1-1z" />
    ),
    families: ["samples", "files"],
  },
];

// Exact and case-insensitive; "<label> and <label>" names both. Anything else names no view.
export function familiesNamed(text: string): FamilyId[] | null {
  const named = text
    .trim()
    .toLowerCase()
    .split(/\s+and\s+/)
    .map((word) => FAMILY_IDS.find((f) => FAMILIES[f].label.toLowerCase() === word));
  return named.every((f): f is FamilyId => f !== undefined) ? named : null;
}
