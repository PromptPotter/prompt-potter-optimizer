import type { ReactNode } from "react";
import { commands } from "@/lib/api";
import type { CommandPayloads } from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { navigate } from "@/lib/state/workspace";
import { FailureLine, HoverCard, usePress } from "@/components/ui";

// THE press of every fork a page offers: its draft opens, and the view moves onto it, where Start is.
export function ForkPress({
  ask,
  hint,
  children,
}: {
  ask: CommandPayloads["open-fork-draft"];
  hint: string;
  children: ReactNode;
}) {
  const opening = useCommand<"fork">("open-fork-draft", ask.address);
  const files = useFiles(ask.address)("open-fork-draft");
  const press = usePress(async () => {
    const opened = await opening.run("fork", () => commands["open-fork-draft"](ask));
    if (opened.ok) navigate({ draftId: opened.value.draft_id });
  });
  if (!files) return null;
  return (
    <>
      <HoverCard content={hint}>
        <button type="button" className="fork-button" disabled={opening.pending !== null} {...press}>
          {children}
        </button>
      </HoverCard>
      <FailureLine failure={opening.failure} lead="fork:" />
    </>
  );
}
