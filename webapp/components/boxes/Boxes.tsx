import { Views } from "@/components/shell/Views";
import { FAMILIES, openColumns } from "@/components/shell/families";
import { Chip, ChipGroup } from "@/components/ui";
import type { FamilyId } from "@/lib/address";
import { cx } from "@/lib/cx";
import { closeView, openView, useViews } from "@/lib/state/workspace";

// A run's open views stacked in a host's page, under a chip for each it may draw. `framed` where the
// host fixed the page's height; else the frame is as tall as this page.
export function Boxes({ offered, framed }: { offered: readonly FamilyId[]; framed: boolean }) {
  const open = openColumns(useViews()).map((v) => v.family);
  const press = (family: FamilyId) => {
    if (!open.includes(family)) openView(family);
    // The last one stands: a page of no view reads as a broken one.
    else if (open.length > 1) closeView(family);
  };
  return (
    <div className={cx("boxes", framed && "framed")}>
      <ChipGroup label="Views">
        {offered.map((family) => (
          <Chip key={family} on={open.includes(family)} onClick={() => press(family)}>
            {FAMILIES[family].label}
          </Chip>
        ))}
      </ChipGroup>
      <Views />
    </div>
  );
}
