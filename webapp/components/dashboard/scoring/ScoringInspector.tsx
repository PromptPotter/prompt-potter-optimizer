import { openView, pickCandidate, usePick, useViewed } from "@/lib/state/workspace";
import { useRound } from "@/lib/hooks/useRound";
import type { SelectedCandidate } from "@/lib/types";
import { Button, ReadState, type PaneDetail } from "@/components/ui";
import { SearchpointDocument } from "@/components/searchpoint/SearchpointDocument";

// The picked candidate opened: its Document, and a door to Leader.
function ScoringInspector({ address, selected }: { address: string; selected: SelectedCandidate }) {
  return (
    <>
      {/* A door with no write: Leader already reads the pick beside its origin and the pins. */}
      <Button onClick={() => openView("leader")}>Read {selected.label} in Leader</Button>
      <SearchpointDocument at={{ address, ...selected }} beside={null} />
    </>
  );
}

// The hash's pick, as its round serves it: the shell's own layer (`DockedViews`), or the Candidates pane's detail on a
// page with no side panel. It stands from the press, so what it opens over never waits for a read.
export function usePickedDetail(): PaneDetail | null {
  const address = useViewed()?.address ?? null;
  const pick = usePick();
  const round = useRound(pick ? address : null, pick?.round ?? null);
  if (pick === null || address === null) return null;
  const arm = round.reading(pick.arm)?.arm;
  return {
    subject: pick.address,
    label: arm ? `Scoring · ${arm.label}` : "Scoring",
    onClose: () => pickCandidate(null),
    children: (
      <ReadState read={round.read} subject={`round ${pick.round}`}>
        {() => arm && <ScoringInspector address={address} selected={{ round: arm.round, arm: arm.key, label: arm.label }} />}
      </ReadState>
    ),
  };
}
