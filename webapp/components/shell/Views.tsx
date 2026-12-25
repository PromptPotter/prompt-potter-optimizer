import { Activity, useContext, useEffect, useRef, useState, type RefObject } from "react";
import { PaneColumn, SideDock, SideLayer } from "@/components/ui";
import type { FamilyId, View } from "@/lib/address";
import { BusyPane } from "@/lib/state/busy";
import { closeView, useReveal, useViews } from "@/lib/state/workspace";
import { FAMILIES, laidOut } from "./families";

// The row scrolls, never `scrollIntoView`: that moves where Tab starts, past the skip link.
const show = (family: FamilyId) => {
  const v = document.getElementById(`view-${family}`);
  if (v?.parentElement) v.parentElement.scrollTo({ left: v.offsetLeft - v.parentElement.offsetLeft });
};

// The columns the row shows, by one observer that reveals what it sees: until it first answers, only
// *shown*, the column the workspace scrolled to, so no other column reads even at mount. Null where
// no observer exists, when every column shows. The row is the scroller; stacked in a page (`Boxes`), the
// reader's own screen is, and a column that leaves it holds the height it had, or the page would jump.
function useOnScreen(
  row: RefObject<HTMLDivElement | null>,
  columns: string,
  shown: string | undefined,
): ReadonlySet<string> | null {
  const [onScreen, setOnScreen] = useState<ReadonlySet<string> | null>(() =>
    typeof IntersectionObserver === "undefined" ? null : new Set(shown === undefined ? [] : [shown]),
  );
  useEffect(() => {
    const el = row.current;
    if (!el || typeof IntersectionObserver === "undefined") return;
    const root = el.closest(".boxes") ? null : el;
    const io = new IntersectionObserver(
      (entries) => {
        if (root === null)
          for (const { target, isIntersecting, boundingClientRect } of entries)
            if (!isIntersecting) (target as HTMLElement).style.setProperty("--held-h", `${boundingClientRect.height}px`);
        setOnScreen((prev) => {
          const next = new Set(prev);
          for (const { target, isIntersecting } of entries) {
            const { family } = (target as HTMLElement).dataset;
            if (family === undefined) continue;
            if (isIntersecting) next.add(family);
            else next.delete(family);
          }
          return next;
        });
      },
      { root },
    );
    for (const column of el.children) io.observe(column);
    return () => io.disconnect();
  }, [row, columns]);
  return onScreen;
}

// One view under its head, wherever it stands.
function ViewPane({ view, onClose }: { view: View; onClose: (() => void) | null }) {
  const { label, reading, body } = FAMILIES[view.family];
  return <PaneColumn value={{ title: label, reading, onClose }}>{body!(view)}</PaneColumn>;
}

// Every open view is a column its `Pane` heads, newest first; past one, each has its close. Beside a side panel some
// stand in that instead (`laidOut`). A column off screen keeps its state and reads nothing (`<Activity>`); swiped
// into, it re-asks what moved. One whose detail is in the panel stays drawn.
export function Views() {
  const reveal = useReveal();
  const dock = useContext(SideDock);
  const { columns: oldestFirst, docked } = laidOut(useViews(), dock !== undefined);
  const columns = oldestFirst.toReversed();
  const row = useRef<HTMLDivElement>(null);
  const onScreen = useOnScreen(
    row,
    columns.map((c) => c.family).join(" "),
    reveal?.family ?? columns[0]?.family,
  );
  // Snapping holds the column it was on, so each `open` brings its view into view.
  useEffect(() => void (reveal && show(reveal.family)), [reveal]);
  return (
    <div className="views" ref={row}>
      {columns.map((view) => {
        const { family } = view;
        const shows = onScreen === null || onScreen.has(family) || dock?.layers.some((l) => l.from === family);
        return (
          <BusyPane
            key={family}
            id={`view-${family}`}
            data-family={family}
            data-reading={FAMILIES[family].reading}
            data-off={shows ? undefined : ""}
            className="view"
          >
            <SideDock value={dock && { ...dock, from: family }}>
              <Activity mode={shows ? "visible" : "hidden"}>
                <ViewPane view={view} onClose={columns.length > 1 ? () => closeView(family) : null} />
              </Activity>
            </SideDock>
          </BusyPane>
        );
      })}
      {docked.map((view) => (
        <SideLayer key={view.family} subject={view} label={FAMILIES[view.family].label} onClose={() => closeView(view.family)}>
          <BusyPane className="side-view">
            <ViewPane view={view} onClose={() => closeView(view.family)} />
          </BusyPane>
        </SideLayer>
      ))}
    </div>
  );
}
