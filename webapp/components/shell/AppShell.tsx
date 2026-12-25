import type { CSSProperties } from "react";
import { useViews } from "@/lib/state/workspace";
import { SIDEBAR_WIDTH, setDevice, useDevice } from "@/lib/state/view-state";
import { cx } from "@/lib/cx";
import { VendorSprite } from "@/components/ui";
import { Sidebar } from "@/components/shell/sidebar/Sidebar";
import { EdgeResizer } from "@/components/shell/EdgeResizer";
import { JobsDock } from "@/components/shell/JobsDock";
import { IngestFlowProvider } from "@/lib/state/ingest-flow";
import { ThreadProvider } from "@/lib/state/chat-thread";
import { CriticalAlertBanner } from "@/components/shell/CriticalAlertBanner";
import { RemoteControl } from "@/components/shell/remote/RemoteControl";
import { RunMasthead } from "@/components/shell/masthead/RunMasthead";
import { DockedViews } from "@/components/shell/DockedViews";

export function AppShell() {
  return (
    <ThreadProvider>
      <IngestFlowProvider>
        <AppShellInner />
      </IngestFlowProvider>
    </ThreadProvider>
  );
}

function AppShellInner() {
  const views = useViews();
  const sidebarCollapsed = useDevice("sidebarCollapsed");
  // Applied inline only while expanded, so the collapsed rail's class rule still wins.
  const sidebarWidth = useDevice("sidebarWidth");

  return (
    <div
      className={cx(
        "shell",
        sidebarCollapsed && "sidebar-collapsed",
        views.at(-1)?.family === "campaigns" && "mobile-list",
      )}
      style={
        sidebarCollapsed
          ? undefined
          : ({ "--sidebar-width": `${sidebarWidth}px` } as CSSProperties)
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
        <DockedViews />
      </main>
      <RemoteControl />
      <VendorSprite />
    </div>
  );
}
