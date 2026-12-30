import { metricInkToken } from "./series";
import type { useCandidateBars } from "./useCandidateBars";
import {
  Badge,
  Chip,
  ChipGroup,
  CopyButton,
  Term,
  HoverCard,
  IconDownload,
  Menu,
  MenuCheck,
  MenuItem,
  MenuRadioGroup,
  MenuSep,
  ToolbarFold,
  ToolbarSep,
  ToolbarSpacer,
} from "@/components/ui";
import { exportText, exportUrl } from "@/lib/api/campaign-reads";
import {
  ABORT_LENS_LABELS,
  BENCH_COLUMN_INFO,
  EXPORT_TIER_INFO,
  READING_STATE_INFO,
  type ServedDashboard,
} from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { samePin } from "@/lib/address";
import { electedColumns, overlapReads, overlapRung, shownMetrics, toggledMetrics } from "@/lib/derivations";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import { fitnessLens, lensOf, type ServedScoring } from "@/lib/state/scoring-mask";
import { useViewedCycle, useViewedLineage } from "@/lib/state/lineage";
import { setDevice, setViewState, useDevice, useViewState } from "@/lib/state/view-state";
import { pickCandidate, pin, setViewKeys, useKeys, usePick, usePins, useViewed } from "@/lib/state/workspace";

type Bars = ReturnType<typeof useCandidateBars>;

const lensOptions = (labels: Record<string, string>) =>
  wordRows(labels).map(([value, label]) => ({ value, label }));

type LensOption = { value?: string; label?: string; heading?: string };

// The scoring preset is the served knob's (`fitnessLens`). A lens no preset names (the criterion
// panel's) is ticked as itself: one lens, one reading.
function lensOptionsWith(lens: string | null, served: ServedScoring): readonly LensOption[] {
  const preset = fitnessLens(served);
  const options: LensOption[] = [
    { value: "", label: "Realized" },
    ...(preset === null ? [] : [{ heading: "Scoring" }, { value: preset, label: served.fitness ?? preset }]),
    { heading: "Abort off" },
    ...lensOptions(ABORT_LENS_LABELS),
  ];
  if (lens === null || options.some((o) => o.value === lens)) return options;
  return [...options, { heading: "Custom" }, { value: lens, label: lens }];
}

