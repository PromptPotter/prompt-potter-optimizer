import { useState } from "react";
import { commands } from "@/lib/api";
import type { CommandPayloads } from "@/lib/api/types";
import { asker } from "@/lib/asker";
import type { Thing } from "@/lib/boxes";
import { navigate } from "@/lib/state/workspace";
import { useCommand } from "./useCommand";
import { useFiles } from "./useFiles";

type Cut = CommandPayloads["open-fork-draft"];

// THE way into a fork cut *at* a candidate: its draft opens with the edit its *start* holds, and the view moves onto it,
// where Start is and *chosen* is read on. `open` is null where this reader files none.
export function useFork(at: Cut | null) {
  const address = at?.address ?? null;
  const opening = useCommand<"fork">("open-fork-draft", address);
  const files = useFiles(address)("open-fork-draft");
  // The box that asked says why itself.
  const [said, setSaid] = useState(false);
  const open = async (start: Cut["start"] = at?.start, chosen: Thing | null = null) => {
    // Whose box asks, heard before the send.
    const refused = asker();
    const opened = await opening.run("fork", () => commands["open-fork-draft"]({ ...at!, ...(start && { start }) }));
    if (opened.ok) navigate({ draftId: opened.value.draft_id }, { chosen });
    else if (opened.failure) setSaid(refused?.(opened.failure.message) === true);
  };
  return { open: files && at !== null ? open : null, pending: opening.pending !== null, failure: said ? null : opening.failure };
}
