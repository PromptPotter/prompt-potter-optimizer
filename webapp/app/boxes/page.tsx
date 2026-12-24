import { type ReactNode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "@modelcontextprotocol/ext-apps";
import "../styles/index.css";
import { RunSheet } from "@/components/App";
import { Crash } from "@/components/Crash";
import { RunBox } from "@/components/Run";
import { Button, DepthProvider, Failure, Said } from "@/components/ui";
import { failureKind, meRead } from "@/lib/api";
import { setDoor } from "@/lib/api/client";
import { operatorMessage } from "@/lib/api/errors";
import { answerOf, hostDoor } from "@/lib/api/host-door";
import { SERVED_CONTRACT, type ShownRun } from "@/lib/api/types";
import { failureOf } from "@/lib/hooks/useRead";
import { go, useAddress, type SheetId } from "@/lib/nav";
import { readResult } from "@/lib/read-cache";
import { AuthProvider, useAuth } from "@/lib/state/auth";
import { RunProvider, useRunAt } from "@/lib/state/run";
import { applyTheme } from "@/lib/theme";

// The page a host draws in its chat (`host_surface.py::HOST_PAGE`): the run's page and its sheets, one at a time
// and to read only. It mounts itself: a tab's mark and head would be loads the frame does not make.
const SHEET_OF: Record<ShownRun["views"][number], SheetId | null> = {
  leader: null,
  candidates: "versions",
  heatmap: "examples",
  samples: "examples",
  spend: "money",
  optimizer: "pipeline",
};

function Run({ address }: { address: string }) {
  const { status, refresh } = useAuth();
  const { run, read } = useRunAt(address);
  const at = useAddress().sheets;
  const last = at.at(-1);
  if (status === "unauthed")
    return (
      <Failure failure={failureOf(readResult(meRead())) ?? { message: "This box is not signed in." }}>
        <Button onClick={refresh}>Ask again</Button>
      </Failure>
    );
  if (!run)
    return read.status === "loading" || read.status === "idle" ? (
      <p className="waiting">Reading the run…</p>
    ) : (
      <Failure failure={failureOf(read) ?? { message: "The run this box drew is gone. Ask for another in the chat." }} />
    );
  return (
    <RunProvider run={run}>
      {last ? (
        <DepthProvider key={`${at.length}${last.id}${last.key}`} value={at.length - 1}>
          <RunSheet at={last} />
        </DepthProvider>
      ) : (
        <RunBox />
      )}
    </RunProvider>
  );
}

const app = new App({ name: "PromptPotter", version: SERVED_CONTRACT });
setDoor(hostDoor(app, document.documentElement));

const root = createRoot(document.getElementById("root")!);
const draw = (body: ReactNode) => root.render(<Crash>{body}</Crash>);
const refuse = (e: unknown) => draw(<Failure failure={{ message: operatorMessage(e, failureKind(e)) }} />);
const lit = () => applyTheme(app.getHostContext()?.theme ?? "light");

// Every listener stands before `connect`: the host says the result once.
app.addEventListener("hostcontextchanged", lit);
app.addEventListener("toolcancelled", ({ reason }) => draw(<p className="waiting">{reason ?? "The call was stopped."}</p>));
app.addEventListener("toolresult", (result) => {
  let shown: ShownRun;
  try {
    shown = answerOf<ShownRun>("show-run", result);
  } catch (e) {
    return refuse(e);
  }
  const { address, said, views } = shown;
  if (address === null) return draw(said ? <Said {...said} /> : <p className="waiting">There is no run to draw.</p>);
  const first = views[0] === undefined ? null : SHEET_OF[views[0]];
  go({ run: address }, first === null ? [] : [{ id: first, key: null }]);
  draw(
    <AuthProvider>
      {said && <Said {...said} />}
      <Run address={address} />
    </AuthProvider>,
  );
});

draw(<p className="waiting">Waiting for the run…</p>);
app.connect().then(lit, refuse);
