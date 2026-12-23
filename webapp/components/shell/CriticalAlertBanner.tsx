import { FailureLine, Said } from "@/components/ui";
import { BACKEND_REACHABILITY_INFO, TONES, type Said as SaidRow } from "@/lib/api/types";
import { healthRead, meRead } from "@/lib/api";
import { commands } from "@/lib/api/commands";
import { cx } from "@/lib/cx";
import { useCommand } from "@/lib/hooks/useCommand";
import { useBackend } from "@/lib/hooks/useConnector";
import { failureOf, readyData, useRead } from "@/lib/hooks/useRead";
import { connectionSaid, useViewedDashboard } from "@/lib/state/poll";
import { useActivePointer, useRegistry } from "@/lib/hooks/useRegistry";
import { useChosen, useGoneAddress, useViewed } from "@/lib/state/workspace";
import { encodeCyclePath } from "@/lib/ids";

// The pinned line: the connection's own row, else the loudest of the run's served `said`, its
// backend probe's, the page's own build and a security release. A connection row is the one said row the client makes.
export function CriticalAlertBanner() {
  const { read, dash } = useViewedDashboard();
  const viewed = useViewed();
  const chosen = useChosen();
  const goneAddress = useGoneAddress();
  const viewedPath = viewed?.path ?? null;
  const cycleId = viewed?.root.cycleId ?? null;
  const registryFailure = failureOf(useRegistry().read);
  const pointerFailure = failureOf(useActivePointer().read);
  const pause = useCommand<"pause">("critical-alert", cycleId);
  const { health } = useBackend();
  const page = readyData(useRead(healthRead()))?.webapp ?? null;
  // Served to the host alone, who can upgrade the install; a newer release is the About tab's line.
  const release = readyData(useRead(meRead()))?.release ?? null;
  const security = release?.state === "security" ? release.said : null;

  // The workspace's verdict wins: the dashboard has already reset onto another address. With no
  // unit in view, the reads that list and point at runs are the connection.
  const connection = connectionSaid(
    cycleId ? failureOf(read) : (pointerFailure ?? registryFailure),
    goneAddress ? goneAddress.cause : !cycleId ? "listing" : chosen ? "chosen" : "followed",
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
      {said.key === "round_critical" && dash?.admission.offers === "pause" && viewedPath ? (
        <>
          <button
            type="button"
            className="critical-alert-stop"
            disabled={pause.pending !== null}
            onClick={() =>
              void pause.run("pause", () =>
                commands["pause"]({ address: encodeCyclePath(viewedPath) }),
              )
            }
            aria-label="Pause the campaign"
          >
            Pause
          </button>
          <FailureLine failure={pause.failure} className="critical-alert-failure" />
        </>
      ) : null}
    </div>
  );
}
