import type { ReactNode } from "react";
import { Button, Failure, Reading, Sheet } from "@/components/ui";
import { useAddress, go, type SheetAt } from "@/lib/nav";
import { RunProvider, useRun, useRunAt } from "@/lib/state/run";
import { AccountSheet } from "./Account";
import { ActsSheet } from "./Acts";
import { Columns } from "./Columns";
import { CompareSheet } from "./Compare";
import { FilesSheet, LogSheet, TakeSheet } from "./Files";
import { MoneySheet } from "./Money";
import { AnswerSheet, ExamplesSheet } from "./Rows";
import { RunPage } from "./Run";
import { Beside, HomeSheet, NewSheet, RunsPage } from "./Runs";
import { DraftPage } from "./Setup";
import { PipelineSheet, StepSheet } from "./Steps";
import { VersionSheet } from "./Version";
import { VersionsSheet } from "./Versions";
import { WriteSheet } from "./Write";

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
    return <Columns page={<RunsPage />} beside={<Beside />} sheet={(at) => <HomeSheet at={at} />} />;
  if ("draft" in subject) return <DraftPage key={subject.draft} id={subject.draft} />;
  return <AtRun address={subject.run} />;
}
