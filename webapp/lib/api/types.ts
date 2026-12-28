// The one door to the wire's shapes: every generated type and served word table, and the narrow
// aliases derived from them. Nothing imports `types.generated` but this file.
export * from "./types.generated";

import type {
  ActivityResponse,
  ReadQueries,
  CampaignPipelineResponse,
  CellsResponse,
  CommandPayloads,
  CycleEntryFacts,
  EditDraftPatch,
  HierarchyCampaign,
  HierarchyCandidate,
  HierarchyCycle,
  HierarchyResponse,
  HierarchyRound,
  InnerCampaignOutline,
  InnerCycleOutline,
  OptimizerSetup,
  ReadPair,
  ServedDashboard,
  UnreadPair,
} from "./types.generated";

// served: `domain/hierarchy.py::ListedCampaign` — a started campaign, or an open check-in
// (`entry_kind: "unstarted"`). Narrow on `entry_kind` once.
export type ListedCampaign = HierarchyResponse["entries"][number];

// What the forest and a bar draw: a run, an inner run as its outer's read outlines it, or one
// candidate of one. Narrow on `entry_kind` once.
export type LineageNode = HierarchyCycle | InnerCycleOutline | HierarchyCandidate;

// served: `domain/hierarchy.py::HierarchyEntry` — what `GET /hierarchy/{address}` answers.
export type HierarchyEntry =
  | HierarchyCampaign
  | HierarchyCycle
  | HierarchyRound
  | HierarchyCandidate
  | InnerCampaignOutline
  | InnerCycleOutline;
// Any entry a row or a card renders (`domain/hierarchy.py::_HierarchyEntry`): a round is a node of
// the tree, never a row, and an outline's row is its own address's entry.
export type HierarchyRow = Exclude<HierarchyEntry, HierarchyRound | InnerCampaignOutline | InnerCycleOutline>;
// served: `domain/hierarchy.py::_RunEntry` — a level with a run of its own, all the listing serves
// under a campaign (`ListedCampaign`'s cycles).
export type RunEntry = HierarchyCampaign | HierarchyCycle;
export type CycleMint = CycleEntryFacts["mint"];
// served: `domain/paired_reading.py::PairedReading` — narrow on `state === "read"` once.
export type PairedReading = ReadPair | UnreadPair;

// A partial config, as sent: every key omittable at any depth.
export type DraftPatch = Partial<Omit<EditDraftPatch, "config">> &
  Pick<CommandPayloads["edit-draft-campaign"]["patch"], "config">;
// served: `domain/cell_rows.py::HeatmapScope`
export type HardSamplesScope = CellsResponse["scope"];
export type HardSampleOrder = CellsResponse["order"];
export type CellStatus = CellsResponse["cells"][number]["status"];

export type MeasuredUnit = ServedDashboard["measured_unit"];
// served: `command_kinds.py::filable` — a kind the read's own reader may file.
export type Filable = NonNullable<HierarchyCampaign["facts"]["deep"]>["filable"][number];

export type ActivityWindow = ActivityResponse["window"];
export type ActivityGroupBy = NonNullable<ReadQueries["activity"]["group_by"]>;

// provider → model → capability; the provider key is the node's own `provider` value, "" for none.
export type CapabilityMenu = CampaignPipelineResponse["model_capabilities"];
// `domain/pipeline_schema.py::PipelineGraph`, which every served pipeline is.
export type PipelineGraph = Pick<OptimizerSetup, keyof OptimizerSetup & keyof CampaignPipelineResponse>;
