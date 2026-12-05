import { useState, type ReactNode } from "react";
import {
  Badge,
  Button,
  CopyButton,
  Icon,
  Said,
  Toolbar,
  ToolbarFold,
  VendorLogo,
} from "@/components/ui";
import { familyOfGlance, openColumns } from "@/components/shell/families";
import { Figure, FigureRow, ViewDoor } from "@/components/shell/FigureRow";
import type { FamilyId } from "@/lib/address";
import { CriterionLine } from "@/components/criterion/Criterion";
import { SpendBuckets } from "@/components/shell/SpendBuckets";
import type { HierarchyCampaign, Figure as FigureType } from "@/lib/api/types";
import { BRAND } from "@/lib/brand";
import { cx } from "@/lib/cx";
import { tagValue, type FigureKey } from "@/lib/derivations";
import { fmtAgo } from "@/lib/format";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import { pathLeaf, type CyclePath } from "@/lib/ids";
import { useViewedCycle, useViewedDatasetName, useViewedLineage } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/poll";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { TERMS } from "@/lib/terms";
import {
  navigate,
  openView,
  useCheckin,
  useChosen,
  useViewed,
  useViewedListing,
  useViews,
} from "@/lib/state/workspace";

// "Where is this run", over every subject: its title row, and under a run its setup and the viewed
// cycle's served figures, each the door to the view that reads it; any other open view gets a door
// of its own. A phone's title row leads with the way back to the list.
export function RunMasthead() {
  const viewed = useViewed();
  const chosen = useChosen();
  const checkin = useCheckin();
  const viewedPath = viewed?.path ?? null;
  const { running } = useRegistry();
  const listing = useViewedListing();
  // A run's is its viewed leaf's; a check-in's, its unstarted campaign's.
  const leafDataset = useViewedDatasetName();
  const dataset = viewed ? leafDataset : tagValue(listing, "dataset");
  const runsWith = useViewedCampaign()?.facts.runs_with ?? null;
  return (
    <header className={cx("run-header", listing === null && viewedPath === null && "is-bare")}>
      <div className="run-header-inner">
        <div className="run-title">
          <Button
            variant="ghost"
            className={cx("run-back", running.length > 0 && "tone-live")}
            aria-label={running.length > 0 ? `Campaigns — ${running.length} running` : "Campaigns"}
            onClick={() => openView("campaigns")}
          >
            <Icon size={20} viewBox="0 0 20 20" strokeWidth={1.6}>
              <path d="M11.5 5 6.5 10l5 5" />
            </Icon>
            {running.length > 0 && <span className="phase-dot" aria-hidden="true" />}
          </Button>
          {/* What the page shows: the served dataset, then the model ids its pipeline resolved. */}
          <span className="run-name">{dataset ?? (checkin ? "New campaign" : BRAND.shortName)}</span>
          {runsWith && runsWith.vendors.length > 0 && (
            <span className="run-models">
              {runsWith.vendors.map((v) => (
                <span key={v.vendor} className="run-model">
                  <VendorLogo vendor={v.vendor} models={v.models} />
                  {v.models.join(" · ")}
                </span>
              ))}
            </span>
          )}
          {viewed && (
            <span className="run-actions">
              <ToolbarFold
                label="This cycle's id"
                actions={
                  <span className="run-id">
                    ID: {viewed.leaf.cycleId}
                    <CopyButton data={viewed.leaf.cycleId} title="Copy this cycle's id" />
                  </span>
                }
              />
            </span>
          )}
          {chosen && (
            <Button
              className="figure-btn"
              onClick={() => navigate(null)}
              aria-label="Follow your run instead of this chosen one"
            >
              Follow
            </Button>
          )}
        </div>
        {viewedPath === null ? (
          <SubjectDoors />
        ) : (
          <RunFacts path={viewedPath} campaign={listing?.entry_kind === "campaign" ? listing : null} />
        )}
      </div>
    </header>
  );
}

// The viewed leaf's campaign off the deep read: a drilled-in inner run names its own pipeline.
function useViewedCampaign(): HierarchyCampaign | null {
  const cycle = useViewedCycle();
  const { index } = useViewedLineage();
  const entry = cycle?.parent ? index.byAddress.get(cycle.parent) : undefined;
  return entry?.entry_kind === "campaign" ? entry : null;
}

// The open views no served figure is the door of; with one view open there is nowhere to go.
function useUnnamedViews(named: readonly (FamilyId | null)[]): FamilyId[] {
  const columns = openColumns(useViews());
  if (columns.length < 2) return [];
  return columns.map((v) => v.family).filter((family) => !named.includes(family));
}

function SubjectDoors() {
  const unnamed = useUnnamedViews([]);
  if (unnamed.length === 0) return null;
  return (
    <FigureRow>
      {unnamed.map((family) => (
        <ViewDoor key={family} family={family} />
      ))}
    </FigureRow>
  );
}

function RunFacts({ path, campaign }: { path: CyclePath; campaign: HierarchyCampaign | null }) {
  const { dash } = useViewedDashboard();
  const cycle = useViewedCycle();
  const served = useServedCriterion();
  const innerLeaf = path.length > 1 ? pathLeaf(path) : null;
  // The line's count stands after the rounds: the dashboard serves it, over the line the bars draw.
  const rows = (cycle?.figures ?? []).flatMap((row) =>
    row.key === "rounds" && dash ? [row, dash.line_count] : [row],
  );
  const figures = rows.map((row) => ({ row, opens: familyOfGlance(row.key) }));
  const unnamed = useUnnamedViews(figures.map((f) => f.opens));
  const [whole, setWhole] = useState(false);
  // What the masthead adds to a served figure's Term, by its key.
  const details: Partial<Record<FigureKey, ReactNode>> = {
    lift: TERMS.masthead_best,
    spend: dash && <SpendBuckets metered={dash.spend_metered} meterLines={dash} />,
  };
  // The masthead draws no sub line, so a figure's sub leads its Term.
  const hover = (row: FigureType) => {
    const extra = details[row.key];
    if (!row.sub) return extra;
    return extra ? <>{row.sub}. {extra}</> : row.sub;
  };

  return (
    <>
      <Toolbar className={cx("run-setup", whole && "is-whole")}>
        <div className="run-setup-lines">
          {innerLeaf && (
            <span className="inner-breadcrumb">
              <span className="inner-breadcrumb-sep" aria-hidden="true">
                ⤷
              </span>
              <span className="inner-breadcrumb-label" title={innerLeaf.campaignId}>
                inner: {innerLeaf.campaignId}
              </span>
            </span>
          )}
          {campaign && (
            <>
              {campaign.facts.label && <Badge>{campaign.facts.label}</Badge>}
              {fmtAgo(campaign.span.last_at)}
            </>
          )}
          {served.formula ? <CriterionLine mask={served.mask} /> : null}
          {cycle?.lines.map((row) => (
            <Said
              key={row.key}
              tone={row.tone}
              label={row.label}
              sub={row.sub}
              detail={row.detail}
            />
          ))}
        </div>
        {/* A phone clamps the setup to one line under the title; a tap reads it whole. */}
        <button
          type="button"
          className="run-setup-toggle"
          aria-expanded={whole}
          onClick={() => setWhole((w) => !w)}
        >
          {whole ? "less" : "more"}
        </button>
      </Toolbar>
      <FigureRow>
        {figures.map(({ row, opens }) => (
          <Figure key={row.key} row={row} detail={hover(row)} opens={opens} />
        ))}
        {unnamed.map((family) => (
          <ViewDoor key={family} family={family} />
        ))}
      </FigureRow>
    </>
  );
}
