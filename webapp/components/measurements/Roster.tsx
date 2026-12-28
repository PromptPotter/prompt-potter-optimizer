import type { ReactNode } from "react";
import type { CellsResponse } from "@/lib/api/types";
import { Empty, ReadState } from "@/components/ui";
import { hasTag } from "@/lib/derivations";
import { useCells } from "@/lib/hooks/useCells";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewed } from "@/lib/state/workspace";

// The shared roster, its states said once: every surface over it draws only a roster that holds
// samples. A 404 says one answer for what is not there and what is another account's, and so does the line under it.
export function Roster({ children }: { children: (roster: CellsResponse) => ReactNode }) {
  const { datasetName, read } = useCells({});
  // An L4 outer campaign reads no roster of its own: that, not the idle read, is why none shows.
  if (hasTag(useEntry(useViewed()?.campaign ?? null), "self_optimization")) {
    return <Empty>This campaign optimizes the optimizer: its samples are its inner runs’, each read from its own row.</Empty>;
  }
  return (
    <ReadState
      read={read}
      subject={`this campaign’s samples${datasetName ? ` (${datasetName})` : ""}`}
      idle={<Empty>Open a campaign to see its samples.</Empty>}
      gone={<Empty>This campaign’s samples are not yours to read, or are gone.</Empty>}
      empty={(roster) => 
        roster.samples.length === 0 ? <Empty>No samples on this campaign’s dataset yet.</Empty> : null
      }
    >
      {children}
    </ReadState>
  );
}