export function CandidatesToolbar({ dash, bars, drilled }: { dash: ServedDashboard; bars: Bars; drilled: boolean }) {
  const keys = useKeys();
  const { lens } = keys;
  const { tree, readUnder } = useViewedLineage();
  const { overlap, areCycles, picked, sampleUniverse, viewedNode } = bars;
  const pick = usePick();
  const pins = usePins();
  const served = useServedCriterion();
  const maskOpen = useViewState(tree?.address ?? null, "maskOpen");
  const showCache = useDevice("showCache");
  const every = useDevice("everyCandidate");
  const address = useViewed()?.address ?? null;
  const metrics = shownMetrics(keys.metrics, dash.display_metric);
  const elected = electedColumns(useViewedCycle()?.facts);
  const replayed = dash.line_replayed;
  const rung = overlapRung(keys, bars);
  // Off the served reading, not the views, which null `overlap` for everyone off the set.
  const hasOverlap = overlapReads(overlap) && !areCycles;
  const stepOverlap = () => {
    if (rung === 2) setViewKeys({ samples: null, overlapHidden: true });
    else if (rung === 1 || !hasOverlap)
      setViewKeys({ samples: overlap?.positions.length ? overlap.positions : sampleUniverse, overlapHidden: false });
    else setViewKeys({ overlapHidden: false });
  };
  // The pick under the viewed samples is the pin this toggle writes; a candidate takes no lens
  // (`cycle_paths.py::Subject.parse` refuses one off a cycle).
  const pickPin = pick && { address: pick, lens: null, samples: keys.samples?.length ? keys.samples : null };
  const pinned = !!pickPin && pins.some((p) => samePin(p, pickPin));
  const overlapNext = [
    hasOverlap
      ? "Read C0 and each new best since on the one set of cells all of them answered. The bars beside it stay on each candidate's own cells."
      : `Pick a set of cells and read every candidate that answered all of it on that one basis.${overlap == null ? "" : ` On the origin panel: ${READING_STATE_INFO[overlap.lead.state].label}. ${READING_STATE_INFO[overlap.lead.state].sentence}`}`,
    "Choose which cells the overlap bars are read on — any round's set, or your own pick.",
    "Hide the overlap bars and drop the picked set.",
  ];

  return (
    <>
      {drilled && address && (
        <button
          type="button"
          className="cand-crumb"
          onClick={() => pickCandidate(null)}
          title="Back to this cycle's candidates"
        >
          ‹ {viewedNode?.label ?? "runs"} · runs
        </button>
      )}
      {readUnder && (
        <Term content={readUnder.detail ?? readUnder.label}>
          <Badge tone={readUnder.tone}>{readUnder.label}</Badge>
        </Term>
      )}
      <ToolbarSep />
      <ChipGroup label="Bars" joined>
        {wordRows(BENCH_COLUMN_INFO).map(([id, d]) => (
          <Chip
            key={id}
            icon
            on={metrics.has(id) && !picked}
            disabled={picked}
            ink={`var(${metricInkToken(id, elected)})`}
            ariaLabel={served[id] ?? d.title}
            title={d.title}
            onClick={() => setViewKeys({ metrics: toggledMetrics(id, metrics, dash.display_metric) })}
          >
            {d.glyph}
          </Chip>
        ))}
        <HoverCard
          content={
            areCycles ? "Bars are runs: open one to compare its candidates" : overlapNext[rung]
          }
        >
          <Chip
            icon
            on={rung > 0}
            ink={rung === 2 ? "var(--color-new)" : "var(--color-overlap)"}
            disabled={areCycles || (!hasOverlap && sampleUniverse.length === 0)}
            ariaLabel={
              rung === 2
                ? "Choosing which cells the overlap bars are read on; press to turn them off"
                : rung === 1
                  ? "Overlap shown — press to choose its cells"
                  : hasOverlap
                    ? "Show the overlap reading — the adopted line on one shared set of cells"
                    : "Pick a set of cells to read the candidates on"
            }
            onClick={stepOverlap}
          >
            ∩
          </Chip>
        </HoverCard>
      </ChipGroup>
      <ToolbarSpacer />
      <ToolbarFold
        label="More candidate options"
        hint="Lens, scoring mask, replayed answers, every candidate, and the θ explainer"
        lit={lens !== null || maskOpen || showCache || !every}
        actions={address && <RunExports address={address} />}
        menu={
          <>
            <MenuRadioGroup
              label="Lens"
              value={lens ?? ""}
              options={lensOptionsWith(lens, served)}
              onChange={(next) => setViewKeys({ lens: lensOf(next, served) })}
            />
            <MenuSep />
            <HoverCard content="Pick per-cell terms and reweight them to re-read every score under a criterion you choose.">
              <MenuCheck on={maskOpen} onClick={() => setViewState(tree?.address ?? null, { maskOpen: !maskOpen })}>
                Scoring mask
              </MenuCheck>
            </HoverCard>
            <HoverCard content={replayed.detail}>
              <MenuCheck
                on={showCache}
                onClick={() => setDevice({ showCache: !showCache })}
              >
                {/* "Replayed", never "cache": `cache` names the provider's prefix discount elsewhere. */}
                {replayed.label}
                {replayed.value ? ` · ${replayed.value}` : ""}
              </MenuCheck>
            </HoverCard>
            <HoverCard content="Off, each round shows the one arm its election is read off; the round in flight shows every arm it races.">
              <MenuCheck on={every} onClick={() => setDevice({ everyCandidate: !every })}>
                Every candidate
              </MenuCheck>
            </HoverCard>
            <MenuSep />
            <HoverCard
              content={
                pickPin
                  ? "Pin this searchpoint: Leader reads it beside the leader and its origin"
                  : "Pick a candidate first: a bar, a node or a forest stub"
              }
            >
              <MenuCheck
                on={pinned}
                disabled={!pickPin}
                onClick={() => {
                  if (pickPin) pin(pickPin);
                }}
              >
                Pin this searchpoint
              </MenuCheck>
            </HoverCard>
          </>
        }
      />
    </>
  );
}

// The run's export doors: copy a pasted tier, download a filed one. None where no link can leave the page.
function RunExports({ address }: { address: string }) {
  const filed = wordRows(EXPORT_TIER_INFO).flatMap(([id, t]) => {
    const url = t.pasted === false ? exportUrl(address, id) : null;
    return url === null ? [] : [{ id, url, label: t.label }];
  });
  if (filed.length === 0) return null;
  return (
    <>
      <CopyButton
        title="Copy this run's candidates"
        choices={wordRows(EXPORT_TIER_INFO).filter(([, t]) => t.pasted).map(([id, t]) => ({
          key: id,
          label: t.label,
          data: () => exportText(address, id),
        }))}
      />
      <Menu
        align="right"
        renderTrigger={({ open, toggle }) => (
          <Chip
            icon
            on={open}
            expanded={open}
            ariaLabel="Download this run"
            title="Download this run"
            onClick={toggle}
          >
            <IconDownload />
          </Chip>
        )}
      >
        {({ close }) =>
          filed.map(({ id, url, label }) => (
            <MenuItem
              key={id}
              onClick={() => {
                close();
                window.location.assign(url);
              }}
            >
              {label}
            </MenuItem>
          ))
        }
      </Menu>
    </>
  );
}
