import { samePin } from "@/lib/address";
import type { HierarchyCampaign } from "@/lib/api/types";
import { pin, usePins } from "@/lib/state/workspace";

// A campaign-line pin holds the line's address, so it follows the line: Leader reads its leader.
export function PinToggle({ campaign }: { campaign: HierarchyCampaign }) {
  const line = { address: campaign.address, lens: null, samples: null };
  const on = usePins().some((p) => samePin(p, line));
  return (
    <button
      type="button"
      className="sidebar-tree-pin"
      aria-pressed={on}
      title={on ? "Pinned: Leader reads its leader — click to unpin" : "Pin this campaign's leader beside Leader's"}
      aria-label={on ? "Unpin from Leader" : "Pin beside the leader"}
      onClick={() => pin(line)}
    >
      {on ? "◧" : "▢"}
    </button>
  );
}
