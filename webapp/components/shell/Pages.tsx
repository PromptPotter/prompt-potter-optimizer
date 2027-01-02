import { useEffect, type ReactNode } from "react";
import { StepsRing } from "@/components/pipeline/StepsRing";
import { BoxPage, Button, FailureLine, Icon, PaneColumn, SegmentedControl, Toolbar, ToolbarSpacer } from "@/components/ui";
import { standsFirst, WORD_KINDS, type Thing } from "@/lib/boxes";
import { PHONE, useMediaQuery } from "@/lib/hooks/useMediaQuery";
import { addChart, arrange, resetBoxes, useBoxes, useKeptBoxes } from "@/lib/state/arrangement";
import { BusyPane } from "@/lib/state/busy";
import { PANEL_WIDTH, setDevice, useDevice } from "@/lib/state/view-state";
import { letGo, openPage, press, useChosen, usePage, useViewed } from "@/lib/state/workspace";
import { BOX_KINDS, drawBox, Pressed } from "./box-kinds";
import { EdgeResizer } from "./EdgeResizer";
import { AccountView, ChatPane } from "./lazy-panes";

// The open page.
export function Pages() {
  const page = usePage();
  const campaign = page.id === "campaign";
  const viewed = useViewed();
  const phone = useMediaQuery(PHONE);
  return (
    <>
      {/* Only a run has two pages: a check-in opens on its chat. */}
      {(viewed !== null || campaign) && (
        <PageBar>
          {campaign && !phone && (
            <>
              <Words />
              <Button onClick={() => addChart()}>+ Chart</Button>
            </>
          )}
        </PageBar>
      )}
      <div className="page-row">
        {campaign ? (
          <CampaignPage phone={phone} />
        ) : page.id === "account" ? (
          <Column title="Account" onClose={() => openPage("chat")}>
            <AccountView tab={page.tab} pick={(tab) => openPage("account", tab)} />
          </Column>
        ) : (
          <Column title="Chat" onClose={null}>
            <ChatPane />
          </Column>
        )}
      </div>
    </>
  );
}

const KINDS = Object.keys(BOX_KINDS);
function CampaignPage({ phone }: { phone: boolean }) {
  const tree = useBoxes();
  return (
    <BoxPage
      tree={tree}
      draw={drawBox}
      order={KINDS}
      onMove={arrange}
      stacked={phone}
      still={standsFirst(tree)}
      foot={phone && <Toolbar><Words /></Toolbar>}
    />
  );
}

const PRESSED_ON = "a,button,input,select,textarea,summary,label";

// What is pressed on the page, over the whole right of the window; a press on the page beside it that is on nothing lets
// go of it.
export function Panel({ thing }: { thing: Thing }) {
  const width = useDevice("panelWidth");
  useEffect(() => {
    const onPress = ({ target }: MouseEvent) => {
      const beside = target instanceof Element && target.closest("main") !== null && target.closest(PRESSED_ON) === null;
      if (beside && !window.getSelection()?.toString()) letGo();
    };
    document.addEventListener("click", onPress);
    return () => document.removeEventListener("click", onPress);
  }, []);
  return (
    <aside className="side-panel" aria-label="What is read">
      <EdgeResizer side="right" label="Resize panel" width={width} setWidth={(w) => setDevice({ panelWidth: w })} min={PANEL_WIDTH.min} max={PANEL_WIDTH.max} />
      <BusyPane className="view">
        <Pressed thing={thing} />
      </BusyPane>
    </aside>
  );
}

// One page that fills its place, under its head.
function Column({ title, onClose, children }: { title: string; onClose: (() => void) | null; children: ReactNode }) {
  return (
    <BusyPane className="view">
      <PaneColumn value={{ title, reading: "document", onClose }}>{children}</PaneColumn>
    </BusyPane>
  );
}

// The optimizer, opened over the run's pipeline, then the readings of the whole run, each a word that opens it.
function Words() {
  const chosen = useChosen();
  const moved = !standsFirst(useBoxes());
  const unkept = useKeptBoxes();
  const optimizer = useDevice("optimizerOpen");
  return (
    <>
      <ToolbarSpacer />
      <FailureLine failure={unkept} lead="Your boxes are not kept:" />
      <button type="button" className="quiet-btn page-word" aria-pressed={optimizer} onClick={() => setDevice({ optimizerOpen: !optimizer })}>
        <StepsRing size={12} /> Optimizer
      </button>
      {WORD_KINDS.map((kind) => (
        <button key={kind} type="button" className="quiet-btn page-word" aria-pressed={chosen?.kind === kind} onClick={() => press({ kind, of: "" })}>
          {BOX_KINDS[kind].label}
        </button>
      ))}
      {moved && <Button onClick={resetBoxes}>Reset the boxes</Button>}
    </>
  );
}

const segment = (label: string, path: string) => (
  <>
    <Icon size={16} viewBox="0 0 16 16" strokeWidth={1.3}>
      <path d={path} />
    </Icon>
    {label}
  </>
);
const PAGES = [
  { value: "chat", label: segment("Chat", "M2 4.5A1.5 1.5 0 0 1 3.5 3h9A1.5 1.5 0 0 1 14 4.5v5A1.5 1.5 0 0 1 12.5 11H6l-3 2.5V11H3.5A1.5 1.5 0 0 1 2 9.5z") },
  { value: "campaign", label: segment("Campaign", "M2.5 13V6.5M6.5 13V3M10.5 13V8M14 13H2") },
] as const;

// The two pages of a run, and what the open one offers.
function PageBar({ children }: { children: ReactNode }) {
  const { id } = usePage();
  return (
    <nav className="view-tabs" aria-label="Pages">
      <SegmentedControl size="lg" options={PAGES} value={id === "chat" || id === "campaign" ? id : null} onChange={(to) => openPage(to)} ariaLabel="Pages" />
      {children}
    </nav>
  );
}
