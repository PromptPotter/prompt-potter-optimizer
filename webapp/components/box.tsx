// The one frame. A box is a question, the one line that answers it, and what is under it when it is open.

import { createContext, useContext, useEffect, useRef, type ComponentType, type ReactNode } from "react";
import { cx } from "@/lib/cx";
import { closeBox, goTo, openBox, setBig, setFolded, setSmall, useFolded, useScreen, type BoxKind, type BoxRef } from "@/lib/thread";
import { ErrorBoundary, Icon, IconButton } from "./ui";

export interface BoxProps {
  // What the box is of: an arm, a node, a row; null where its kind is one.
  k: string | null;
}
export interface BoxDef {
  // The question it answers, as its reader would ask it.
  Ask: ComponentType<BoxProps>;
  // Its one result, in a sentence; `open` where its body stands under it.
  Line: ComponentType<BoxProps & { open?: boolean | undefined }>;
  Body: ComponentType<BoxProps>;
}
export const asks = (text: ReactNode): ComponentType<BoxProps> =>
  function Ask() {
    return <>{text}</>;
  };

const Here = createContext<string | null>(null);

// Opens a box from the one that is pressed in, which is where its reader comes back to.
export function useOpen(): (kind: BoxKind, key?: string | null) => void {
  const from = useContext(Here);
  return (kind, key = null) => openBox(kind, key, from);
}

// In the thread; beside it or over it, drawn large; or its line alone, while it is drawn there.
export type Where = "thread" | "beside" | "full" | "away";

export function Box({ def, box, id, where, folded, standing, wide }: { def: BoxDef; box: BoxRef; id: string; where: Where; folded: boolean; standing: boolean; wide: boolean }) {
  const own = useFolded(id);
  const from = useScreen().from[id];
  const open = where === "away" ? false : where !== "thread" || !(own ?? folded);
  const { Ask, Line, Body } = def;
  const head = useRef<HTMLButtonElement>(null);
  // Full screen takes the reader's focus with it.
  useEffect(() => {
    if (where === "full") head.current?.focus({ preventScroll: true });
  }, [where]);
  const press = () => {
    if (where === "thread") setFolded(id, open);
    else if (where === "away") setBig(null);
  };
  return (
    <section className={cx("box", open && "is-open", `is-${where}`)} data-box={where === "thread" || where === "away" ? id : undefined}>
      <header className="box-head">
        <h2>
          <button ref={head} type="button" className="box-line" aria-expanded={open} onClick={press}>
            <span className="ask">
              <Ask k={box.key} />
            </span>
            <span className="answer">
              <Line k={box.key} open={open} />
            </span>
          </button>
        </h2>
        <div className="box-acts">
          {where === "full" ? <IconButton icon="away" label="Back to the thread" onPress={setSmall} /> : null}
          {where === "beside" ? <IconButton icon="away" label="Put it back in the thread" onPress={() => setBig(null)} /> : null}
          {where === "thread" ? <IconButton icon={wide ? "beside" : "full"} label={wide ? "Beside the thread" : "Full screen"} onPress={() => setBig(id)} /> : null}
          {where === "thread" && !standing ? <IconButton icon="away" label="Take it off the thread" onPress={() => closeBox(id)} /> : null}
        </div>
      </header>
      {from && where === "thread" && open ? (
        <button type="button" className="box-from" onClick={() => goTo(from)}>
          <Icon name="up" /> Back up to where you asked
        </button>
      ) : null}
      {open ? (
        <div className="box-body">
          <Here.Provider value={id}>
            <ErrorBoundary what="This box">
              <Body k={box.key} />
            </ErrorBoundary>
          </Here.Provider>
        </div>
      ) : null}
    </section>
  );
}
