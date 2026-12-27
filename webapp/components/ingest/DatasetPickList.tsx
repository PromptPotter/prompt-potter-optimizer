import { useState } from "react";
import { ACCOUNT, commands } from "@/lib/api";
import {
  type DatasetIndexEntry,
  type DatasetIndexResponse,
  type OriginEntry,
  type OriginListResponse,
  type UnstartedCampaign,
  START_BLOCK_WORDS,
} from "@/lib/api/types";
import { refusalText } from "@/lib/derivations";
import { fmtAgo, PLACEHOLDER } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import type { ReadResult } from "@/lib/read-cache";
import { Button, Dialog, FailureLine, ReadState } from "@/components/ui";

export function DatasetPickList({
  drafts,
  datasets: datasetsRead,
  origins: originsRead,
  onReopenDraft,
  onDiscarded,
  onOpenOrigin,
  onPick,
  busy,
}: {
  // The unstarted campaigns: each `address` is its draft id.
  drafts: readonly UnstartedCampaign[];
  // Their own reads: the open check-ins list while these load.
  datasets: ReadResult<DatasetIndexResponse>;
  origins: ReadResult<OriginListResponse>;
  onReopenDraft: (draftId: string) => void;
  onDiscarded: (draftId: string) => void;
  onOpenOrigin: (entry: OriginEntry) => void;
  onPick: (entry: DatasetIndexEntry) => void;
  busy: boolean;
}) {
  // Its spend stays banked to the account: a discard deletes the draft, never what it cost.
  const discard = useCommand<"discard">("checkin-picklist", ACCOUNT);
  const discardDraft = (draftId: string) =>
    void discard.run(
      "discard",
      () => commands["discard-draft"]({ draft_id: draftId }),
      () => onDiscarded(draftId),
    );
  const removal = useCommand<"delete">("dataset-delete", ACCOUNT);
  const [leaving, setLeaving] = useState<string | null>(null);
  const deleteDataset = (name: string) => {
    setLeaving(null);
    void removal.run("delete", () => commands["delete-dataset"]({ dataset_name: name }));
  };
  const originMeta = (o: OriginEntry): string => {
    const acc = o.origin_fitness_text == null ? "" : ` · ${o.origin_fitness_text}`;
    return `${o.n_campaigns} campaign${o.n_campaigns === 1 ? "" : "s"}${acc}`;
  };

  return (
    <div className="chat-msg ai ingest-picklist">
      {drafts.length > 0 ? (
        <div className="ingest-picklist-group">
          <span className="ingest-picklist-head">Open check-ins</span>
          <ul className="ingest-picklist-items ingest-picklist-scroll">
            {drafts.map((d) => (
              <li key={d.address}>
                <button
                  type="button"
                  className="ingest-pick-btn"
                  disabled={busy}
                  aria-label={`${d.label}, edited ${fmtAgo(d.span.last_at)}`}
                  onClick={() => onReopenDraft(d.address)}
                >
                  <span className="ingest-pick-name">{d.label}</span>
                  <span className="ingest-pick-meta">{fmtAgo(d.span.last_at)}</span>
                </button>
                <Button
                  variant="ghost"
                  disabled={busy || discard.pending !== null}
                  aria-label={`Discard the ${d.label} check-in edited ${fmtAgo(d.span.last_at)}`}
                  onClick={() => discardDraft(d.address)}
                >
                  Discard
                </Button>
              </li>
            ))}
          </ul>
          <FailureLine failure={discard.failure} />
        </div>
      ) : null}

      {/* Each read says its own state; the welcome needs both lists, so they nest. */}
      <ReadState read={originsRead} subject="your origins">
        {({ origins, unreadable }) => (
          <ReadState read={datasetsRead} subject="your datasets">
            {({ datasets }) =>
              [drafts, origins, unreadable, datasets].every((listed) => listed.length === 0) ? (
                <p>
                  Drop a table below to start — CSV or TSV in any separator or encoding, JSON, JSONL,
                  Excel or OpenDocument. Any column names work. Drop the prompt you use today or a guide with it, and
                  the check-in reads them too.
                </p>
              ) : (
                <>
      {origins.length > 0 ? (
        <div className="ingest-picklist-group">
          <span className="ingest-picklist-head">Origins</span>
          <ul className="ingest-picklist-items ingest-picklist-scroll">
            {origins.map((o) => (
              <li key={`${o.origin_id}:${o.dataset_name}`}>
                <button
                  type="button"
                  className="ingest-pick-btn"
                  disabled={busy}
                  title="Open this origin to review, then start"
                  onClick={() => onOpenOrigin(o)}
                >
                  <span className="ingest-pick-name">
                    {o.label ? `${o.dataset_name} — ${o.label}` : o.dataset_name}
                  </span>
                  <span className="ingest-pick-meta">{originMeta(o)}</span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      {unreadable.map((u) => (
        <FailureLine key={u.campaign_id} failure={{ message: "is unreadable" }} lead={u.campaign_id} />
      ))}

      {datasets.length > 0 ? (
        <div className="ingest-picklist-group">
          <Dialog
            open={leaving !== null}
            title={`Delete “${leaving ?? ""}”?`}
            onClose={() => setLeaving(null)}
            footer={
              <>
                <Button onClick={() => setLeaving(null)}>Cancel</Button>
                <Button variant="danger" onClick={() => leaving !== null && deleteDataset(leaving)}>
                  Delete
                </Button>
              </>
            }
          >
            <p>
              Its campaigns and their results stay, but none can go on until you add the same dataset under this name
              again.
            </p>
          </Dialog>
          <FailureLine failure={removal.failure} />
          <span className="ingest-picklist-head">Datasets</span>
          <ul className="ingest-picklist-items ingest-picklist-scroll">
            {datasets.map((d) => (
              <li key={d.name}>
                <button
                  type="button"
                  className="ingest-pick-btn"
                  disabled={busy || d.start_block !== null}
                  title="Make an origin with the check-in assistant"
                  onClick={() => onPick(d)}
                >
                  <span className="ingest-pick-name">
                    {d.title ? `${d.name} — ${d.title}` : d.name}
                  </span>
                  <span className="ingest-pick-meta">{d.n_samples ?? PLACEHOLDER}</span>
                </button>
                {d.tier === "yours" ? (
                  <Button
                    variant="ghost"
                    disabled={busy || removal.pending !== null}
                    aria-label={`Delete the dataset ${d.name}`}
                    onClick={() => setLeaving(d.name)}
                  >
                    Delete
                  </Button>
                ) : null}
                {d.start_block ? (
                  <p className="ingest-pick-why">
                    {d.summary ? `${d.summary} ` : ""}
                    {refusalText(d.refusal) ?? START_BLOCK_WORDS[d.start_block]}
                  </p>
                ) : null}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
                </>
              )
            }
          </ReadState>
        )}
      </ReadState>
    </div>
  );
}
