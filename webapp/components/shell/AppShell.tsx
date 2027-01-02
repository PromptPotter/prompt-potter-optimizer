import type { CSSProperties } from "react";
import { useChosen, usePage } from "@/lib/state/workspace";
import { leftShare } from "@/lib/boxes";
import { useBoxes } from "@/lib/state/arrangement";
import { SIDEBAR_WIDTH, setDevice, useDevice } from "@/lib/state/view-state";
import { cx } from "@/lib/cx";
import { VendorSprite } from "@/components/ui";
import { Sidebar } from "@/components/shell/sidebar/Sidebar";
import { EdgeResizer } from "@/components/shell/EdgeResizer";
import { JobsDock } from "@/components/shell/JobsDock";
import { IngestFlowProvider } from "@/lib/state/ingest-flow";
import { CriticalAlertBanner } from "@/components/shell/CriticalAlertBanner";
import { RemoteControl } from "@/components/shell/remote/RemoteControl";
import { RunMasthead } from "@/components/shell/masthead/RunMasthead";
import { Pages, Panel } from "@/components/shell/Pages";

export function AppShell() {
  const page = usePage();
  const sidebarCollapsed = useDevice("sidebarCollapsed");
  // Applied inline only while expanded, so the collapsed rail's class rule still wins.
  const sidebarWidth = useDevice("sidebarWidth");
  const left = leftShare(useBoxes());
  const panelWidth = useDevice("panelWidth");
  const chosen = useChosen();
  const reads = chosen !== null && (page.id === "chat" || page.id === "campaign");

  return (
    <IngestFlowProvider>
    <div
      className={cx(
        "shell",
        sidebarCollapsed && "sidebar-collapsed",
        page.id === "campaigns" && "mobile-list",
        page.id === "campaign" && "has-columns",
      )}
      style={
        {
          ...(!sidebarCollapsed && { "--sidebar-width": `${sidebarWidth}px` }),
          ...(panelWidth !== null && { "--panel-width": `${panelWidth}px` }),
          "--left-share": left,
        } as CSSProperties
      }
    >
      <a className="skip-link" href="#main-content">
        Skip to content
      </a>
      <Sidebar />
      {!sidebarCollapsed && (
        <EdgeResizer
          side="left"
          label="Resize sidebar"
          width={sidebarWidth}
          setWidth={(w) => setDevice({ sidebarWidth: w })}
          min={SIDEBAR_WIDTH.min}
          max={SIDEBAR_WIDTH.max}
        />
      )}
      {/* A `.shell` child, not a sidebar one: the sidebar clips its overflow. */}
      <JobsDock />
      <main className="main" id="main-content" tabIndex={-1}>
        <RunMasthead />
        <CriticalAlertBanner />
        <Pages />
      </main>
      {reads && <Panel thing={chosen} />}
      <RemoteControl />
      <VendorSprite />
    </div>
    </IngestFlowProvider>
  );
}
