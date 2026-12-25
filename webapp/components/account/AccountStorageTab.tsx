import { useRead } from "@/lib/hooks/useRead";
import { workspaceStorageRead } from "@/lib/api";
import { type WorkspaceStorageResponse, LIFECYCLE_STATUS_LABELS } from "@/lib/api/types";
import { cssPct, fmtBytes } from "@/lib/format";
import { cx } from "@/lib/cx";
import { Empty, ReadState } from "@/components/ui";
import { AccountSection } from "./AccountSection";
import { ArchiveCompactionControl } from "./ArchiveCompactionControl";
import { LeafSplit } from "./LeafSplit";

export function AccountStorageTab() {
  const read = useRead(workspaceStorageRead());
  return (
    <ReadState read={read} subject="workspace storage">
      {(data) => <WorkspaceStorage data={data} />}
    </ReadState>
  );
}

function WorkspaceStorage({ data }: { data: WorkspaceStorageResponse }) {
  const max = data.campaigns.reduce((m, c) => Math.max(m, c.on_disk.total), 0) || 1;
  const n = data.campaigns.length;

  return (
    <>
      <AccountSection
        title="On disk"
        lede="Campaign trees, fattest first — open one for where its bytes went — then the archive home, the saved working copies and everything else. The parts you own sum to the total."
        aside={
          <span className="account-figure">
            {fmtBytes(data.total_bytes)}
            <span className="account-figure-of">
              {" "}
              across {n} campaign{n === 1 ? "" : "s"}
            </span>
          </span>
        }
      >
        {n === 0 ? (
          <Empty title="No campaigns yet">
            Each campaign&rsquo;s tree lands here once one is started, so you can see which one
            the disk went to.
          </Empty>
        ) : null}
        <ul className="wstorage-list">
          {data.campaigns.map((c) => (
            <li key={c.campaign_id}>
              <details className="wstorage-fold">
                <summary className="wstorage-item">
                  <span className="wstorage-item-head">
                    <span className="wstorage-name" title={c.campaign_id}>
                      {c.dataset_name}
                      {c.lifecycle_status !== "active" && (
                        <span className={cx("wstorage-tag", c.lifecycle_status)}>
                          {LIFECYCLE_STATUS_LABELS[c.lifecycle_status]}
                        </span>
                      )}
                    </span>
                    <span className="wstorage-bytes">{fmtBytes(c.on_disk.total)}</span>
                  </span>
                  <span className="wstorage-bar" aria-hidden="true">
                    <span
                      className="wstorage-bar-fill"
                      style={{ width: cssPct(Math.max(0.02, c.on_disk.total / max)) }}
                    />
                  </span>
                </summary>
                <LeafSplit bytes={c.on_disk} />
              </details>
            </li>
          ))}
          <li className="wstorage-item wstorage-aux">
            <div className="wstorage-item-head">
              <span className="wstorage-name">
                Archive home
                <span className="account-note">
                  {" "}
                  — <code>{data.archive_home_id}</code>
                  {data.archive_home_owner === "tenant"
                    ? ": your measurements; survive a campaign delete"
                    : ": shared by every account on the install; outside your total"}
                </span>
              </span>
              <span className="wstorage-bytes">{fmtBytes(data.archive_home_bytes)}</span>
            </div>
          </li>
          <li className="wstorage-item wstorage-aux">
            <div className="wstorage-item-head">
              <span className="wstorage-name">
                Saved working copies
                <span className="account-note"> — a cache: can be deleted, and is rebuilt from your runs&rsquo; logs</span>
              </span>
              <span className="wstorage-bytes">{fmtBytes(data.working_copy_bytes)}</span>
            </div>
          </li>
          <li className="wstorage-item wstorage-aux">
            <div className="wstorage-item-head">
              <span className="wstorage-name">Other</span>
              <span className="wstorage-bytes">{fmtBytes(data.other_bytes)}</span>
            </div>
          </li>
          {/* The host's alone: null on any other account's report, which cannot see them. */}
          {(data.unowned_inner_trees ?? []).map((s) => (
            <li key={s.key} className="wstorage-item wstorage-aux">
              <div className="wstorage-item-head">
                <span className="wstorage-name">
                  Unowned inner tree <code>{s.key}</code>
                  <span className="account-note"> — kept, no account&rsquo;s: its name spells no owner</span>
                </span>
                <span className="wstorage-bytes">{fmtBytes(s.bytes)}</span>
              </div>
            </li>
          ))}
        </ul>
      </AccountSection>
      <AccountSection
        title="Archive maintenance"
        lede="Preview first: nothing is written until a dry run has shown what would move."
      >
        <ArchiveCompactionControl />
      </AccountSection>
    </>
  );
}
