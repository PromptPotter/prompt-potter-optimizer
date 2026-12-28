import { useState } from "react";
import type { Candidate } from "@/lib/api/types";
import { Dialog, HoverCard } from "@/components/ui";
import { useFiles } from "@/lib/hooks/useFiles";
import { navigate } from "@/lib/state/workspace";
import { SteerForkPanel } from "./SteerForkPanel";

export function SteerForkAction({ cycle, candidate, label }: { cycle: string; candidate: Candidate; label: string }) {
  const [open, setOpen] = useState(false);
  const files = useFiles(cycle)("fork-cycle");

  if (!files) return null;

  return (
    <>
      <HoverCard content="Open this searchpoint in the control panel — review or edit its evolved prompt, node config, and run limits, then fork-continue optimizing from it. Edits are optional.">
        <button type="button" className="fork-button" onClick={() => setOpen(true)}>
          Steer &amp; fork
        </button>
      </HoverCard>
      {open && (
        <Dialog
          open
          title={`Steer & fork · ${label}`}
          onClose={() => setOpen(false)}
        >
          <SteerForkPanel
            address={cycle}
            candidate={candidate}
            // The press asked for this fork, so the view opens it.
            onDone={(fork) => {
              setOpen(false);
              navigate({ cycle: fork });
            }}
            onCancel={() => setOpen(false)}
          />
        </Dialog>
      )}
    </>
  );
}
