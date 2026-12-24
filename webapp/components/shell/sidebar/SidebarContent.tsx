import { useMemo } from "react";
import { Empty, FailureLine, Loading, SignInPrompt, Term } from "@/components/ui";
import { useAuth } from "@/lib/state/auth";
import { failureOf, shownData } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { WinHead } from "@/components/desk/WinHead";
import { ForestRows } from "./ForestRows";
import { useDevice } from "@/lib/state/view-state";
import { clearListedFilter, datasetOf, isFiltered, listedUnder } from "./listed-filter";
import { SidebarFilterPopover } from "./SidebarFilterPopover";

export function SidebarContent() {
  const { status } = useAuth();
  const { read, entries, unreadable } = useRegistry();
  const filter = useDevice("listedFilter");
  const loaded = shownData(read) !== null;
  const failure = failureOf(read);

  const listed = useMemo(
    () => entries.filter((c) => listedUnder(filter.lifecycle, c)),
    [entries, filter.lifecycle],
  );
  const shown = useMemo(
    () => (filter.dataset == null ? listed : listed.filter((c) => datasetOf(c) === filter.dataset)),
    [listed, filter.dataset],
  );
  const datasetNames = useMemo(() => [...new Set(listed.map(datasetOf))].sort(), [listed]);

  return (
    <div className="sidebar-tree">
      <WinHead><SidebarFilterPopover datasetNames={datasetNames} /></WinHead>
      {isFiltered(filter) && (
        <div className="sidebar-tree-active-filter">
          <span className="sidebar-tree-active-filter-text">
            {filter.lifecycle === "archived" && <span>Archived</span>}
            {filter.dataset != null && <span>{filter.dataset}</span>}
          </span>
          <button
            type="button"
            className="sidebar-tree-active-filter-clear"
            onClick={clearListedFilter}
            title="Clear filters"
            aria-label="Clear filters"
          >
            ✕
          </button>
        </div>
      )}
      {status !== "authed" ? (
        status === "loading" ? (
          <Loading className="sidebar-tree-note">loading…</Loading>
        ) : (
          <SignInPrompt
            className="sidebar-tree-note"
            message="Sign in to see your runs."
          />
        )
      ) : (
        !loaded &&
        (failure !== null ? (
          <FailureLine failure={failure} className="sidebar-tree-note" />
        ) : (
          <Loading className="sidebar-tree-note">loading…</Loading>
        ))
      )}
      {loaded && shown.length === 0 && filter.lifecycle === "archived" && (
        <Empty className="sidebar-tree-note" title="Nothing archived">
          Archive a run from its <code>⋯</code> menu to put it out of the way; it comes back from here.
        </Empty>
      )}
      {loaded && shown.length === 0 && filter.lifecycle !== "archived" && entries.length > 0 && (
        <Empty className="sidebar-tree-note" title="No run here">
          {filter.dataset === null
            ? "Every run is archived or deleted. The filter above shows the archived ones."
            : `None on ${filter.dataset} is active. Clear the filter above to see the others.`}
        </Empty>
      )}
      {loaded && entries.length === 0 && filter.lifecycle !== "archived" && (
        <Empty className="sidebar-tree-note" title="No runs yet">
          Press <strong>New run</strong> above and bring the examples your prompt gets wrong.
        </Empty>
      )}
      {loaded && shown.length > 0 && (
        <div className="sidebar-tree-list">
          <ForestRows entries={shown} />
        </div>
      )}
      {/* Under no filter: an unread manifest's dataset and lifecycle are unknown. */}
      {loaded &&
        unreadable.map((u) => (
          <Term key={u.campaign_id} content={u.fault}>
            <FailureLine failure={{ message: "is unreadable" }} lead={u.campaign_id} className="sidebar-tree-note" />
          </Term>
        ))}
    </div>
  );
}
