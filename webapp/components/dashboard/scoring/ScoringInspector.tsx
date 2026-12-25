import { openView } from "@/lib/state/workspace";
import type { DocumentAt } from "@/lib/types";
import { Button } from "@/components/ui";
import { SearchpointDocument } from "@/components/searchpoint/SearchpointDocument";

// The Candidates pane's detail: the picked candidate's Document, and a door to Leader.
export function ScoringInspector({ at }: { at: DocumentAt }) {
  return (
    <>
      {/* A door with no write: Leader already reads the pick beside its origin and the pins. */}
      <Button onClick={() => openView("leader")}>Read {at.label} in Leader</Button>
      <SearchpointDocument at={at} beside={null} />
    </>
  );
}
