import { READING_STATE_INFO, type ListedCampaign, type HierarchyCampaign, type RunStatus } from "@/lib/api/types";
import { figureOf, resultOf, tagLabel, tagValue } from "@/lib/derivations";
import { fmtAgo } from "@/lib/format";

// A run's served status, an inner run's outline's included.
export function PhaseMark({ status }: { status: RunStatus }) {
  return (
    <span className={`sidebar-tree-mark tone-${status.tone}`} role="img" aria-label={status.label}>
      {status.glyph}
    </span>
  );
}

// A run in the list: what came out first, then which run it is, then how it stands, what it cost, when.
export function CampaignRowLabel({ campaign }: { campaign: ListedCampaign | HierarchyCampaign }) {
  const started = campaign.entry_kind === "campaign" ? campaign : null;
  const line = started?.children.find((c) => c.address === started.facts.live_cycle);
  const { pair } = resultOf(line?.facts);
  const dataset = tagValue(campaign, "dataset");
  const optimizer = tagLabel(campaign, "optimizer");
  const sub = [
    dataset === campaign.label ? null : dataset,
    optimizer,
    started ? figureOf(started, "rounds")?.value : tagLabel(campaign, "lifecycle"),
    figureOf(campaign, "spend_lifetime")?.value,
    fmtAgo(campaign.span.last_at),
  ];
  return (
    <span className="run-row">
      <span className="run-row-name">{campaign.label}</span>
      {pair?.state === "read" ? (
        <span className="run-row-result" data-side={pair.headline.side}>
          {pair.headline.rate_a_text} → <strong>{pair.headline.rate_b_text}</strong>
        </span>
      ) : (
        <span className="run-row-result quiet">{pair ? READING_STATE_INFO[pair.state].label : started ? "no result yet" : "not started"}</span>
      )}
      <span className="run-row-sub">
        {started && <span className="run-row-state"><PhaseMark status={started.state.status} /> {started.state.status.label}</span>}
        {sub.filter(Boolean).join(" · ")}
      </span>
    </span>
  );
}
