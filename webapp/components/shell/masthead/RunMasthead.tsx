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
import { ActButton } from "@/components/act/ActMenu";
import { DOORS, FAMILIES, familyOfGlance } from "@/components/shell/families";
import { Figure, FigureRow, ViewDoor } from "@/components/shell/FigureRow";
import type { FamilyId } from "@/lib/address";
import { CriterionLine } from "@/components/criterion/Criterion";
import { SpendBuckets } from "@/components/shell/SpendBuckets";
import type { HierarchyCampaign, Figure as FigureType } from "@/lib/api/types";
import { BRAND } from "@/lib/brand";
import { cx } from "@/lib/cx";
import { tagValue, type FigureKey } from "@/lib/derivations";
import { fmtAgo } from "@/lib/format";
import { useWeighables } from "@/lib/hooks/useConnector";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import { useViewedCycle, useViewedDatasetName, useViewedLineage } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { useAuth } from "@/lib/state/auth";
import { TERMS } from "@/lib/terms";
import {
  navigate,
  openView,
  useCheckin,
  useChosen,
  useViewed,
  useViewedListing,
  type ViewedCycle,
} from "@/lib/state/workspace";

// "Where is this run", over every subject: its title row, and under a run its setup and the viewed
// cycle's served figures, each the door to the view that reads it; every other view gets a door
// of its own. A phone's title row leads with the way back to the list.
export function RunMasthead() {
  const viewed = useViewed();
  const chosen = useChosen();
  const checkin = useCheckin();
  const { running } = useRegistry();
  const listing = useViewedListing();
  // A run's is its viewed leaf's; a check-in's, its unstarted campaign's.
  const leafDataset = useViewedDatasetName();
  const dataset = viewed ? leafDataset : tagValue(listing, "dataset");
  const runsWith = useViewedCycle()?.facts.runs_with ?? null;
  return (
    <header className={cx("run-header", listing === null && viewed === null && "is-bare")}>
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
                label="This cycle's address"
                actions={
                  <span className="run-id">
                    {viewed.address}
                    <CopyButton data={viewed.address} title="Copy this cycle's address" />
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
        {viewed === null ? (
          <SubjectDoors />
        ) : (
          <RunFacts viewed={viewed} campaign={listing?.entry_kind === "campaign" ? listing : null} />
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

// The doors no served figure is: a family none names, valueless; authed chrome only signed in (I4).
function useUnnamedDoors(named: readonly (FamilyId | null)[]): FamilyId[] {
  const signedIn = useAuth().status === "authed";
  return DOORS.filter((f) => !named.includes(f) && (signedIn || !FAMILIES[f].authed));
}

function SubjectDoors() {
  return (
    <FigureRow>
      {useUnnamedDoors([]).map((family) => (
        <ViewDoor key={family} family={family} />
      ))}
    </FigureRow>
  );
}

function RunFacts({ viewed, campaign }: { viewed: ViewedCycle; campaign: HierarchyCampaign | null }) {
  const { dash } = useViewedDashboard();
  const cycle = useViewedCycle();
  const served = useServedCriterion();
  const terms = useWeighables();
  const own = useViewedCampaign();
  const inner = viewed.root !== null && viewed.root !== viewed.address ? own : null;
  // The line's count stands after the rounds: the dashboard serves it, over the line the bars draw.
  const rows = (cycle?.figures ?? []).flatMap((row) =>
    row.key === "rounds" && dash ? [row, dash.line_count] : [row],
  );
  const figures = rows.map((row) => ({ row, opens: familyOfGlance(row.key) }));
  const unnamed = useUnnamedDoors(figures.map((f) => f.opens));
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
          {inner && (
            <span className="inner-breadcrumb">
              <span className="text-dim" aria-hidden="true">
                ⤷
              </span>
              <span className="inner-breadcrumb-label" title={inner.address}>
                inner: {inner.label}
              </span>
            </span>
          )}
          {campaign && (
            <>
              {campaign.facts.label && <Badge>{campaign.facts.label}</Badge>}
              {fmtAgo(campaign.span.last_at)}
            </>
          )}
          {served.formula ? <CriterionLine text={served.formula} fitness={served.fitness} terms={terms} /> : null}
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
      {cycle?.offer && (
        <div className="run-offer" role="group" aria-label="The final test">
          <Said {...cycle.offer.said} />
          <span className="run-offer-acts">
            {cycle.offer.acts.map((act) => (
              <ActButton key={act.label} act={act} subject={viewed.address} />
            ))}
          </span>
        </div>
      )}
    </>
  );
}
