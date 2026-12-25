import { useCallback, useMemo, useState, type CSSProperties } from "react";
import { Detail, SideDock, type Layer } from "@/components/ui";
import { usePickedDetail } from "@/components/dashboard/scoring/ScoringInspector";
import { PHONE, useMediaQuery } from "@/lib/hooks/useMediaQuery";
import { PANEL_WIDTH, setDevice, useDevice } from "@/lib/state/view-state";
import { useViewed } from "@/lib/state/workspace";
import { EdgeResizer } from "./EdgeResizer";
import { Views } from "./Views";
import { ViewTabs } from "./ViewTabs";

// The newest layer, then the newest one opened in it, and so on down: a layer that stands anew keeps what it opened.
function topOf(layers: readonly Layer[]): string | null {
  const ids = new Set(layers.map((l) => l.id));
  let top = layers.findLast((l) => l.from === null || !ids.has(l.from));
  for (let over = top; over; over = layers.findLast((l) => l.from === top?.id)) top = over;
  return top?.id ?? null;
}

// The shell's views and the side panel beside them: one layer drawn at a time, over what it was opened on. The picked
// candidate is the shell's own layer, whichever views are open. A phone has no panel: a detail reads in its column.
export function DockedViews() {
  const phone = useMediaQuery(PHONE);
  const [at, setAt] = useState<HTMLElement | null>(null);
  const [layers, setLayers] = useState<readonly Layer[]>([]);
  const stand = useCallback((layer: Layer) => {
    setLayers((now) => [...now, layer]);
    return () => setLayers((now) => now.filter((l) => l !== layer));
  }, []);
  const dock = useMemo(() => ({ at, layers, drawn: topOf(layers), stand, from: null }), [at, layers, stand]);
  const width = useDevice("panelWidth");
  const picked = usePickedDetail();
  const viewed = useViewed();
  return (
    <SideDock value={phone ? undefined : dock}>
      {/* Only a run has presets: a check-in opens on its chat. */}
      {viewed !== null && <ViewTabs />}
      <div className="views-row">
        <Views />
        {!phone && (
          <aside
            ref={setAt}
            className="side-panel"
            hidden={layers.length === 0}
            aria-label="Opened beside the view"
            style={{ "--panel-width": `${width}px` } as CSSProperties}
          >
            <EdgeResizer
              side="right"
              label="Resize panel"
              width={width}
              setWidth={(w) => setDevice({ panelWidth: w })}
              min={PANEL_WIDTH.min}
              max={PANEL_WIDTH.max}
            />
            {picked && <Detail {...picked} />}
          </aside>
        )}
      </div>
    </SideDock>
  );
}
