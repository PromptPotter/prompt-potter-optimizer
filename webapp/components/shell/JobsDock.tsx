import { useRegistry } from "@/lib/hooks/useRegistry";
import { useAuth } from "@/lib/state/auth";
import { navigate, openView, useViewed } from "@/lib/state/workspace";
import { cx } from "@/lib/cx";
import { fmtAgo } from "@/lib/format";
import { ACCOUNT_TAB_INFO, RUN_PHASE_INFO, type HierarchyCycle } from "@/lib/api/types";
import { read } from "@/lib/api/reads";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { Menu, MenuCheck, MenuItem } from "@/components/ui";
import { UnitMark, type UnitState } from "@/components/brand/UnitMark";

const SAID: Record<UnitState, string> = { idle: "Nothing runs", spending: "Runs, spending", waits: "Waits for you" };

// Whether money is being spent now, on the page and on its tab, and the door to each job that spends it.
export function JobsDock() {
  const { running, byAddress } = useRegistry();
  const viewedRoot = useViewed()?.root ?? null;
  const machine = readyData(useRead(read("machine-status")));
  const authed = useAuth().status === "authed";
  if (!authed) return null;

  // Served words only: the campaign the job belongs to, then which cycle of it — none for its root.
  const wordsOf = (c: HierarchyCycle): [string, string | null] => {
    const campaign = c.parent === null ? undefined : byAddress.get(c.parent);
    if (campaign?.entry_kind !== "campaign") return [c.label, null];
    return [campaign.label, campaign.facts.root === c.address ? null : c.label];
  };
  const openUsage = () => openView("account", "usage");
  const jobs = [
    ...running.map((c) => ({
      key: c.address,
      status: c.state.status,
      words: wordsOf(c),
      open: () => navigate({ cycle: c.address }),
    })),
    // A job holding a cycle is that cycle, listed above; one holding none has no run to open.
    ...(machine?.running ?? [])
      .filter((s) => s.mine && s.cycle === null)
      .map((s) => ({
        key: s.job_id,
        status: RUN_PHASE_INFO[s.stage],
        words: [s.what, fmtAgo(s.started_at)] as const,
        open: openUsage,
      })),
  ];
  const tones = jobs.map((j) => j.status.tone);
  const state = tones.includes("attention") ? "waits" : tones.includes("live") ? "spending" : "idle";
  const said = machine === null && jobs.length === 0 ? "Reading what runs" : SAID[state];

  return (
    <div className="jobs-dock">
      <Menu
        align="left"
        renderTrigger={({ open, toggle }) => (
          <button
            type="button"
            className="jobs-dock-btn"
            aria-label={`${said}. ${jobs.length} active job${jobs.length === 1 ? "" : "s"}. Open the list.`}
            aria-expanded={open}
            aria-haspopup="menu"
            title={said}
            onClick={toggle}
          >
            <UnitMark state={state} />
            {jobs.length > 1 && (
              <span className="jobs-dock-count" aria-hidden="true">
                {jobs.length}
              </span>
            )}
          </button>
        )}
      >
        {({ close }) => (
          <>
            {jobs.map(({ key, status, words: [name, sub], open }) => (
              <MenuCheck
                key={key}
                on={key === viewedRoot}
                onClick={() => {
                  open();
                  close();
                }}
              >
                <span className="jobs-dock-row">
                  <span className={cx("phase-chip", `tone-${status.tone}`)}>
                    <span className="phase-dot" aria-hidden="true" />
                    {status.label}
                  </span>
                  <span className="ellipsis">{name}</span>
                  {sub && <span className="jobs-dock-item-cycle">{sub}</span>}
                </span>
              </MenuCheck>
            ))}
            <MenuItem
              onClick={() => {
                openUsage();
                close();
              }}
            >
              {jobs.length === 0 ? `${said}. ` : ""}
              {ACCOUNT_TAB_INFO.usage.label}
            </MenuItem>
          </>
        )}
      </Menu>
    </div>
  );
}
