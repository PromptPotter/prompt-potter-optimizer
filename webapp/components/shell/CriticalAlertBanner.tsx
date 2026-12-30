import { FailureLine, Said } from "@/components/ui";
import { BACKEND_REACHABILITY_INFO, TONES, type Said as SaidRow } from "@/lib/api/types";
import { healthRead, read } from "@/lib/api";
import { cx } from "@/lib/cx";
import { useStream } from "@/lib/live-stream";
import { useBackend } from "@/lib/hooks/useConnector";
import { failureOf, readyData, useRead } from "@/lib/hooks/useRead";
import { connectionSaid, useViewedDashboard } from "@/lib/state/dashboard";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { useRunControl } from "@/lib/hooks/useRunControl";
import { useChosen, useGoneAddress, useViewed } from "@/lib/state/workspace";

// The pinned line: the connection's own row, else the loudest of the run's served `said`, its
// backend probe's, the page's own build and a security release. A connection row is the one said row the client makes.
export function CriticalAlertBanner() {
  const { read: dashRead, dash } = useViewedDashboard();
  const address = useViewed()?.address ?? null;
  const chosen = useChosen();
  const goneAddress = useGoneAddress();
  const registryFailure = failureOf(useRegistry().read);
  const pointerFailure = failureOf(useRead(read("active-session")));
  const run = useRunControl();
  const { health } = useBackend();
  const page = readyData(useRead(healthRead()))?.webapp ?? null;
  // Served to the host alone, who can upgrade the install; a newer release is the About tab's line.
  const release = readyData(useRead(read("me")))?.release ?? null;
  const security = release?.state === "security" ? release.said : null;

  // The workspace's verdict wins: the dashboard has already reset onto another address. With no
  // unit in view, the reads that list and point at runs are the connection.
  const connection = connectionSaid(
    address ? failureOf(dashRead) : (pointerFailure ?? registryFailure),
    goneAddress ? goneAddress.cause : !address ? "listing" : chosen ? "chosen" : "followed",
    useStream((s) => s.lost),
  );
  const backend: SaidRow | null =
    health === null || health.status === "live"
      ? null
      : { key: "backend", ...BACKEND_REACHABILITY_INFO[health.status], value: null, sub: null, detail: null };
  const said: SaidRow | null =
    connection ??
    ([dash?.said ?? null, backend, page, security]
      .filter((row) => row !== null)
      .sort((a, b) => TONES.indexOf(b.tone) - TONES.indexOf(a.tone))[0] ?? null);
  if (!said) return null;

  const danger = said.tone === "danger";
  return (
    <div
      className={cx("critical-alert", `tone-${said.tone}`)}
      role={danger ? "alert" : "status"}
      aria-live={danger ? "assertive" : "polite"}
      aria-atomic="true"
    >
      <Said tone={said.tone} label={said.label} value={said.value} sub={said.sub} detail={said.detail} />
      {said.key === "round_critical" && run?.running ? (
        <>
          <button
            type="button"
            className="critical-alert-stop"
            disabled={run.pending}
            onClick={run.toggle}
            aria-label="Pause the campaign"
          >
            Pause
          </button>
          <FailureLine failure={run.failure} className="critical-alert-failure" />
        </>
      ) : null}
    </div>
  );
}
