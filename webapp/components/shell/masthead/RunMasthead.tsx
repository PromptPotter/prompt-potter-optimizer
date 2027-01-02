import type { ReactNode } from "react";
import {
  Badge,
  Button,
  CopyItem,
  Icon,
  MenuItem,
  MoreMenu,
  Said,
  VendorLogo,
} from "@/components/ui";
import { ActButton } from "@/components/act/ActMenu";
import { Figure, FigureRow } from "@/components/shell/FigureRow";
import { CriterionLine } from "@/components/criterion/Criterion";
import { SpendBuckets } from "@/components/shell/SpendBuckets";
import { RoundsLine } from "./RoundsLine";
import type { HierarchyCampaign, Figure as FigureType } from "@/lib/api/types";
import { BRAND } from "@/lib/brand";
import { cx } from "@/lib/cx";
import { figureOf, tagLabel, type FigureKey } from "@/lib/derivations";
import { fmtAgo } from "@/lib/format";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import { useViewedCycle, useViewedLineage } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useRegistry } from "@/lib/hooks/useRegistry";
import type { ViewedCycle } from "@/lib/state/screen";
import { navigate, openPage, useCheckin, useHoldsRun, useViewed, useViewedListing } from "@/lib/state/workspace";

// "Where is this run", over every subject: its title row, and under a run what its cycle says of itself and four figures,
// its rounds the last of them. A phone's title row leads with the way back to the list.
export function RunMasthead() {
  const viewed = useViewed();
  const held = useHoldsRun();
  const served = useServedCriterion();
  const checkin = useCheckin();
  const { running } = useRegistry();
  const listing = useViewedListing();
  const cycle = useViewedCycle();
  // A run's is its viewed leaf's; a check-in's, its unstarted campaign's.
  const dataset = tagLabel(viewed ? cycle : listing, "dataset") ?? viewed?.dataset;
  const runsWith = cycle?.facts.runs_with ?? null;
  const campaign = listing?.entry_kind === "campaign" ? listing : null;
  return (
    <header className={cx("run-header", listing === null && viewed === null && "is-bare")}>
      <div className="run-header-inner">
        <div className="run-title">
          <Button
            variant="ghost"
            className={cx("run-back", running.length > 0 && "tone-live")}
            aria-label={running.length > 0 ? `Campaigns — ${running.length} running` : "Campaigns"}
            onClick={() => openPage("campaigns")}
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
              <MoreMenu of="this run">
                <div className="run-about">
                  {campaign?.facts.label && <Badge>{campaign.facts.label}</Badge>}
                  {campaign && <span>{fmtAgo(campaign.span.last_at)}</span>}
                  {served.formula && <CriterionLine text={served.formula} />}
                  <span className="run-id">{viewed.address}</span>
                </div>
                <CopyItem data={viewed.address}>Copy this address</CopyItem>
                {held && <MenuItem onClick={() => navigate(null)}>Follow the run that runs</MenuItem>}
              </MoreMenu>
            </span>
          )}
        </div>
        {viewed && <RunFacts viewed={viewed} />}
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

// What stands at its place on every run, in this order.
const HEAD: readonly FigureKey[] = ["state", "result", "spend", "rounds"];

function RunFacts({ viewed }: { viewed: ViewedCycle }) {
  const { dash } = useViewedDashboard();
  const cycle = useViewedCycle();
  const own = useViewedCampaign();
  const inner = viewed.root !== null && viewed.root !== viewed.address ? own : null;
  // What the masthead adds to a served figure's Term, by its key.
  const details: Partial<Record<FigureKey, ReactNode>> = {
    state: dash?.stop?.said,
    spend: dash && <SpendBuckets metered={dash.spend_metered} meterLines={dash} />,
    rounds: dash && `${dash.line_count.label}: ${dash.line_count.value}`,
  };
  // The masthead draws the Result's sub line alone, so any other figure's sub leads its Term.
  const hover = (row: FigureType) => {
    const extra = details[row.key];
    if (!row.sub || row.key === "result") return extra;
    return extra ? <>{row.sub}. {extra}</> : row.sub;
  };

  return (
    <>
      {(!!inner || !!cycle?.lines.length) && (
        <div className="run-setup">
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
          {cycle?.lines.map((row) => <Said key={row.key} tone={row.tone} label={row.label} sub={row.sub} detail={row.detail} />)}
        </div>
      )}
      <FigureRow>
        {HEAD.map((key) => {
          const row = figureOf(cycle, key);
          return row && <Figure key={key} row={row} detail={hover(row)} drawn={key === "rounds" && dash && dash.rounds.length > 0 && <RoundsLine dash={dash} />} />;
        })}
      </FigureRow>
      {cycle?.final_test && (
        <div className="run-test" role="group" aria-label="The final test">
          <Said {...cycle.final_test.said} />
          <span className="run-test-acts">
            {cycle.final_test.acts.map((act) => (
              <ActButton key={act.label} act={act} subject={viewed.address} />
            ))}
          </span>
        </div>
      )}
    </>
  );
}
