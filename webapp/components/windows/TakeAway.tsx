import { CopyButton, type CopyChoice } from "@/components/ui";
import { exportText, exportUrl } from "@/lib/api/reads";
import { EXPORT_TIER_INFO } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";

// Every form a run's result leaves in, in the server's words: a text to paste, or a file. None where no link can
// leave the page.
export function TakeAway({ address }: { address: string }) {
  const choices = wordRows(EXPORT_TIER_INFO).flatMap(([id, t]): CopyChoice[] => {
    if (t.pasted) return [{ key: id, label: t.label, data: () => exportText(address, id) }];
    const href = exportUrl(address, id);
    return href === null ? [] : [{ key: id, label: t.label, href }];
  });
  return choices.some((c) => c.href !== undefined) ? <CopyButton title="Take the result with you" choices={choices}>Take it with you</CopyButton> : null;
}
