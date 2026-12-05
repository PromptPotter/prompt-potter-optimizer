import { metricInkToken } from "./series";
import type { CandidatesModel } from "./useCandidatesModel";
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
  Toolbar,
  ToolbarFold,
  ToolbarSep,
  ToolbarSpacer,
} from "@/components/ui";
import { exportText, exportUrl } from "@/lib/api/reads";
import type { CyclePath } from "@/lib/ids";
import {
  ABORT_LENS_LABELS,
  DISPLAY_METRIC_INFO,
  EXPORT_TIER_INFO,
  SCORE_LENS_LABELS,
} from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { setDevice, useDevice } from "@/lib/state/view-state";

const lensOptions = (labels: Record<string, string>) =>
  wordRows(labels).map(([value, label]) => ({ value, label }));

const LENS_OPTIONS: readonly { value?: string; label?: string; heading?: string }[] = [
  { value: "", label: "Realized" },
  { heading: "Scoring" },
  ...lensOptions(SCORE_LENS_LABELS),
  { heading: "Abort off" },
  ...lensOptions(ABORT_LENS_LABELS),
];

// A lens no preset names (the criterion panel's) is ticked as itself: one lens, one reading.
function lensOptionsWith(lens: string | null): typeof LENS_OPTIONS {
  if (lens === null || LENS_OPTIONS.some((o) => o.value === lens)) return LENS_OPTIONS;
  return [...LENS_OPTIONS, { heading: "Custom" }, { value: lens, label: lens }];
}

export function CandidatesToolbar({ model: m }: { model: CandidatesModel }) {
  const { rung, hasOverlap, viewedPath } = m;
  const every = useDevice("everyCandidate");
  const overlapNext = [
    hasOverlap
      ? "Read C0 and each new best since on the one set of cells all of them answered. The bars beside it stay on each candidate's own cells."
      : "Pick a set of cells and read every candidate that answered all of it on that one basis. There is no reading to show yet: the best-so-far line is still C0 alone, and a second member arrives with the first round whose result beats it.",
    "Choose which cells the overlap bars are read on — any round's set, or your own pick.",
    "Hide the overlap bars and drop the picked set.",
  ];

  return (
    <Toolbar className="cand-toolbar">
      {m.drilled && viewedPath ? (
        <button
          type="button"
          className="cand-title cand-crumb"
          onClick={() => m.pickCandidate(null)}
          title="Back to this cycle's candidates"
        >
          ‹ {m.viewedLabel} · runs
        </button>
      ) : (
        <span className="cand-title">Candidates</span>
      )}
      {m.readUnder && (
        <Term content={m.readUnder.detail ?? m.readUnder.label}>
          <Badge tone={m.readUnder.tone}>{m.readUnder.label}</Badge>
        </Term>
      )}
      <ToolbarSep />
      <ChipGroup label="Bars" joined>
        {wordRows(DISPLAY_METRIC_INFO).map(([id, d]) => (
          <Chip
            key={id}
            icon
            on={m.metrics.has(id)}
            ink={`var(${metricInkToken(id, m.displayMetric)})`}
            ariaLabel={d.label}
            title={d.title}
            onClick={() => m.toggleMetric(id)}
          >
            {d.glyph}
          </Chip>
        ))}
        <HoverCard
          content={
            m.areCycles ? "Bars are runs: open one to compare its candidates" : overlapNext[rung]
          }
        >
          <Chip
            icon
            on={rung > 0}
            ink={rung === 2 ? "var(--color-new)" : "var(--color-overlap)"}
            disabled={m.overlapDisabled}
            ariaLabel={
              rung === 2
                ? "Choosing which cells the overlap bars are read on; press to turn them off"
                : rung === 1
                  ? "Overlap shown — press to choose its cells"
                  : hasOverlap
                    ? "Show the overlap reading — the adopted line on one shared set of cells"
                    : "Pick a set of cells to read the candidates on"
            }
            onClick={m.stepOverlap}
          >
            ∩
          </Chip>
        </HoverCard>
      </ChipGroup>
      <ToolbarSpacer />
      <ToolbarFold
        label="More candidate options"
        hint="Lens, scoring mask, replayed answers, every candidate, and the θ explainer"
        lit={m.lens !== null || m.maskOpen || m.showCache || !every}
        actions={viewedPath && <RunExports viewedPath={viewedPath} />}
        menu={
          <>
            <MenuRadioGroup
              label="Lens"
              value={m.lens ?? ""}
              options={lensOptionsWith(m.lens)}
              onChange={(lens) => m.setLens({ kind: "expression", lens })}
            />
            <MenuSep />
            <HoverCard content="Pick per-cell terms and reweight them to re-read every score under a criterion you choose.">
              <MenuCheck on={m.maskOpen} onClick={() => m.setMaskOpen(!m.maskOpen)}>
                Scoring mask
              </MenuCheck>
            </HoverCard>
            <HoverCard content={m.replayed.detail}>
              <MenuCheck
                on={m.showCache}
                onClick={() => setDevice({ showCache: !m.showCache })}
              >
                {/* "Replayed", never "cache": `cache` names the provider's prefix discount elsewhere. */}
                {m.replayed.label}
                {m.replayed.value ? ` · ${m.replayed.value}` : ""}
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
                m.hasCompareKey
                  ? "Read this searchpoint beside others on the Compare tab"
                  : "Pick a candidate first: a bar, a node or a forest stub"
              }
            >
              <MenuCheck
                on={m.compareOn}
                disabled={m.compareDisabled}
                onClick={() => {
                  if (m.compareDisabled) return;
                  m.toggleCompare();
                }}
              >
                Compare this searchpoint
              </MenuCheck>
            </HoverCard>
          </>
        }
      />
    </Toolbar>
  );
}

// The run's export doors: copy a pasted tier, download a filed one.
function RunExports({ viewedPath }: { viewedPath: CyclePath }) {
  return (
    <>
      <CopyButton
        title="Copy this run's candidates"
        choices={wordRows(EXPORT_TIER_INFO).filter(([, t]) => t.pasted).map(([id, t]) => ({
          key: id,
          label: t.label,
          data: () => exportText(viewedPath, id),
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
          wordRows(EXPORT_TIER_INFO).filter(([, t]) => !t.pasted).map(([id, t]) => (
            <MenuItem
              key={id}
              onClick={() => {
                close();
                window.location.assign(exportUrl(viewedPath, id));
              }}
            >
              {t.label}
            </MenuItem>
          ))
        }
      </Menu>
    </>
  );
}
