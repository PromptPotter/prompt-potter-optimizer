import { type ReactNode, useMemo, useState } from "react";
import { cx } from "@/lib/cx";
import { PHONE, useMediaQuery } from "@/lib/hooks/useMediaQuery";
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
  CampaignAnswer,
  HierarchyCampaign,
  HierarchyCandidate,
  ListedCampaign,
  HierarchyCycle,
  InnerCampaignOutline,
  StartedCampaign,
  UnstartedCampaign,
} from "@/lib/api/types";
import { CANDIDATES_EMPTY_WORDS } from "@/lib/api/types";
import { useLineageTree } from "@/lib/state/lineage";
import { useDevice } from "@/lib/state/view-state";
import { navigate, openView, useCheckin, usePick, useViewed } from "@/lib/state/workspace";
import { fmtAgo, PLACEHOLDER } from "@/lib/format";
import { Button, CROWN, Dialog, HoverCard, ReadState, Said, Tree, TreeBranch, TreeRow, type TreeNode, type TreeRowAt } from "@/components/ui";
import { CampaignAnswerSaid } from "@/components/searchpoint/HeadToHeadVerdict";
import { AnswerContext, CampaignMenu } from "./CampaignMenu";
import { CampaignRowLabel, PhaseMark } from "./CampaignRowLabel";
import { PinToggle } from "./PinToggle";
import { RowHoverCard } from "./RowHoverCard";

// Every row starts closed; only the operator's press opens one (`view-state.ts::flipRow`), kept
// under its campaign.
type SidebarNode = TreeNode<SidebarNode> &
  (
    | { kind: "campaign_name"; campaignName: string; roots: StartedCampaign[] }
    | { kind: "origin"; group: RootGroup }
    | { kind: "unstarted"; campaign: UnstartedCampaign }
    | { kind: "run"; campaign: StartedCampaign }
    | { kind: "inner"; campaign: InnerCampaignOutline }
    // An archived campaign's rows open nothing, as its own does not.
    | { kind: "cycle"; cycle: HierarchyCycle; archived: boolean }
    | { kind: "candidate"; cand: HierarchyCandidate; cycle: string; archived: boolean }
    | { kind: "retired"; group: RetiredGroup }
    | { kind: "no-candidates" }
  );

// *top* is the top-level campaign's address, whose view memory every row under it is kept in.
const under = (address: string, top: string) => ({ key: address, subject: top });

// An open campaign, top-level or inner, reads its own subtree: mounted only while its row is open.
const subtree = (address: string, top: string) => <RunSubtree address={address} top={top} />;

