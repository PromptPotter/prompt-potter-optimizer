import type { ReactNode } from "react";
import { useRead } from "@/lib/hooks/useRead";
import { read } from "@/lib/api";
import { type WorkspaceStorageResponse, LEAF_INFO, LIFECYCLE_STATUS_LABELS } from "@/lib/api/types";
import { fmtBytes } from "@/lib/format";
import { cx } from "@/lib/cx";
import { Empty, ReadState, Term } from "@/components/ui";
import { AccountSection, Meter } from "./AccountSection";
import { DeleteAnswersControl } from "./DeleteAnswersControl";

export function AccountStorageTab() {
  const served = useRead(read("workspace-storage"));
  return (
    <ReadState read={served} subject="workspace storage">
      {(data) => <WorkspaceStorage data={data} />}
    </ReadState>
  );
}

function Line({ bytes, children }: { bytes: number; children: ReactNode }) {
  return (
    <span className="wstorage-item-head">
      <span className="wstorage-name">{children}</span>
      <span className="wstorage-bytes">{fmtBytes(bytes)}</span>
    </span>
  );
}

function WorkspaceStorage({ data }: { data: WorkspaceStorageResponse }) {
  // Served fattest first.
  const max = Math.max(1, data.campaigns[0]?.on_disk.total ?? 1);
  const n = data.campaigns.length;

  return (
    <>
      <AccountSection
        title="On disk"
        lede="Campaign trees, fattest first — open one for where its bytes went — then the archive and everything else. The parts sum to the total."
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
              <details className="fold wstorage-fold">
                <summary className="stack-4" title={c.campaign_id}>
                  <Line bytes={c.on_disk.total}>
                    {c.dataset_name}
                    {c.lifecycle_status !== "active" && (
                      <span className={cx("tag wstorage-tag", c.lifecycle_status)}>
                        {LIFECYCLE_STATUS_LABELS[c.lifecycle_status]}
                      </span>
                    )}
                  </Line>
                  <Meter share={Math.max(0.02, c.on_disk.total / max)} />
                </summary>
                {c.on_disk.leaves.map(({ leaf, bytes }) => (
                  <Line key={leaf} bytes={bytes}>
                    <Term content={LEAF_INFO[leaf].description}>{LEAF_INFO[leaf].label}</Term>
                  </Line>
                ))}
              </details>
            </li>
          ))}
          <li className="wstorage-aux">
            <Line bytes={data.archive_bytes}>
              Archive
              <span className="account-note"> — your measurements; survive a campaign delete</span>
            </Line>
          </li>
          <li>
            <Line bytes={data.other_bytes}>Other</Line>
          </li>
          {/* The host's alone: null on any other account's report, which cannot see them. */}
          {(data.unowned_inner_trees ?? []).map((s) => (
            <li key={s.key}>
              <Line bytes={s.bytes}>
                Unowned inner tree <code>{s.key}</code>
                <span className="account-note"> — kept, no account&rsquo;s: its name spells no owner</span>
              </Line>
            </li>
          ))}
        </ul>
      </AccountSection>
      <AccountSection
        title="Archive maintenance"
        lede="Deletes every answer one dataset measured. Preview first: it names the runs that lose answers, and nothing puts them back."
      >
        <DeleteAnswersControl />
      </AccountSection>
    </>
  );
}
