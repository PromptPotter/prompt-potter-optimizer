import { VendorLogo } from "@/components/ui";
import { type ListedCampaign, type HierarchyCampaign, type RunStatus } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { fmtAgo } from "@/lib/format";
import { figureOf, tagLabel } from "@/lib/derivations";

// A run's served status, an inner run's outline's included.
export function PhaseMark({ status }: { status: RunStatus }) {
  return (
    <span className={`sidebar-tree-mark tone-${status.tone}`} role="img" aria-label={status.label}>
      {status.glyph}
    </span>
  );
}

export function CampaignRowLabel({ campaign }: { campaign: ListedCampaign | HierarchyCampaign }) {
  const vendors = campaign.tags.filter((t) => t.kind === "vendor");
  const started = campaign.entry_kind === "campaign" ? campaign : null;
  // An unstarted campaign has no run: its lifecycle word stands where the rounds would.
  const rounds =
    started === null ? tagLabel(campaign, "lifecycle") : figureOf(started, "rounds")?.value;
  const sub = [rounds, fmtAgo(campaign.span.last_at)].filter(Boolean).join(" · ");
  return (
    <span className="sidebar-tree-row">
      <span className="sidebar-tree-name sidebar-tree-name-split">
        {vendors.length > 0 && (
          <span className="sidebar-tree-vendors">
            {vendors.map((v) => (
              <VendorLogo key={v.value} vendor={v.value} />
            ))}
          </span>
        )}
        <span className="ellipsis">{campaign.label}</span>
      </span>
      <span className="sidebar-tree-meta sidebar-tree-meta-marked">
        {started && <PhaseMark status={started.state.status} />}
        <span className="sidebar-tree-spend">{figureOf(campaign, "spend_lifetime")?.value}</span>
      </span>
      {sub && (
        <span
          className={cx("sidebar-tree-sub", vendors.length > 0 && "sidebar-tree-sub-indent")}
          title={sub}
        >
          {sub}
        </span>
      )}
      {campaign.lines
        .filter((line) => line.key.startsWith("beside:"))
        .map((line) => (
          <span
            key={line.key}
            className={cx("sidebar-tree-sub", `tone-${line.tone}`, vendors.length > 0 && "sidebar-tree-sub-indent")}
          >
            <span className="sidebar-tree-mark tone-mark" aria-hidden="true" /> {line.label}
          </span>
        ))}
    </span>
  );
}
