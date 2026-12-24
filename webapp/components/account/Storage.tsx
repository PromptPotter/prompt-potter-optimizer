// Where the disk went, and tidying the archive of measured answers.

import { useState } from "react";
import { ACCOUNT, archiveDatasetsRead, commands, workspaceStorageRead } from "@/lib/api";
import { ARCHIVE_MODE_INFO, LEAF_INFO, LIFECYCLE_STATUS_LABELS, type ArchiveMode, type ArchiveReport } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { fmtBytes } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useRead } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { Button, FailureLine, Fold, ReadState, Rows, Segments, Select } from "@/components/ui";

export function Storage() {
  const { byAddress } = useRegistry();
  return (
    <>
      <ReadState read={useRead(workspaceStorageRead())} subject="your storage">
        {(d) => (
          <section>
            <p className="big">{fmtBytes(d.total_bytes)}</p>
            <p>Taken by {d.campaigns.length} {d.campaigns.length === 1 ? "run" : "runs"}, the archive of measured answers and the rest. The largest come first.</p>
            {d.campaigns.map((c) => (
              <Fold key={c.campaign_id} title={`${byAddress.get(c.campaign_id)?.label ?? c.dataset_name}${c.lifecycle_status === "active" ? "" : `, ${LIFECYCLE_STATUS_LABELS[c.lifecycle_status]}`}`} glance={fmtBytes(c.on_disk.total)}>
                <p className="mono quiet">{c.campaign_id}</p>
                <Rows items={c.on_disk.leaves.map((s) => ({ key: s.leaf, label: LEAF_INFO[s.leaf].label, value: fmtBytes(s.bytes), note: LEAF_INFO[s.leaf].description }))} />
              </Fold>
            ))}
            <Rows
              items={[
                { key: "archive", label: "Archive of measured answers", value: fmtBytes(d.archive_home_bytes), note: d.archive_home_owner === "tenant" ? "Yours; it outlives a deleted run." : "Shared by every account here, outside your total." },
                { key: "other", label: "Everything else", value: fmtBytes(d.other_bytes) },
                // The host's alone: null on any other account's report, which cannot see them.
                ...(d.unowned_inner_trees ?? []).map((s) => ({ key: s.key, label: "An inner run nobody owns", value: fmtBytes(s.bytes), note: s.key })),
              ]}
            />
          </section>
        )}
      </ReadState>
      <Tidy />
    </>
  );
}

function Tidy() {
  const [mode, setMode] = useState<ArchiveMode>("compact");
  const [dataset, setDataset] = useState("");
  const [preview, setPreview] = useState<ArchiveReport | null>(null);
  const [done, setDone] = useState<ArchiveReport | null>(null);
  const dry = useCommand<ArchiveMode>("archive-preview", ACCOUNT);
  const commit = useCommand<ArchiveMode>("archive-apply", ACCOUNT);
  const maintains = useFiles("account")("compact-archive");
  const held = useRead(archiveDatasetsRead());
  const busy = dry.pending !== null || commit.pending !== null;
  const { irreversible, sentence } = ARCHIVE_MODE_INFO[mode];
  if (!maintains) return null;

  // A preview must not stand as consent for another mode or another dataset.
  const pick = (next: ArchiveMode, scope: string) => {
    setMode(next);
    setDataset(scope);
    setPreview(null);
    setDone(null);
    dry.clear();
    commit.clear();
  };
  const run = async (apply: boolean) => {
    const r = await (apply ? commit : dry).run(mode, () => commands["compact-archive"]({ mode, apply, ...(dataset === "" ? {} : { dataset }) }));
    // Each run swaps atomically but the batch does not, so a failed apply voids its preview.
    if (!r.ok) return apply ? setPreview(null) : undefined;
    setDone(apply ? r.value : null);
    setPreview(apply ? null : r.value);
  };
  const report = done ?? preview;
  const blocked = report !== null && report.archive_writers > 0;
  return (
    <section className="form">
      <h2>Tidy the archive</h2>
      <Segments label="What to do" value={mode} options={wordRows(ARCHIVE_MODE_INFO).map(([value, info]) => ({ value, label: info.label }))} onChange={(m) => pick(m, dataset)} />
      <p>{sentence}</p>
      <ReadState read={held} subject="the archive's datasets">
        {({ labels }) => <Select aria-label="Which dataset" value={dataset} options={[{ value: "", label: "Every dataset" }, ...labels.map((l) => ({ value: l, label: l }))]} onChange={(scope) => pick(mode, scope)} />}
      </ReadState>
      <div className="acts">
        <Button onClick={() => void run(false)} disabled={busy}>{dry.pending !== null ? "Checking…" : "See what it would do"}</Button>
        <Button variant={irreversible ? "danger" : "primary"} onClick={() => void run(true)} disabled={busy || preview === null || blocked || preview.files_touched === 0}>{irreversible ? "Delete permanently" : "Do it"}</Button>
      </div>
      <FailureLine failure={commit.failure ?? dry.failure} />
      {report?.notes.map((n) => <p key={n} className={blocked ? "said tone-warn" : "quiet"}>{n}</p>)}
      {/* Restore's `bytes_freed` is negative by construction: a cost, never a saving. */}
      {report && !blocked && <p>{report.files_touched === 0 ? "Nothing to do." : `${done ? (report.bytes_freed < 0 ? "Took" : "Freed") : report.bytes_freed < 0 ? "Would take" : "Would free"} ${fmtBytes(Math.abs(report.bytes_freed))}, ${report.files_touched} files and ${report.rows_moved} answers.`}</p>}
    </section>
  );
}
