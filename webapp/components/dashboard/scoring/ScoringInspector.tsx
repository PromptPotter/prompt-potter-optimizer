import { openView, useViewed } from "@/lib/state/workspace";
import type { SelectedCandidate } from "@/lib/types";
import { Button } from "@/components/ui";
import { SearchpointDocument } from "@/components/searchpoint/SearchpointDocument";

// The Candidates pane's detail: the picked candidate's Document, and a door to Leader.
export function ScoringInspector({ selected }: { selected: SelectedCandidate }) {
  const address = useViewed()?.address ?? null;
  return (
    <>
      {/* A door with no write: Leader already reads the pick beside its origin and the pins. */}
      <Button onClick={() => openView("leader")}>Read {selected.label} in Leader</Button>
      <SearchpointDocument
        at={address === null ? null : { address, round: selected.round, arm: selected.arm, label: selected.label }}
        beside={null}
      />
    </>
  );
}