// The innermost runs do not expand unless the setting asks: they would list what the main view's candidate window
// draws. A campaign is innermost itself, but for a self-optimization one, whose candidates CONTAIN inner runs.
// Under it stand the roots it reads in place of, in *beside*.
function listedNode(campaign: ListedCampaign, innermostExpands: boolean, beside: StartedCampaign[] = []): SidebarNode {
  if (campaign.entry_kind === "unstarted") return { kind: "unstarted", campaign, key: campaign.address, subject: null };
  const own = innermostExpands || hasTag(campaign, "self_optimization") ? subtree(campaign.address, campaign.address) : null;
  const sources = beside
    .filter((root) => tagValue(root, "superseded") === campaign.address)
    .map((root) => listedNode(root, innermostExpands, beside));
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
function campaignNameNode(campaignName: string, roots: StartedCampaign[], innermostExpands: boolean): SidebarNode {
  const listed = new Set(roots.map((root) => root.address));
  const top = roots.filter((root) => !listed.has(tagValue(root, "superseded") ?? ""));
  return {
    kind: "campaign_name",
    campaignName,
    roots,
    key: `campaign:${campaignName}`,
    subject: null,
    starts: "header",
    branch: top.map((root) => listedNode(root, innermostExpands, roots)),
  };
}

// Each campaign and each specification where its first entry is served.
function forestNodes(entries: ListedCampaign[], innermostExpands: boolean): SidebarNode[] {
  const standing = new Map<string, StartedCampaign[]>();
  const loose: ListedCampaign[] = [];
  for (const entry of entries) {
    const campaignName = tagValue(entry, "campaign_name");
    if (campaignName === null || entry.entry_kind === "unstarted") loose.push(entry);
    else standing.set(campaignName, [...(standing.get(campaignName) ?? []), entry]);
  }
  const nodes = new Map<string, SidebarNode>();
  for (const [campaignName, roots] of standing)
    if (roots[0]) nodes.set(roots[0].address, campaignNameNode(campaignName, roots, innermostExpands));
  for (const group of groupByRoot(loose))
    if (group.campaigns[0]) nodes.set(group.campaigns[0].address, originNode(group, innermostExpands));
  return entries.flatMap((entry) => nodes.get(entry.address) ?? []);
}

// A header, never a fold: closed, it would hide whole campaigns.
function originNode(group: RootGroup, innermostExpands: boolean): SidebarNode {
  const [only] = group.campaigns;
  if (only && group.campaigns.length === 1) return listedNode(only, innermostExpands);
  return {
    kind: "origin",
    group,
    key: `origin:${group.rootCycleId}`,
    subject: null,
    starts: "header",
    branch: group.campaigns.map((c) => listedNode(c, innermostExpands)),
  };
}

const innerNode = (campaign: InnerCampaignOutline, top: string, innermostExpands: boolean): SidebarNode => ({
  kind: "inner",
  campaign,
  ...under(campaign.address, top),
  ...(innermostExpands ? { branch: subtree(campaign.address, top) } : {}),
});

function cycleNodes(cycle: HierarchyCycle, top: string, archived: boolean, innermostExpands: boolean): SidebarNode[] {
  const candidate = (cand: HierarchyCandidate): SidebarNode => {
    const inner = cand.children.map((c) => innerNode(c, top, innermostExpands));
    const branch = inner.length > 0 ? { branch: inner } : {};
    return { kind: "candidate", cand, cycle: cycle.address, archived, ...under(cand.address, top), ...branch };
  };
  const rows = candidatesOf(cycle);
  const unplaced = cycle.children.filter((c): c is InnerCampaignOutline => c.entry_kind === "inner_campaign");
  const { live, retired } = splitRetired(rows);
  return [
    ...(rows.length === 0 ? [{ kind: "no-candidates" as const, key: `${cycle.address}/no-candidates`, subject: null }] : []),
    ...live.map(candidate),
    ...retired.map(
      (group): SidebarNode => ({
        kind: "retired",
        group,
        ...under(`${cycle.address}/retired/${group.branch}`, top),
        branch: group.candidates.map(candidate),
      }),
    ),
    ...unplaced.map((c) => innerNode(c, top, innermostExpands)),
  ];
}

// A campaign of one cycle draws that cycle's rows in its place.
function campaignNodes(body: HierarchyCampaign, top: string, innermostExpands: boolean): SidebarNode[] {
  const archived = body.facts.lifecycle === "archived";
  const [only] = body.children;
  if (only && body.children.length === 1) return cycleNodes(only, top, archived, innermostExpands);
  return body.children.map((cycle) => ({
    kind: "cycle",
    cycle,
    archived,
    ...under(cycle.address, top),
    branch: cycleNodes(cycle, top, archived, innermostExpands),
  }));
}

export function ForestRows({ entries }: { entries: ListedCampaign[] }) {
  const innermostExpands = useDevice("innermostExpands");
  const nodes = useMemo(() => forestNodes(entries, innermostExpands), [entries, innermostExpands]);
  // Held above the rows: an edit moves its root's row, and with it the menu that sent it.
  const [answer, setAnswer] = useState<CampaignAnswer | null>(null);
  return (
    <AnswerContext.Provider value={setAnswer}>
      <Tree ariaLabel="Campaigns" nodes={nodes} Row={SidebarRow} />
      <Dialog
        open={answer !== null}
        title={answer?.campaign_name ?? "No campaign"}
        onClose={() => setAnswer(null)}
        footer={<Button onClick={() => setAnswer(null)}>Close</Button>}
      >
        {answer && <CampaignAnswerSaid answer={answer} />}
      </Dialog>
    </AnswerContext.Provider>
  );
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
  const innermostExpands = useDevice("innermostExpands");
  const nodes = useMemo(() => campaignNodes(body, top, innermostExpands), [body, top, innermostExpands]);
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
    case "campaign_name":
      return <CampaignNameRow node={node} row={row} />;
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
    case "no-candidates":
      return (
        <TreeRow row={row} className="sidebar-tree-empty">
          {CANDIDATES_EMPTY_WORDS.no_candidates}
        </TreeRow>
      );
  }
}

