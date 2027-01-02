import { samePin } from "@/lib/address";
import type { HierarchyCampaign } from "@/lib/api/types";
import { pin, usePins } from "@/lib/state/workspace";

// A campaign-line pin holds the line's address, so it follows the line: the table reads its leader.
export function PinToggle({ campaign }: { campaign: HierarchyCampaign }) {
  const line = { address: campaign.address, samples: null };
  const on = usePins().some((p) => samePin(p, line));
  return (
    <button
      type="button"
      className="sidebar-tree-pin"
      aria-pressed={on}
      title={on ? "Pinned: its leader stands in the table — click to unpin" : "Pin this campaign's leader into the table"}
      aria-label={on ? "Unpin from the table" : "Pin into the table"}
      onClick={() => pin(line)}
    >
      {on ? "◧" : "▢"}
    </button>
  );
}
