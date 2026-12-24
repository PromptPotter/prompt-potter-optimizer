// The same picture outside the app: across a room (`/stage/`), and in a chat that asked for a run (`/boxes/`).

import { Suspense } from "react";
import type { HOST_VIEWS } from "@/lib/api/types";
import type { DocKind } from "@/lib/address";
import { useActivePointer } from "@/lib/hooks/useRegistry";
import { LINEAGE_WARMING, useViewedLineage } from "@/lib/state/lineage";
import { closeDoc, openDoc, pickCandidate, setViewKeys, useAt, useOpenDoc } from "@/lib/state/workspace";
import { cx } from "@/lib/cx";
import { Loading, ReadState, Said, Segments, Unasked } from "@/components/ui";
import { Picture } from "@/components/picture/Picture";
import { useScene } from "@/components/picture/useScene";
import { Headline } from "./Headline";
import { DocOf } from "./Studio";

export type HostView = (typeof HOST_VIEWS)[number];

// What each view a host may ask for is called here: a place in the one picture.
export const HOST_DOCS: Record<HostView, DocKind> = { leader: "run", candidates: "run", heatmap: "run", samples: "rows", optimizer: "steps", spend: "bill" };
const DOC_SAID: { value: DocKind; label: string }[] = [
  { value: "run", label: "Result" },
  { value: "rows", label: "Examples" },
  { value: "steps", label: "Optimizer" },
  { value: "bill", label: "Money" },
];

// The run the server says to follow; its line says whose it is, or why there is none. It holds no control.
export function Across() {
  const { read } = useActivePointer();
  const scene = useScene();
  const { tree, treeRead } = useViewedLineage();
  return (
    <main className="across">
      <ReadState read={read} subject="the run to follow" idle={<Unasked />}>
        {(active) => (
          <>
            <Said said={active.said} />
            {active.address !== null && (
              <ReadState read={treeRead} subject="this run" idle={<Loading>Reading this run…</Loading>}>
                {() => (scene === null || tree === null ? <Loading>{LINEAGE_WARMING}</Loading> : <><Headline scene={scene} still /><div className="stage"><Picture key={scene.address} scene={scene} still={false} /></div></>)}
              </ReadState>
            )}
          </>
        )}
      </ReadState>
    </main>
  );
}

// `framed` where the host fixed the page's height; else the frame is as tall as this page.
export function Boxes({ framed }: { framed: boolean }) {
  const scene = useScene();
  const open = useOpenDoc();
  const at = useAt();
  if (scene === null) return <Loading />;
  const go = (kind: DocKind) => {
    if (kind !== "run") return openDoc(kind);
    if (scene.picked) pickCandidate(null);
    closeDoc();
    setViewKeys({ round: null });
  };
  return (
    <div className={cx("boxes", framed && "is-framed")}>
      <Headline scene={scene} still />
      <div className="stage"><Picture key={scene.address} scene={scene} still={at !== null} /></div>
      <nav className="docs-switch"><Segments label="About this run" value={open?.kind ?? (scene.round === null ? "run" : null)} options={DOC_SAID} onChange={go} /></nav>
      <Suspense fallback={<Loading />}><DocOf scene={scene} /></Suspense>
    </div>
  );
}