// The row's frame, spelled once: the family, its twist, and the button a press of the row lands on.
function Family({
  row,
  press,
  current,
  className,
  children,
}: {
  row: TreeRowAt;
  press?: (() => void) | undefined;
  current?: boolean;
  className?: string | false | undefined;
  children: ReactNode;
}) {
  return (
    <TreeRow row={row} press={press} current={current} className={cx("sidebar-tree-family", className)} twistClassName="sidebar-tree-twist">
      {children}
    </TreeRow>
  );
}

function CampaignNameRow({ node, row }: RowProps<"campaign_name">) {
  const n = node.roots.length;
  return (
    <Family row={row} className="origin-row">
      <span className="sidebar-tree-item origin-label">
        <span className="sidebar-tree-name">
          {node.campaignName}
          <span className="sidebar-tree-kind">{`${n} root${n === 1 ? "" : "s"}`}</span>
        </span>
      </span>
    </Family>
  );
}

function OriginRow({ node, row }: RowProps<"origin">) {
  const { rootCycleId, label, campaigns } = node.group;
  return (
    <Family row={row} className="origin-row">
      <span className="sidebar-tree-item origin-label">
        <HoverCard
          content={`${campaigns.length} campaigns start from this same specification (${rootCycleId}), so their origin scores pool.`}
          focusable
        >
          <span className="sidebar-tree-name">
            spec {label}
            <span className="sidebar-tree-kind">{campaigns.length} runs</span>
          </span>
        </HoverCard>
      </span>
    </Family>
  );
}

// No cycle, so no subtree to open and no line to compare: a tap reopens its check-in.
function UnstartedRow({ node, row }: RowProps<"unstarted">) {
  const { campaign } = node;
  const checkin = useCheckin();
  const selected = checkin?.draftId === campaign.address;
  const press = () => navigate({ draftId: campaign.address });
  return (
    <RowHoverCard card={campaign}>
      <Family row={row} press={press} current={selected} className={selected && "selected"}>
        <button
          type="button"
          tabIndex={-1}
          className="sidebar-tree-item"
          onClick={press}
          aria-current={selected ? "true" : undefined}
        >
          <CampaignRowLabel campaign={campaign} />
        </button>
        <CampaignMenu campaign={campaign} />
      </Family>
    </RowHoverCard>
  );
}

function RunRow({ node, row }: RowProps<"run">) {
  const { campaign } = node;
  const archived = campaign.facts.lifecycle === "archived";
  // The row is its line: it opens whichever cycle the line stands on, and follows the next fork.
  const selected = useIsViewed(campaign.facts.live_cycle);
  const press = archived ? undefined : () => navigate({ campaign: campaign.address }, { resume: true });
  return (
    <RowHoverCard card={campaign}>
      <Family row={row} press={press} current={selected} className={cx(selected && "selected", archived && "archived")}>
        <button
          type="button"
          tabIndex={-1}
          className="sidebar-tree-item"
          onClick={press}
          aria-current={selected ? "true" : undefined}
          disabled={archived}
        >
          <CampaignRowLabel campaign={campaign} />
        </button>
        <PinToggle campaign={campaign} />
        <CampaignMenu campaign={campaign} />
      </Family>
    </RowHoverCard>
  );
}

