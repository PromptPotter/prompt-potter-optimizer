import { openView, pickCandidate, usePick, useViewed } from "@/lib/state/workspace";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { candidateOn } from "@/lib/derivations";
import { Button, ReadState, type PaneDetail } from "@/components/ui";
import { SearchpointDocument } from "@/components/searchpoint/SearchpointDocument";

// The hash's pick, its Document and a door to Leader: the shell's own layer (`DockedViews`), or the Candidates pane's detail on a
// page with no side panel. It stands from the press, so what it opens over never waits for a read.
export function usePickedDetail(): PaneDetail | null {
  const address = useViewed()?.address ?? null;
  const pick = usePick();
  const { dash, read } = useViewedDashboard();
  if (pick === null || address === null) return null;
  const label = candidateOn(dash, pick)?.reading.arm.label;
  return {
    subject: pick,
    label: label ? `Scoring · ${label}` : "Scoring",
    onClose: () => pickCandidate(null),
    children: (
      <ReadState read={read} subject="this run’s dashboard">
        {() =>
          label && (
            <>
              {/* A door with no write: Leader already reads the pick beside its origin and the pins. */}
              <Button onClick={() => openView("leader")}>Read {label} in Leader</Button>
              <SearchpointDocument cycle={address} at={pick} label={label} beside={null} />
            </>
          )
        }
      </ReadState>
    ),
  };
}
