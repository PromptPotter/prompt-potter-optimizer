import { useSyncExternalStore, type ReactNode } from "react";
import { Button, DepthProvider, Failure, Reading, Sheet } from "@/components/ui";
import { useAddress, go, type SheetAt } from "@/lib/nav";
import { cx } from "@/lib/cx";
import { RunProvider, useRun, useRunAt } from "@/lib/state/run";
import { AccountSheet } from "./Account";
import { ActsSheet } from "./Acts";
import { CompareSheet } from "./Compare";
import { FilesSheet, LogSheet, TakeSheet } from "./Files";
import { MoneySheet } from "./Money";
import { AnswerSheet, ExamplesSheet } from "./Rows";
import { RunPage } from "./Run";
import { NewSheet, RunsPage } from "./Runs";
import { DraftPage } from "./Setup";
import { PipelineSheet, StepSheet } from "./Steps";
import { VersionSheet } from "./Version";
import { VersionsSheet } from "./Versions";
import { WriteSheet } from "./Write";

const WIDE = ["(min-width:900px)", "(min-width:1280px)"].map((q) => window.matchMedia(q));
const onWide = (l: () => void) => {
  for (const m of WIDE) m.addEventListener("change", l);
  return () => {
    for (const m of WIDE) m.removeEventListener("change", l);
  };
};
/** How many sheets stand side by side. */
const useCols = () => useSyncExternalStore(onWide, () => 1 + WIDE.filter((m) => m.matches).length);

function RunSheet({ at: { id, key } }: { at: SheetAt }): ReactNode {
  switch (id) {
    case "version":
      return <VersionSheet at={key ?? ""} />;
    case "versions":
      return <VersionsSheet />;
    case "examples":
      return <ExamplesSheet version={key} />;
    case "answer":
      return <AnswerSheet answer={key ?? ""} />;
    case "step":
      return <StepSheet at={key ?? ""} />;
    case "pipeline":
      return <PipelineSheet version={key} />;
    case "money":
      return <MoneySheet />;
    case "compare":
      return <CompareSheet />;
    case "log":
      return <LogSheet />;
    case "files":
      return <FilesSheet file={key} />;
    case "take":
      return <TakeSheet />;
    case "acts":
      return <ActsSheet />;
    case "write":
      return <WriteSheet at={key ?? ""} />;
    case "new":
      return <NewSheet from={key} />;
    case "account":
      return <AccountSheet tab={key} />;
  }
}

function HomeSheet({ at: { id, key } }: { at: SheetAt }): ReactNode {
  if (id === "account") return <AccountSheet tab={key} />;
  if (id === "new") return <NewSheet from={key} />;
  return (
    <Sheet title="Not here">
      <p>This belongs to a run. Open one of your runs to see it.</p>
    </Sheet>
  );
}

/** The page and the sheets laid beside it: a phone shows the last, a wide screen the page and the last one or two.
 *  With nothing opened, *beside* stands where a wide screen has room. */
function Columns({ page, beside, sheet }: { page: ReactNode; beside: ReactNode; sheet: (at: SheetAt) => ReactNode }) {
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

function RunColumns() {
  const run = useRun();
  // Another run is another page: nothing typed or folded on this one follows there.
  return <Columns key={run.address} page={<RunPage />} beside={<VersionsSheet />} sheet={(at) => <RunSheet at={at} />} />;
}

function AtRun({ address }: { address: string }) {
  const { run, read } = useRunAt(address);
  if (run)
    return (
      <RunProvider run={run}>
        <RunColumns />
      </RunProvider>
    );
  return (
    <Columns
      page={
        <Sheet
          title="A run"
          back={
            <a className="icon" href="#/" aria-label="All runs">
              ←
            </a>
          }
        >
          <Reading read={read} what="the run">
            {() => (
              <Failure failure={{ message: "There is no run at this address." }}>
                <Button onClick={() => go(null)}>See your runs</Button>
              </Failure>
            )}
          </Reading>
        </Sheet>
      }
      beside={null}
      sheet={(at) => <HomeSheet at={at} />}
    />
  );
}

export function App() {
  const { subject } = useAddress();
  if (subject === null)
    return <Columns page={<RunsPage />} beside={<NewSheet from={null} />} sheet={(at) => <HomeSheet at={at} />} />;
  if ("draft" in subject) return <DraftPage key={subject.draft} id={subject.draft} columns={Columns} />;
  return <AtRun address={subject.run} />;
}
