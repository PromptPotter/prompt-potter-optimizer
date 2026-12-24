import { type ReactNode, useMemo } from "react";
import { cx } from "@/lib/cx";
import { useSelectNode } from "@/lib/hooks/useSelectNode";
import {
  candidatesOf,
  figureOf,
  groupByRoot,
  hasTag,
  type RetiredGroup,
  type RootGroup,
  splitRetired,
  tagLabel,
  tagValue,
} from "@/lib/derivations";
import type {
  HierarchyCampaign,
  HierarchyCandidate,
  ListedCampaign,
  HierarchyCycle,
  InnerCampaignOutline,
  StartedCampaign,
  UnstartedCampaign,
} from "@/lib/api/types";
import { useLineageTree } from "@/lib/state/lineage";
import { useDevice } from "@/lib/state/view-state";
import { navigate, useCheckin, usePick, useViewed } from "@/lib/state/workspace";
import { fmtAgo, PLACEHOLDER } from "@/lib/format";
import { HoverCard, ReadState, Said, Tree, TreeBranch, TreeRow, type TreeNode, type TreeRowAt } from "@/components/ui";
import { CampaignMenu } from "./CampaignMenu";
import { CampaignRowLabel, PhaseMark } from "./CampaignRowLabel";

// Every row starts closed; only the operator's press opens one (`view-state.ts::flipRow`), kept
// under its campaign.
type SidebarNode = TreeNode<SidebarNode> &
  (
    | { kind: "campaign"; campaign: string; roots: StartedCampaign[] }
    | { kind: "origin"; group: RootGroup }
    | { kind: "unstarted"; campaign: UnstartedCampaign }
    | { kind: "run"; campaign: StartedCampaign }
    | { kind: "inner"; campaign: InnerCampaignOutline }
    | { kind: "cycle"; cycle: HierarchyCycle }
    | { kind: "candidate"; cand: HierarchyCandidate; cycle: string }
    | { kind: "retired"; group: RetiredGroup }
    | { kind: "never-ran" }
  );

// *top* is the top-level campaign's address, whose view memory every row under it is kept in.
const under = (address: string, top: string) => ({ key: address, subject: top });

// An open campaign, top-level or inner, reads its own subtree: mounted only while its row is open.
const subtree = (address: string, top: string) => <RunSubtree address={address} top={top} />;

// A campaign's own candidates are the dashboard's candidate window, so the tree stops above them
// unless the preference asks; a self-optimization campaign opens regardless, since each of its
// candidates CONTAINS inner runs.
// Under it stand the roots it reads in place of, in *beside*.
function listedNode(campaign: ListedCampaign, showCandidates: boolean, beside: StartedCampaign[] = []): SidebarNode {
  if (campaign.entry_kind === "unstarted") return { kind: "unstarted", campaign, key: campaign.address, subject: null };
  const own = showCandidates || hasTag(campaign, "self_optimization") ? subtree(campaign.address, campaign.address) : null;
  const sources = beside
    .filter((root) => tagValue(root, "superseded") === campaign.address)
    .map((root) => listedNode(root, showCandidates, beside));
  const branch =
    sources.length === 0 ? own : own === null ? sources : (
      <>
        <TreeBranch nodes={sources} />
        {own}
      </>
    );
  return { kind: "run", campaign, ...under(campaign.address, campaign.address), ...(branch === null ? {} : { branch }) };
}

// Its roots by name; one whose stand-in the filter leaves out stands at the top.
function campaignNode(campaign: string, roots: StartedCampaign[], showCandidates: boolean): SidebarNode {
  const listed = new Set(roots.map((root) => root.address));
  const top = roots.filter((root) => !listed.has(tagValue(root, "superseded") ?? ""));
  return {
    kind: "campaign",
    campaign,
    roots,
    key: `campaign:${campaign}`,
    subject: null,
    starts: "header",
    branch: top.map((root) => listedNode(root, showCandidates, roots)),
  };
}

// Each campaign and each specification where its first entry is served.
function forestNodes(entries: ListedCampaign[], showCandidates: boolean): SidebarNode[] {
  const standing = new Map<string, StartedCampaign[]>();
  const loose: ListedCampaign[] = [];
  for (const entry of entries) {
    const campaign = tagValue(entry, "campaign");
    if (campaign === null || entry.entry_kind === "unstarted") loose.push(entry);
    else standing.set(campaign, [...(standing.get(campaign) ?? []), entry]);
  }
  const nodes = new Map<string, SidebarNode>();
  for (const [campaign, roots] of standing)
    if (roots[0]) nodes.set(roots[0].address, roots.length === 1 ? listedNode(roots[0], showCandidates) : campaignNode(campaign, roots, showCandidates));
  for (const group of groupByRoot(loose))
    if (group.campaigns[0]) nodes.set(group.campaigns[0].address, originNode(group, showCandidates));
  return entries.flatMap((entry) => nodes.get(entry.address) ?? []);
}

