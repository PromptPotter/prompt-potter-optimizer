import { type DatasetIndexResponse, type UnstartedCampaign, START_BLOCK_WORDS } from "@/lib/api/types";
import { refusalText } from "@/lib/api";
import { fmtAgo, PLACEHOLDER } from "@/lib/format";
import type { ReadResult } from "@/lib/read-cache";
import { useIngest } from "@/lib/state/ingest-flow";
import { navigate } from "@/lib/state/workspace";
import { ActButton } from "@/components/act/ActMenu";
import { Button, ReadState, Term } from "@/components/ui";

export function DatasetPickList({
  drafts,
  datasets: datasetsRead,
}: {
  // The unstarted campaigns: each `address` is its draft id.
  drafts: readonly UnstartedCampaign[];
  // Its own read: the open check-ins list while it loads.
  datasets: ReadResult<DatasetIndexResponse>;
}) {
  const { busy, discarded, pickDataset } = useIngest();

  return (
    <div className="chat-msg ai ingest-picklist">
      {drafts.length > 0 ? (
        <div className="stack-6">
          <span className="ingest-picklist-head">Open check-ins</span>
          <ul className="ingest-picklist-items ingest-picklist-scroll">
            {drafts.map((d) => (
              <li key={d.address}>
                <button
                  type="button"
                  className="ingest-pick-btn"
                  disabled={busy}
                  aria-label={`${d.label}, edited ${fmtAgo(d.span.last_at)}`}
                  onClick={() => navigate({ draftId: d.address })}
                >
                  <span>{d.label}</span>
                  <span className="ingest-pick-meta">{fmtAgo(d.span.last_at)}</span>
                </button>
                <ActButton
                  act={d.acts[0]}
                  subject={d.address}
                  onRemoved={() => discarded(d.address)}
                  look={({ onClick, disabled }) => (
                    <Button
                      variant="ghost"
                      disabled={busy || disabled}
                      aria-label={`Discard the ${d.label} check-in edited ${fmtAgo(d.span.last_at)}`}
                      onClick={onClick}
                    >
                      Discard
                    </Button>
                  )}
                />
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      <ReadState read={datasetsRead} subject="your datasets">
        {({ datasets }) =>
          datasets.length > 0 ? (
            <div className="stack-6">
              <span className="ingest-picklist-head">Datasets</span>
              <ul className="ingest-picklist-items ingest-picklist-scroll">
                {datasets.map((d) => (
                  <li key={d.name}>
                    <button
                      type="button"
                      className="ingest-pick-btn"
                      disabled={busy || d.start_block !== null}
                      title="Make an origin with the check-in assistant"
                      onClick={() => pickDataset(d)}
                    >
                      <span>
                        {d.version === null ? d.name : `${d.name}, version ${d.version}`}
                        {d.title && ` — ${d.title}`}
                      </span>
                      {d.start_block === null ? (
                        <span className="ingest-pick-meta">{d.n_samples ?? PLACEHOLDER}</span>
                      ) : null}
                    </button>
                    {d.start_block === null ? null : (
                      <Term
                        className="ingest-pick-meta"
                        content={
                          <div className="ingest-pick-why">
                            <p>{START_BLOCK_WORDS[d.start_block]}</p>
                            <p>{refusalText(d.refusal)}</p>
                          </div>
                        }
                      >
                        cannot start
                      </Term>
                    )}
                    <ActButton
                      act={d.acts[0]}
                      subject={d.name}
                      look={({ onClick, disabled }, text) => (
                        <Button
                          variant="ghost"
                          disabled={busy || disabled}
                          aria-label={`${text} the dataset ${d.name}`}
                          onClick={onClick}
                        >
                          {text}
                        </Button>
                      )}
                    />
                  </li>
                ))}
              </ul>
            </div>
          ) : drafts.length === 0 ? (
            <p>
              Drop a table below to start — CSV or TSV in any separator or encoding, JSON, JSONL,
              or Excel (.xlsx). Any column names work. Drop the prompt you use today or a guide with it, and
              the check-in reads them too.
            </p>
          ) : null
        }
      </ReadState>
    </div>
  );
}
