import { useState, type ReactNode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "@modelcontextprotocol/ext-apps";
import "../styles/index.css";
import { Boxes } from "@/components/boxes/Boxes";
import { Button, Empty, ErrorBoundary, FailureLine, Loading, Said } from "@/components/ui";
import { NO_KEYS, formatAddress } from "@/lib/address";
import { failureKind, read } from "@/lib/api";
import { setDoor } from "@/lib/api/client";
import { operatorMessage } from "@/lib/api/errors";
import { answerOf, hostDoor } from "@/lib/api/host-door";
import { HOST_VIEWS, SERVED_CONTRACT, type ShownRun } from "@/lib/api/types";
import { failureOf } from "@/lib/hooks/useRead";
import { readResult } from "@/lib/read-cache";
import { AuthProvider, useAuth } from "@/lib/state/auth";
import { WorkspaceListener, showHash, useChosen } from "@/lib/state/workspace";
import { applyTheme } from "@/lib/theme";

// The page a host draws in its chat (`host_surface.py::HOST_PAGE`): one run's views, pinned by the address the
// tool answered. It is no `mount` page: a tab's mark and head would be loads the frame does not make.
function Run({ said, framed }: { said: ShownRun["said"]; framed: boolean }) {
  const { status, refresh } = useAuth();
  const chosen = useChosen();
  const [drew, setDrew] = useState(false);
  if (chosen && !drew) setDrew(true);
  if (status === "unauthed") {
    return (
      <Empty>
        <FailureLine failure={failureOf(readResult(read("me")))} /> <Button onClick={refresh}>Ask again</Button>
      </Empty>
    );
  }
  // The workspace follows the newest run once the chosen one is gone; a box never becomes another run's.
  if (drew && !chosen) return <Empty>The run this box drew is gone. Ask for another in the chat.</Empty>;
  return (
    <>
      {said && <Said tone={said.tone} label={said.label} value={said.value} sub={said.sub} detail={said.detail} />}
      <Boxes offered={HOST_VIEWS} framed={framed} />
    </>
  );
}

const app = new App({ name: "PromptPotter", version: SERVED_CONTRACT });
setDoor(hostDoor(app, document.documentElement));

const root = createRoot(document.getElementById("root")!);
let body: (framed: boolean) => ReactNode = () => <Loading>Waiting for the run…</Loading>;

function draw(next = body): void {
  body = next;
  const mode = app.getHostContext()?.displayMode ?? "inline";
  root.render(<ErrorBoundary spared="campaign">{body(mode !== "inline")}</ErrorBoundary>);
}

function hostMoved(): void {
  applyTheme(app.getHostContext()?.theme ?? "light");
  draw();
}

function refuse(e: unknown): void {
  const message = operatorMessage(e, failureKind(e));
  draw(() => (
    <Empty>
      <FailureLine failure={{ message }} />
    </Empty>
  ));
}

// Every listener stands before `connect`: the host says the result once.
app.addEventListener("hostcontextchanged", hostMoved);
app.addEventListener("toolcancelled", ({ reason }) => draw(() => <Empty>{reason ?? "The call was stopped."}</Empty>));
app.addEventListener("toolresult", (result) => {
  let run: ShownRun;
  try {
    run = answerOf<ShownRun>("show-run", result);
  } catch (e) {
    return refuse(e);
  }
  const { address, said, views } = run;
  if (address === null) return draw(() => <Empty>{said ? <Said {...said} /> : "There is no run to draw."}</Empty>);
  // The oldest view opened first: `Views` draws the newest on top.
  const open = [...views].reverse().map((family) => ({ family, key: null }));
  showHash(formatAddress({ subject: { cycle: address }, views: open, keys: NO_KEYS, pins: [] }));
  draw((framed) => (
    <AuthProvider>
      <WorkspaceListener />
      <Run said={said} framed={framed} />
    </AuthProvider>
  ));
});

draw();
app.connect().then(hostMoved, refuse);
