import { Desk } from "@/components/desk/Desk";
import { WINDOWS } from "@/components/desk/windows";
import { Chip, ChipGroup } from "@/components/ui";
import type { HOST_VIEWS } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { windowsOf, type WindowKind } from "@/lib/desk";
import { closeWindow, openWindow, useDesk } from "@/lib/state/workspace";

// Which window answers each view a chat may ask for.
export const HOST_WINDOWS: { [V in (typeof HOST_VIEWS)[number]]: WindowKind } = {
  leader: "run",
  candidates: "race",
  spend: "money",
  heatmap: "rows",
  samples: "rows",
  optimizer: "nodes",
};
const OFFERED = [...new Set(Object.values(HOST_WINDOWS))];

// A run's open windows stacked in a host's page, under a chip for each it may show. `framed` where the host
// fixed the page's height; else the frame is as tall as this page.
export function Boxes({ framed }: { framed: boolean }) {
  const open = windowsOf(useDesk()).map((w) => w.kind);
  const press = (kind: WindowKind) => {
    if (!open.includes(kind)) openWindow(kind);
    // The last one stands: a page of no window reads as a broken one.
    else if (open.length > 1) closeWindow(kind);
  };
  return (
    <div className={cx("boxes", framed && "framed")}>
      <ChipGroup label="Windows">
        {OFFERED.map((kind) => <Chip key={kind} on={open.includes(kind)} onClick={() => press(kind)}>{WINDOWS[kind].title}</Chip>)}
      </ChipGroup>
      <Desk stacked />
    </div>
  );
}