// A header, never a fold: closed, it would hide whole campaigns.
function originNode(group: RootGroup, showCandidates: boolean): SidebarNode {
  const [only] = group.campaigns;
  if (only && group.campaigns.length === 1) return listedNode(only, showCandidates);
  return {
    kind: "origin",
    group,
    key: `origin:${group.rootCycleId}`,
    subject: null,
    starts: "header",
    branch: group.campaigns.map((c) => listedNode(c, showCandidates)),
  };
}

// Closed, an inner run draws its outline, with no card of its own; opened, it reads its own address.
const innerNode = (campaign: InnerCampaignOutline, top: string): SidebarNode => ({
  kind: "inner",
  campaign,
  ...under(campaign.address, top),
  branch: subtree(campaign.address, top),
});

function candidateNode(cand: HierarchyCandidate, cycle: string, top: string): SidebarNode {
  const inner = cand.children.map((c) => innerNode(c, top));
  return { kind: "candidate", cand, cycle, ...under(cand.address, top), ...(inner.length > 0 ? { branch: inner } : {}) };
}

function cycleNodes(cycle: HierarchyCycle, top: string): SidebarNode[] {
  const candidate = (c: HierarchyCandidate) => candidateNode(c, cycle.address, top);
  const rows = candidatesOf(cycle);
  const unplaced = cycle.children.filter((c): c is InnerCampaignOutline => c.entry_kind === "inner_campaign");
  const { live, retired } = splitRetired(rows);
  return [
    ...(rows.length === 0 ? [{ kind: "never-ran" as const, key: `${cycle.address}/never-ran`, subject: null }] : []),
    ...live.map(candidate),
    ...retired.map(
      (group): SidebarNode => ({
        kind: "retired",
        group,
        ...under(`${cycle.address}/retired/${group.branch}`, top),
        branch: group.candidates.map(candidate),
      }),
    ),
    ...unplaced.map((c) => innerNode(c, top)),
  ];
}

// A campaign of one cycle draws that cycle's rows in its place.
function campaignNodes(body: HierarchyCampaign, top: string): SidebarNode[] {
  const [only] = body.children;
  if (only && body.children.length === 1) return cycleNodes(only, top);
  return body.children.map((cycle) => ({ kind: "cycle", cycle, ...under(cycle.address, top), branch: cycleNodes(cycle, top) }));
}

export function ForestRows({ entries }: { entries: ListedCampaign[] }) {
  const showCandidates = useDevice("treeShowCandidates");
  const nodes = useMemo(() => forestNodes(entries, showCandidates), [entries, showCandidates]);
  return <Tree ariaLabel="Campaigns" nodes={nodes} Row={SidebarRow} />;
}

function RunSubtree({ address, top }: { address: string; top: string }) {
  const tree = useLineageTree(address, true);
  return (
    <ReadState read={tree} subject="its candidates" className="sidebar-tree-empty">
      {(root) => <CampaignBranch body={root} top={top} />}
    </ReadState>
  );
}

function CampaignBranch({ body, top }: { body: HierarchyCampaign; top: string }) {
  const nodes = useMemo(() => campaignNodes(body, top), [body, top]);
  return <TreeBranch nodes={nodes} />;
}

// A candidate picked on the viewed cycle selects no cycle row.
function useIsViewed(cycleAddress: string): boolean {
  const viewed = useViewed();
  const pick = usePick();
  return viewed?.address === cycleAddress && pick === null;
}

type RowProps<K extends SidebarNode["kind"]> = { node: Extract<SidebarNode, { kind: K }>; row: TreeRowAt };

function SidebarRow({ node, row }: { node: SidebarNode; row: TreeRowAt }) {
  switch (node.kind) {
    case "campaign":
      return <CampaignRow node={node} row={row} />;
    case "origin":
      return <OriginRow node={node} row={row} />;
    case "unstarted":
      return <UnstartedRow node={node} row={row} />;
    case "run":
      return <RunRow node={node} row={row} />;
    case "inner":
      return <InnerCampaignRow node={node} row={row} />;
    case "cycle":
      return <CycleRow node={node} row={row} />;
    case "candidate":
      return <CandidateRow node={node} row={row} />;
    case "retired":
      return <RetiredGroupRow node={node} row={row} />;
    case "never-ran":
      return (
        <TreeRow row={row} className="sidebar-tree-empty">
          Never ran
        </TreeRow>
      );
  }
}

