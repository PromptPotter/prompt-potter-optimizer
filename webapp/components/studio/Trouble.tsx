// The one line that says something is wrong, over everything: the connection first, else the loudest served row.

import { commands, healthRead, meRead } from "@/lib/api";
import { BACKEND_REACHABILITY_INFO, STOP_REASON_INFO, TONES, type Said as SaidRow } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { useCommand } from "@/lib/hooks/useCommand";
import { useBackend } from "@/lib/hooks/useConnector";
import { failureOf, readyData, useRead } from "@/lib/hooks/useRead";
import { useActivePointer, useRegistry } from "@/lib/hooks/useRegistry";
import { connectionSaid, useViewedDashboard } from "@/lib/state/dashboard";
import { openDoc, useChosen, useGoneAddress, useViewed } from "@/lib/state/workspace";
import { Button, FailureLine, Said } from "@/components/ui";

export function Trouble() {
  const { read, dash } = useViewedDashboard();
  const address = useViewed()?.address ?? null;
  const chosen = useChosen();
  const gone = useGoneAddress();
  const registryFailure = failureOf(useRegistry().read);
  const pointerFailure = failureOf(useActivePointer().read);
  const pause = useCommand<"pause">("critical-alert", address);
  const { health } = useBackend();
  const page = readyData(useRead(healthRead()))?.webapp ?? null;
  // Served to the host alone, who can upgrade the install.
  const release = readyData(useRead(meRead()))?.release ?? null;

  // The workspace's verdict wins: the dashboard has already moved onto another address.
  const connection = connectionSaid(
    address ? failureOf(read) : (pointerFailure ?? registryFailure),
    gone ? gone.cause : !address ? "listing" : chosen ? "chosen" : "followed",
  );
  const backend: SaidRow | null =
    health === null || health.status === "live"
      ? null
      : { key: "backend", ...BACKEND_REACHABILITY_INFO[health.status], value: null, sub: null, detail: null };
  // How a run ended is its result, said where the result stands; only an ending that is a fault stands up here.
  const result = dash?.stop?.stop_reason != null && STOP_REASON_INFO[dash.stop.stop_reason].outcome === "success";
  const own = dash?.said && !result && (dash.said.tone === "danger" || dash.said.tone === "warn" || dash.said.tone === "attention") ? dash.said : null;
  const said =
    connection ??
    [own, backend, page, release?.state === "security" ? release.said : null]
      .filter((row) => row !== null)
      .sort((a, b) => TONES.indexOf(b.tone) - TONES.indexOf(a.tone))[0];
  if (!said) return null;
  const danger = said.tone === "danger";
  return (
    <div className={cx("trouble", danger && "is-danger")} role={danger ? "alert" : "status"} aria-atomic="true">
      <Said said={said} full />
      {said === backend && <Button variant="plain" onClick={() => openDoc("account", "usage")}>What runs on this machine</Button>}
      {said.key === "round_critical" && dash?.admission.offers === "pause" && address && (
        <Button disabled={pause.pending !== null} onClick={() => void pause.run("pause", () => commands["pause"]({ address }))}>Pause the run</Button>
      )}
      <FailureLine failure={pause.failure} />
    </div>
  );
}
