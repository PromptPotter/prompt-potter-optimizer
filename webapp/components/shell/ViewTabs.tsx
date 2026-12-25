import { useContext } from "react";
import { Icon, SegmentedControl, SideDock } from "@/components/ui";
import { arrange, useViews } from "@/lib/state/workspace";
import { laidOut, PRESETS } from "./families";
import { preloadLazyPanes } from "./lazy-panes";

const SEGMENTS = PRESETS.map((p) => ({
  value: p.label,
  label: (
    <>
      <Icon size={16} viewBox="0 0 16 16" strokeWidth={1.3}>
        {p.glyph}
      </Icon>
      {p.label}
    </>
  ),
}));

// A preset presses only while the columns are exactly its families, whatever stands in the side panel.
export function ViewTabs() {
  const { columns } = laidOut(useViews(), useContext(SideDock) !== undefined);
  const lit = PRESETS.find(
    (p) => p.families.length === columns.length && columns.every((v) => p.families.includes(v.family)),
  );
  const show = (label: string) => {
    const preset = PRESETS.find((p) => p.label === label);
    if (preset) arrange(preset.families);
  };

  return (
    <nav
      className="view-tabs"
      aria-label="Campaign view"
      onPointerEnter={preloadLazyPanes}
      onFocus={preloadLazyPanes}
    >
      <SegmentedControl
        size="lg"
        options={SEGMENTS}
        value={lit?.label ?? null}
        onChange={show}
        ariaLabel="Campaign view"
      />
    </nav>
  );
}
