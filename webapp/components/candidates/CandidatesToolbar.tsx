import type { useCandidateBars } from "./useCandidateBars";
import {
  Badge,
  Chip,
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
import { EXPORT_TIER_INFO, type ServedDashboard } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { samePin } from "@/lib/address";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import { lensOf } from "@/lib/state/scoring-mask";
import { useViewedLineage } from "@/lib/state/lineage";
import { setDevice, setViewState, useDevice, useViewState } from "@/lib/state/view-state";
import { pickCandidate, pin, setViewKeys, useKeys, usePick, usePins, useViewed } from "@/lib/state/workspace";

type Bars = ReturnType<typeof useCandidateBars>;

type LensOption = { value?: string; label?: string; heading?: string };

// The criterion panel's lens is ticked as itself: one lens, one reading.
function lensOptionsWith(lens: string | null): readonly LensOption[] {
  const realized = { value: "", label: "Realized" };
  return lens === null ? [realized] : [realized, { heading: "Custom" }, { value: lens, label: lens }];
}

export function CandidatesToolbar({ dash, bars, drilled }: { dash: ServedDashboard; bars: Bars; drilled: boolean }) {
  const keys = useKeys();
  const { lens } = keys;
  const { tree, readUnder } = useViewedLineage();
  const { areCycles, sampleUniverse, viewedNode } = bars;
  const pick = usePick();
  const pins = usePins();
  const served = useServedCriterion();
  const maskOpen = useViewState(tree?.address ?? null, "maskOpen");
  const showCache = useDevice("showCache");
  const every = useDevice("everyCandidate");
  const address = useViewed()?.address ?? null;
  const replayed = dash.line_replayed;
  const picking = keys.samples != null && !areCycles;
  // The pick under the viewed samples is the pin this toggle writes; a candidate takes no lens
  // (`cycle_paths.py::Subject.parse` refuses one off a cycle).
  const pickPin = pick && { address: pick, lens: null, samples: keys.samples?.length ? keys.samples : null };
  const pinned = !!pickPin && pins.some((p) => samePin(p, pickPin));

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
      <HoverCard
        content={
          areCycles
            ? "Bars are runs: open one to compare its candidates"
            : picking
              ? "Drop the picked set."
              : "Pick a set of cells and read every candidate that answered all of it on that one basis."
        }
      >
        <Chip
          icon
          on={picking}
          ink="var(--color-new)"
          disabled={areCycles || sampleUniverse.length === 0}
          ariaLabel="Read the candidates on a picked set of cells"
          onClick={() => setViewKeys({ samples: picking ? null : sampleUniverse })}
        >
          ∩
        </Chip>
      </HoverCard>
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
              options={lensOptionsWith(lens)}
              onChange={(next) => setViewKeys({ lens: lensOf(next, served) })}
            />
            <MenuSep />
            <HoverCard content="Type a criterion to re-read every score under it.">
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
