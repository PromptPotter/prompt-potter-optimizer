import type { ReactNode } from "react";
import type { CellsResponse } from "@/lib/api/types";
import { Empty, ReadState } from "@/components/ui";
import { hasTag } from "@/lib/derivations";
import { useCells } from "@/lib/hooks/useCells";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewed } from "@/lib/state/workspace";

// The shared roster, its states said once: every surface over it draws only a roster that holds
// samples. A 404 answers no cells yet, so a landed read with none is the roster's empty, never a wait.
export function Roster({ children }: { children: (roster: CellsResponse) => ReactNode }) {
  const { datasetName, read } = useCells({});
  // An L4 outer campaign reads no roster of its own: that, not the idle read, is why none shows.
  if (hasTag(useEntry(useViewed()?.leaf.campaignId ?? null), "self_optimization")) {
    return <Empty>This campaign optimizes the optimizer: its samples are its inner runs’, each read from its own row.</Empty>;
  }
  const none = <Empty>No samples on this campaign’s dataset yet.</Empty>;
  return (
    <ReadState
      read={read}
      subject={`this campaign’s samples${datasetName ? ` (${datasetName})` : ""}`}
      idle={<Empty>Open a campaign to see its samples.</Empty>}
      gone={none}
      empty={(roster) => (roster.samples.length === 0 ? none : null)}
    >
      {children}
    </ReadState>
  );
}
