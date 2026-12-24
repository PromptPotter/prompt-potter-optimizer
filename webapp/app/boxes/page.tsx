import type { ReactNode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "@modelcontextprotocol/ext-apps";
import "../styles/index.css";
import { RunOf } from "@/components/Thread";
import { Act, ErrorBoundary, Failure, Quiet, Say } from "@/components/ui";
import { failureKind, meRead } from "@/lib/api";
import { setDoor } from "@/lib/api/client";
import { operatorMessage } from "@/lib/api/errors";
import { answerOf, hostDoor } from "@/lib/api/host-door";
import { SERVED_CONTRACT, type ShownRun } from "@/lib/api/types";
import { failureOf } from "@/lib/hooks/useRead";
import { readResult } from "@/lib/read-cache";
import { AuthProvider, useAuth } from "@/lib/state/auth";
import { applyTheme } from "@/lib/theme";
import { listen, openThread, ref, type BoxRef } from "@/lib/thread";

// The page a host draws in its chat (`host_surface.py::HOST_PAGE`): one run's boxes, pinned by the address the
// tool answered: the app's thread with nothing round it. It is no `mount` page: a tab's mark and head would be
// loads the frame does not make.
function Run({ address, said, boxes }: { address: string; said: ShownRun["said"]; boxes: readonly BoxRef[] }) {
  const { status, refresh } = useAuth();
  if (status === "unauthed")
    return (
      <>
        <Failure failure={failureOf(readResult(meRead()))} />
        <Act label="Ask again" onPress={refresh} />
      </>
    );
  return (
    <>
      {said ? <Say said={said} /> : null}
      <RunOf subject={address} standing={boxes} bare />
    </>
  );
}

const app = new App({ name: "PromptPotter", version: SERVED_CONTRACT });
setDoor(hostDoor(app, document.documentElement));
listen();

const root = createRoot(document.getElementById("root")!);
const draw = (body: ReactNode) => root.render(<ErrorBoundary>{body}</ErrorBoundary>);
const hostMoved = () => applyTheme(app.getHostContext()?.theme ?? "light");
const refuse = (e: unknown) => draw(<Failure failure={{ message: operatorMessage(e, failureKind(e)) }} />);

// Every listener stands before `connect`: the host says the result once.
app.addEventListener("hostcontextchanged", hostMoved);
app.addEventListener("toolcancelled", ({ reason }) => draw(<Quiet>{reason ?? "The call was stopped."}</Quiet>));
app.addEventListener("toolresult", (result) => {
  let run: ShownRun;
  try {
    run = answerOf<ShownRun>("show-run", result);
  } catch (e) {
    return refuse(e);
  }
  const { address, said, views } = run;
  if (address === null) return draw(said ? <Say said={said} /> : <Quiet>There is no run to draw.</Quiet>);
  openThread(address, "replace");
  draw(
    <AuthProvider>
      <Run address={address} said={said} boxes={views.map((v) => ref(v))} />
    </AuthProvider>,
  );
});

draw(<Quiet>Waiting for the run</Quiet>);
app.connect().then(hostMoved, refuse);
