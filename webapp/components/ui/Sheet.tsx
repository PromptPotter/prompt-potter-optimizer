import { createContext, useContext, useEffect, useRef, type MouseEvent, type ReactNode } from "react";
import { BusyPane } from "@/lib/state/busy";
import { addressNow, close, format, open, type SheetId } from "@/lib/nav";

// Which sheet of the stack a control stands on: what it opens is laid right after. -1 is the subject's own page.
const Depth = createContext(-1);
export const DepthProvider = Depth.Provider;
export const useDepth = (): number => useContext(Depth);

/** A press that lays a sheet beside this one, as a link: it can be copied and opened elsewhere. */
export function useOpen(): (id: SheetId, key?: string | null) => { href: string; onClick: (e: MouseEvent) => void } {
  const depth = useDepth();
  return (id, key = null) => {
    const here = addressNow();
    return {
      href: format({ ...here, sheets: [...here.sheets.slice(0, depth + 1), { id, key }] }),
      onClick: (e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        open(depth, id, key);
      },
    };
  };
}

interface Props {
  title: ReactNode;
  /** Said beside the title, small. */
  aside?: ReactNode;
  /** Stays in reach at the foot while the body scrolls. */
  foot?: ReactNode;
  /** The way out where it is not this sheet's own close: a page's. */
  back?: ReactNode;
  children: ReactNode;
}

/** The one frame. */
export function Sheet({ title, aside, foot, back, children }: Props) {
  const depth = useDepth();
  const top = useRef<HTMLHeadingElement>(null);
  // A sheet laid by a press takes the focus, so a keyboard and a screen reader go where the eye does.
  useEffect(() => {
    if (depth >= 0) top.current?.focus({ preventScroll: true });
  }, [depth]);
  return (
    <BusyPane className="sheet-in">
      <header className="sheet-head">
        {depth >= 0 ? (
          <button type="button" className="icon" aria-label="Back" onClick={() => close(depth)}>
            ←
          </button>
        ) : (
          back
        )}
        <h2 ref={top} tabIndex={-1} className="sheet-title">
          {title}
        </h2>
        {aside !== undefined && <div className="sheet-aside">{aside}</div>}
      </header>
      <div className="sheet-body">{children}</div>
      {foot !== undefined && <footer className="sheet-foot">{foot}</footer>}
    </BusyPane>
  );
}

/** A question the page cannot go on without. */
export function Dialog({
  title,
  children,
  foot,
  onClose,
}: {
  title: string;
  children: ReactNode;
  foot?: ReactNode;
  onClose?: () => void;
}) {
  const el = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = el.current;
    d?.showModal();
    return () => d?.close();
  }, []);
  return (
    <dialog
      ref={el}
      aria-label={title}
      onCancel={(e) => {
        e.preventDefault();
        onClose?.();
      }}
    >
      <h2>{title}</h2>
      {children}
      {foot !== undefined && <div className="acts">{foot}</div>}
    </dialog>
  );
}