function InnerCampaignRow({ node, row }: RowProps<"inner">) {
  const { campaign } = node;
  const viewed = useViewed();
  const pick = usePick();
  // The row is its line, any of its cycles viewed; closed for good, it stands for a picked candidate too.
  const selected = viewed?.campaign === campaign.address && (pick === null || node.branch === undefined);
  const press = () => navigate({ campaign: campaign.address }, { resume: true });
  return (
    <Family row={row} press={press} current={selected} className={selected && "selected"}>
      <button
        type="button"
        tabIndex={-1}
        className="sidebar-tree-item"
        onClick={press}
        aria-current={selected ? "true" : undefined}
      >
        <span className="sidebar-tree-row">
          <span className="sidebar-tree-name">{campaign.label}</span>
          <span className="sidebar-tree-meta sidebar-tree-meta-marked">
            <PhaseMark status={campaign.status} />
            <span className="sidebar-tree-sub">{fmtAgo(campaign.span.last_at)}</span>
            {campaign.note && (
              <span title={campaign.note.detail ?? undefined}>
                <Said tone={campaign.note.tone} label={campaign.note.label} />
              </span>
            )}
          </span>
        </span>
      </button>
    </Family>
  );
}

function CycleRow({ node, row }: RowProps<"cycle">) {
  const { cycle, archived } = node;
  const selected = useIsViewed(cycle.address);
  const lift = figureOf(cycle, "lift")?.value ?? PLACEHOLDER;
  const press = archived ? undefined : () => navigate({ cycle: cycle.address }, { resume: true });
  return (
    <RowHoverCard card={cycle}>
      <Family row={row} press={press} current={selected} className={cx(selected && "selected", archived && "archived")}>
        <button
          type="button"
          tabIndex={-1}
          className="sidebar-tree-item"
          onClick={press}
          aria-current={selected ? "true" : undefined}
          disabled={archived}
        >
          <span className="sidebar-tree-row">
            <span className="sidebar-tree-name">{cycle.label}</span>
            <span className="sidebar-tree-meta sidebar-tree-meta-marked">
              <PhaseMark status={cycle.state.status} />
              <span title={lift}>{lift}</span>
            </span>
          </span>
        </button>
      </Family>
    </RowHoverCard>
  );
}

function RetiredGroupRow({ node, row }: RowProps<"retired">) {
  const n = node.group.candidates.length;
  const [first] = node.group.candidates;
  return (
    <Family row={row} className="retired">
      <span className="sidebar-tree-item">
        <span className="sidebar-tree-row">
          <span className="sidebar-tree-name">
            <span className="sidebar-tree-kind">⑂ {tagLabel(first ?? null, "superseded")}</span>
          </span>
          <span className="sidebar-tree-meta">
            <span className="sidebar-tree-status">{`${n} attempt${n === 1 ? "" : "s"}`}</span>
          </span>
        </span>
      </span>
    </Family>
  );
}

function CandidateRow({ node, row }: RowProps<"candidate">) {
  const { cand, cycle, archived } = node;
  const { isPicked, pick } = useSelectNode({ resume: true });
  const phone = useMediaQuery(PHONE);
  const selected = isPicked(cand);
  const retired = tagValue(cand, "superseded") !== null;
  const elected = tagValue(cand, "verdict") === "elected";
  const [headline] = cand.figures;
  const press = archived
    ? undefined
    : () => {
        pick(cand, cycle);
        // With no side panel it reads in the Candidates view.
        if (phone && !selected) openView("candidates");
      };
  return (
    <RowHoverCard card={cand}>
      <Family
        row={row}
        press={press}
        current={selected}
        className={cx(selected && "selected", retired && "retired", archived && "archived")}
      >
        <button
          type="button"
          tabIndex={-1}
          className="sidebar-tree-item candidate-label"
          onClick={press}
          aria-pressed={selected}
          disabled={archived}
        >
          <span className="sidebar-tree-row">
            <span className="sidebar-tree-name">
              {cand.label}
              {elected && (
                <span className="sidebar-tree-mark tone-attention" role="img" aria-label={tagLabel(cand, "verdict") ?? undefined}>
                  {CROWN}
                </span>
              )}
            </span>
            {headline && <span className="sidebar-tree-meta">{headline.value}</span>}
          </span>
        </button>
      </Family>
    </RowHoverCard>
  );
}