// The row's frame, spelled once: the family, its twist, and the button a press of the row lands on. A row without
// a press is a heading; `beside` stands outside the button (its menu, a caveat).
function Family({ row, press, current = false, className, archived = false, beside, children }: {
  row: TreeRowAt;
  press?: () => void;
  current?: boolean;
  className?: string | false;
  archived?: boolean;
  beside?: ReactNode;
  children: ReactNode;
}) {
  return (
    <TreeRow row={row} press={archived ? undefined : press} current={current} className={cx("sidebar-tree-family", current && "selected", archived && "archived", className)} twistClassName="sidebar-tree-twist">
      {press ? (
        <button type="button" tabIndex={-1} className="sidebar-tree-item" onClick={press} aria-current={current || undefined} disabled={archived}>{children}</button>
      ) : (
        <span className="sidebar-tree-item">{children}</span>
      )}
      {beside}
    </TreeRow>
  );
}

// A name, the word beside it, and what stands at its far end.
const Line = ({ name, kind, children }: { name?: ReactNode; kind?: ReactNode; children?: ReactNode }) => (
  <span className="sidebar-tree-row">
    <span className="sidebar-tree-name">{name}{kind && <span className="sidebar-tree-kind">{kind}</span>}</span>
    {children && <span className="sidebar-tree-meta sidebar-tree-meta-marked">{children}</span>}
  </span>
);

const CampaignRow = ({ node, row }: RowProps<"campaign">) => (
  <Family row={row} className="origin-row"><Line name={node.campaign} kind={`${node.roots.length} side by side`} /></Family>
);

const OriginRow = ({ node: { group: { rootCycleId, label, campaigns } }, row }: RowProps<"origin">) => (
  <Family row={row} className="origin-row">
    <HoverCard content={`${campaigns.length} runs start from this same prompt (${rootCycleId}), so their origin scores pool.`} focusable>
      <Line name={label} kind={`${campaigns.length} runs`} />
    </HoverCard>
  </Family>
);

// No cycle, so no subtree to open and no line to compare: a tap reopens its check-in.
function UnstartedRow({ node: { campaign }, row }: RowProps<"unstarted">) {
  const checkin = useCheckin();
  return (
    <Family row={row} press={() => navigate({ draftId: campaign.address })} current={checkin?.draftId === campaign.address} beside={<CampaignMenu campaign={campaign} />}>
      <CampaignRowLabel campaign={campaign} />
    </Family>
  );
}

// The row is its line: it opens whichever cycle the line stands on, and follows the next fork.
function RunRow({ node: { campaign }, row }: RowProps<"run">) {
  return (
    <Family
      row={row}
      press={() => navigate({ campaign: campaign.address }, { resume: true })}
      current={useIsViewed(campaign.facts.live_cycle)}
      archived={campaign.facts.lifecycle === "archived"}
      beside={<CampaignMenu campaign={campaign} />}
    >
      <CampaignRowLabel campaign={campaign} />
    </Family>
  );
}

// Any of its cycles viewed, no candidate picked.
function InnerCampaignRow({ node: { campaign }, row }: RowProps<"inner">) {
  const viewed = useViewed();
  const pick = usePick();
  const { caveat } = campaign;
  return (
    <Family
      row={row}
      press={() => navigate({ campaign: campaign.address }, { resume: true })}
      current={viewed != null && pick === null && viewed.campaign === campaign.address}
      beside={caveat && <Said tone={caveat.tone} label={caveat.label} detail={caveat.detail} className="sidebar-tree-sub" />}
    >
      <Line name={campaign.label}>
        <PhaseMark status={campaign.status} />
        <span className="sidebar-tree-sub">{fmtAgo(campaign.span.last_at)}</span>
      </Line>
    </Family>
  );
}

function CycleRow({ node: { cycle }, row }: RowProps<"cycle">) {
  return (
    <Family row={row} press={() => navigate({ cycle: cycle.address }, { resume: true })} current={useIsViewed(cycle.address)}>
      <Line name={cycle.label}>
        <PhaseMark status={cycle.state.status} />
        <span>{figureOf(cycle, "lift")?.value ?? PLACEHOLDER}</span>
      </Line>
    </Family>
  );
}

function RetiredGroupRow({ node: { group }, row }: RowProps<"retired">) {
  const n = group.candidates.length;
  return (
    <Family row={row} className="retired">
      <Line kind={`⑂ ${tagLabel(group.candidates[0] ?? null, "superseded")}`}>{`${n} attempt${n === 1 ? "" : "s"}`}</Line>
    </Family>
  );
}

function CandidateRow({ node: { cand, cycle }, row }: RowProps<"candidate">) {
  const { isPicked, pick } = useSelectNode({ resume: true });
  const elected = tagValue(cand, "verdict") === "elected";
  return (
    <Family row={row} press={() => pick(cand, cycle)} current={isPicked(cand)} className={tagValue(cand, "superseded") !== null && "retired"}>
      <Line name={cand.label} kind={elected && tagLabel(cand, "verdict")}>{cand.figures[0]?.value}</Line>
    </Family>
  );
}
