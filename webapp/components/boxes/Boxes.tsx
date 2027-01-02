import { useMemo, useState } from "react";
import { BOX_KINDS, drawBox, Pressed } from "@/components/shell/box-kinds";
import { BoxPage, Chip, ChipGroup, type DrawBox } from "@/components/ui";
import type { ShownRun } from "@/lib/api/types";
import { chartLeaf, FIRST_CHART, type BoxTree } from "@/lib/boxes";
import { cx } from "@/lib/cx";
import { useChosen } from "@/lib/state/workspace";

type HostView = ShownRun["views"][number];

// A host's chip closes a box, so no head does.
const draw: DrawBox = (box) => ({ ...drawBox(box), onClose: null });

// A run's boxes stacked in a host's page, under a chip for each it may draw, those of `views` open; what is pressed in one
// is read in their place. `framed` where the host fixed the page's height; else the frame is as tall as this page.
export function Boxes({ offered, views, framed }: { offered: readonly HostView[]; views: readonly HostView[]; framed: boolean }) {
  const [open, setOpen] = useState(views);
  const chosen = useChosen();
  const tree = useMemo<BoxTree>(() => {
    const [first, ...more] = open.map((kind) => (kind === "chart" ? chartLeaf(FIRST_CHART) : { kind, of: "", size: 1 }));
    return more.length === 0 ? first! : { dir: "column", tied: false, size: 1, kids: [first!, ...more] };
  }, [open]);
  const flip = (kind: HostView) => {
    const next = offered.filter((k) => (k === kind ? !open.includes(k) : open.includes(k)));
    // The last one stands: a page of no box reads as a broken one.
    if (next.length > 0) setOpen(next);
  };
  if (chosen)
    return (
      <div className={cx("boxes", "stacked", framed && "framed")}>
        <div className="view">
          <Pressed thing={chosen} />
        </div>
      </div>
    );
  return (
    <div className={cx("boxes", framed && "framed")}>
      <ChipGroup label="Boxes">
        {offered.map((kind) => (
          <Chip key={kind} on={open.includes(kind)} onClick={() => flip(kind)}>
            {BOX_KINDS[kind].label}
          </Chip>
        ))}
      </ChipGroup>
      <BoxPage tree={tree} draw={draw} order={offered} onMove={() => undefined} stacked />
    </div>
  );
}
