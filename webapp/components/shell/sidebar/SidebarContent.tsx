import { useMemo } from "react";
import { Empty, FailureLine, Loading, SignInPrompt, Term } from "@/components/ui";
import { useAuth } from "@/lib/state/auth";
import { failureOf, shownData } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { ForestRows } from "./ForestRows";
import { ActButton } from "@/components/act/ActMenu";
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
      <div className="sidebar-tree-head">
        <span>Campaigns</span>
        <SidebarFilterPopover datasetNames={datasetNames} />
      </div>
      {isFiltered(filter) && (
        <div className="sidebar-tree-active-filter">
          <span className="sidebar-tree-active-filter-text">
            {filter.lifecycle === "archived" && <span>Archived</span>}
            {filter.dataset != null && <span>{filter.dataset}</span>}
          </span>
          <button
            type="button"
            className="quiet-btn sidebar-tree-active-filter-clear"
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
            message="Sign in to see your campaigns."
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
        <Empty className="sidebar-tree-note" title="No archived campaigns">
          Archive a campaign from its <code>⋯</code> menu to declutter the active list. Archives
          are reversible from this tab.
        </Empty>
      )}
      {loaded &&
        shown.length === 0 &&
        filter.lifecycle !== "archived" &&
        (filter.dataset !== null || entries.some((c) => listedUnder("archived", c)) ? (
          <Empty className="sidebar-tree-note" title="No active campaign here">
            {filter.dataset === null
              ? "Every campaign is archived. Pick Archived in the filter above to see them."
              : `None on ${filter.dataset} is active. Clear the filter above to see the others.`}
          </Empty>
        ) : (
          <Empty className="sidebar-tree-note" title="No campaigns yet">
            Hit <strong>+ New campaign</strong> above. Bring the data your pipeline gets wrong — the
            Potter reads it, sets up the first run, and starts improving.
          </Empty>
        ))}
      {loaded && shown.length > 0 && (
        <div className="sidebar-tree-list">
          <ForestRows entries={shown} />
        </div>
      )}
      {/* Under no filter: an unread manifest's dataset and lifecycle are unknown. */}
      {loaded &&
        unreadable.map((u) =>
          u.older ? (
            // A run set aside whole: its words and its act are all this release has of it.
            <div key={u.campaign_id} className="sidebar-tree-note note-empty">
              <Term content={u.fault}>
                <span>{u.campaign_id} older release</span>
              </Term>{" "}
              <ActButton
                act={u.acts[0]}
                subject={u.campaign_id}
                look={(press, text) => (
                  <button type="button" className="quiet-btn" aria-label={`${text} ${u.campaign_id}`} {...press}>
                    {text}
                  </button>
                )}
              />
            </div>
          ) : (
            <Term key={u.campaign_id} content={u.fault}>
              <FailureLine failure={{ message: "is unreadable" }} lead={u.campaign_id} className="sidebar-tree-note" />
            </Term>
          ),
        )}
    </div>
  );
}
