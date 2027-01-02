import { useContext } from "react";
import { CopyItem, HoverCard, MenuCheck, MenuGroup, MenuItem, MenuSep, Standing } from "@/components/ui";
import { CHART_ROWS, samePin, type ChartRow } from "@/lib/address";
import { exportText, exportUrl } from "@/lib/api/campaign-reads";
import { EXPORT_TIER_INFO, type ServedDashboard } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { boxId, chartLeaf } from "@/lib/boxes";
import { sameSampleSet } from "@/lib/derivations";
import { addChart, closeBox, closeChart, setChart, takeOut } from "@/lib/state/arrangement";
import { useChart } from "@/lib/state/chart";
import { useViewedLineage } from "@/lib/state/lineage";
import { pin, useCharts, usePick, usePins, useViewed } from "@/lib/state/workspace";
import type { MaskPanel } from "./ChartMask";

const ROW_LABELS: Record<ChartRow, string | null> = { score: null, spend: "Spend", time: "Time", descent: "Descent" };
const NO_SAME =
  "No question was put to the start and to every later winner: each round asks new ones. Pick one round to read the prompts that met in it on the same questions.";
const FORMULA =
  "What an answer is scored by. Another formula re-reads every answer this run recorded and decides its rounds again; nothing is asked anew. A model, a prompt or a node’s setting has no answers to re-read: steer and fork on a candidate tries one.";

// All that can be changed of a chart and done with it, behind its one ⋯; what stands otherwise than at first its head says.
export function ChartMenu({ dash, open, onOpen }: { dash: ServedDashboard; open: MaskPanel; onOpen: (open: MaskPanel) => void }) {
  const chart = useChart();
  const { id, rows, samples, leaders, cached, lens, perCandidate, freed } = chart;
  const { line_replayed: replayed, shared } = dash;
  const all = useViewedLineage().tree?.facts.deep?.candidates;
  const pick = usePick();
  const pins = usePins();
  const pickPin = pick && { address: pick, samples };
  const same = samples !== null && sameSampleSet(samples, shared);
  const picking = open === "samples" || (samples !== null && !same);
  const read = (to: number[] | null, panel: MaskPanel = null) => {
    setChart(id, { samples: to });
    onOpen(panel);
  };
  return (
    <>
      <MenuGroup label="Rows">
        {CHART_ROWS.map((row) => {
          const on = rows.includes(row);
          return (
            <MenuCheck key={row} on={on} disabled={on && rows.length === 1} onClick={() => setChart(id, { rows: CHART_ROWS.filter((r) => (r === row ? !on : rows.includes(r))) })}>
              {ROW_LABELS[row] ?? dash.level_label ?? "Score"}
            </MenuCheck>
          );
        })}
        {rows.includes("spend") && (
          <MenuCheck on={perCandidate} onClick={() => setChart(id, { perCandidate: !perCandidate })}>
            Spend per candidate
          </MenuCheck>
        )}
        <MenuCheck on={freed} onClick={() => setChart(id, { freed: !freed })}>
          {all ? `The whole tree, ${all} candidates` : "The whole tree"}
        </MenuCheck>
      </MenuGroup>
      <MenuSep />
      <MenuGroup label="Questions">
        <MenuCheck on={!picking && !same} onClick={() => read(null)}>
          Each round’s own
        </MenuCheck>
        <HoverCard content={shared.length === 0 ? NO_SAME : "The questions put to the start and to every round’s winner."}>
          <MenuCheck on={same && !picking} disabled={shared.length === 0} onClick={() => read(shared)}>
            {shared.length === 0 ? "The same" : `The same ${shared.length}`}
          </MenuCheck>
        </HoverCard>
        <MenuCheck on={picking} onClick={() => read(samples, "samples")}>
          {samples === null || same ? "Pick…" : `Picked ${samples.length}…`}
        </MenuCheck>
      </MenuGroup>
      <MenuSep />
      <MenuGroup label="Candidates">
        <HoverCard content={FORMULA}>
          <MenuCheck on={lens !== null || open === "lens"} onClick={() => onOpen("lens")}>
            What if another formula…
          </MenuCheck>
        </HoverCard>
        <HoverCard content="Off, each closed round shows the one candidate it was decided on; the round in flight shows every one.">
          <MenuCheck on={!leaders} onClick={() => setChart(id, { leaders: !leaders })}>
            Every candidate
          </MenuCheck>
        </HoverCard>
        <HoverCard content={replayed.detail}>
          <MenuCheck on={cached} onClick={() => setChart(id, { cached: !cached })}>
            {/* "Replayed", never "cache": `cache` names the provider's prefix discount elsewhere. */}
            {replayed.label}
            {replayed.value ? ` · ${replayed.value}` : ""}
          </MenuCheck>
        </HoverCard>
        <HoverCard content={pickPin ? "It is read beside the start and the best" : "Choose a candidate first: a bar, or a dot of its descent"}>
          <MenuCheck on={!!pickPin && pins.some((p) => samePin(p, pickPin))} disabled={!pickPin} onClick={() => pickPin && pin(pickPin)}>
            Pin this candidate
          </MenuCheck>
        </HoverCard>
      </MenuGroup>
      <MenuSep />
      <RunExports />
      <ChartBox />
    </>
  );
}

// The run's export doors: copy a pasted tier, download a filed one. None where no link can leave the page.
function RunExports() {
  const address = useViewed()?.address;
  const tiers = address === undefined ? [] : wordRows(EXPORT_TIER_INFO).map(([id, t]) => ({ ...t, id, url: exportUrl(address, id) }));
  const filed = tiers.filter((t) => t.pasted === false && t.url !== null);
  if (address === undefined || filed.length === 0) return null;
  return (
    <>
      <MenuGroup label="This run’s candidates">
        {tiers.map(({ id, label, pasted, url }) =>
          pasted ? (
            <CopyItem key={id} data={() => exportText(address, id)}>{`Copy: ${label}`}</CopyItem>
          ) : (
            url && <MenuItem key={id} onClick={() => window.location.assign(url)}>{`Download: ${label}`}</MenuItem>
          ),
        )}
      </MenuGroup>
      <MenuSep />
    </>
  );
}

// What is done with the box it stands in, where boxes move.
function ChartBox() {
  const { tied, moves } = useContext(Standing);
  const chart = useChart();
  const charts = useCharts();
  const box = chartLeaf(chart.id);
  if (!moves) return null;
  return (
    <>
      <MenuItem onClick={() => addChart(chart)}>Another chart like this one</MenuItem>
      {tied(boxId(box)) ? (
        <MenuItem onClick={() => takeOut(box)}>Take out into a box of its own</MenuItem>
      ) : (
        <MenuItem onClick={() => closeBox(box)}>Put back under the figures</MenuItem>
      )}
      {charts.length > 1 && <MenuItem onClick={() => closeChart(chart.id)}>Close this chart</MenuItem>}
    </>
  );
}
