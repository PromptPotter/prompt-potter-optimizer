import { VendorSprite } from "@/components/ui";
import { Desk, PHONE } from "@/components/desk/Desk";
import { CriticalAlertBanner } from "@/components/shell/CriticalAlertBanner";
import { useMediaQuery } from "@/lib/hooks/useMediaQuery";
import { ThreadProvider } from "@/lib/state/chat-thread";
import { IngestFlowProvider } from "@/lib/state/ingest-flow";
import { useSolo } from "@/lib/state/workspace";
import { Bar, Strip } from "./Bar";

// One bar, the desk, and on a phone the strip of open windows at the thumb. A window taken out has neither.
export function App() {
  const solo = useSolo();
  const phone = useMediaQuery(PHONE);
  return (
    <ThreadProvider>
      <IngestFlowProvider>
        <div className="app">
          <a className="skip-link" href="#desk">Skip to the windows</a>
          {!solo && <Bar phone={phone} />}
          <CriticalAlertBanner />
          <main id="desk" className="app-desk" tabIndex={-1}><Desk /></main>
          {phone && !solo && <Strip />}
          <VendorSprite />
        </div>
      </IngestFlowProvider>
    </ThreadProvider>
  );
}
