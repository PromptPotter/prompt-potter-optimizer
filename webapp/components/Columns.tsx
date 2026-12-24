import { useSyncExternalStore, type ReactNode } from "react";
import { DepthProvider } from "@/components/ui";
import { useAddress, type SheetAt } from "@/lib/nav";
import { cx } from "@/lib/cx";

const WIDE = ["(min-width:900px)", "(min-width:1280px)"].map((q) => window.matchMedia(q));
const onWide = (l: () => void) => {
  for (const m of WIDE) m.addEventListener("change", l);
  return () => {
    for (const m of WIDE) m.removeEventListener("change", l);
  };
};
/** How many sheets stand side by side. */
export const useCols = () => useSyncExternalStore(onWide, () => 1 + WIDE.filter((m) => m.matches).length);

/** The page and the sheets laid beside it: a phone shows the last, a wide screen the page and the last one or two.
 *  With nothing opened, *beside* stands where a wide screen has room. */
export function Columns({ page, beside, sheet }: { page: ReactNode; beside: ReactNode; sheet: (at: SheetAt) => ReactNode }) {
  const { sheets } = useAddress();
  const cols = useCols();
  const kept = cols === 3 && sheets.length === 1 && sheets[0]?.id !== "versions";
  const companion = cols > 1 && beside !== null && (sheets.length === 0 || kept);
  const from = cols === 1 ? sheets.length : Math.max(1, sheets.length + 2 - cols);
  return (
    <div className={cx("cols", cols === 3 && (sheets.length > 1 || kept) && "three")}>
      <main className={cx("col", cols === 1 && sheets.length > 0 && "hid")}>{page}</main>
      {companion && (
        <aside className="col" aria-label="Beside it">
          {beside}
        </aside>
      )}
      {sheets.map((at, i) => (
        <aside key={`${i}${at.id}`} className={cx("col over", i + 1 < from && "hid")}>
          <DepthProvider value={i}>{sheet(at)}</DepthProvider>
        </aside>
      ))}
    </div>
  );
}
