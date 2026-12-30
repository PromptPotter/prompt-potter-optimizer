import { useState } from "react";
import { ACCOUNT, commands, read } from "@/lib/api";
import { type AnswersDeletion } from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { useAccountFiles } from "@/lib/hooks/useAccountFiles";
import { useRead } from "@/lib/hooks/useRead";
import { fmtBytes } from "@/lib/format";
import { Button, FailureLine, ReadState, Select } from "@/components/ui";

export function DeleteAnswersControl() {
  const [dataset, setDataset] = useState("");
  const [report, setReport] = useState<AnswersDeletion | null>(null);
  const dry = useCommand<string>("answers-preview", ACCOUNT);
  const commit = useCommand<string>("answers-delete", ACCOUNT);
  const held = useRead(read("archive-datasets"));
  const maintains = useAccountFiles()("delete-answers");
  const busy = dry.pending !== null || commit.pending !== null;

  // A preview must not stand as consent for another dataset.
  function pick(next: string) {
    setDataset(next);
    setReport(null);
    dry.clear();
    commit.clear();
  }

  async function run(apply: boolean) {
    const r = await (apply ? commit : dry).run(dataset, () =>
      commands["delete-answers"]({ dataset, apply }),
    );
    // Each file swaps atomically but the pass does not, so a failed deletion voids its preview.
    if (r.ok) setReport(r.value);
    else if (apply) setReport(null);
  }

  return (
    <div>
      <ReadState read={held} subject="the archive's datasets">
        {({ labels }) => (
          <Select
            value={dataset}
            options={[
              { value: "", label: "Pick a dataset" },
              ...labels.map((l) => ({ value: l, label: l })),
            ]}
            onChange={pick}
            aria-label="Dataset whose answers to delete"
          />
        )}
      </ReadState>

      {!maintains && <p className="account-muted">Maintaining this archive is not yours.</p>}
      <div className="wsmaint-actions" hidden={!maintains}>
        <Button onClick={() => void run(false)} disabled={busy || dataset === ""}>
          {dry.pending !== null ? "Checking…" : "Preview"}
        </Button>
        <Button
          variant="danger"
          onClick={() => void run(true)}
          disabled={busy || report === null || report.applied || report.answers === 0}
        >
          Delete permanently
        </Button>
      </div>

      <FailureLine failure={commit.failure ?? dry.failure} />

      {report && (
        <dl className="wsmaint-report">
          <div>
            <dt>{report.applied ? "Freed" : "Would free"}</dt>
            <dd>{fmtBytes(report.bytes)}</dd>
          </div>
          <div>
            <dt>Files</dt>
            <dd>{report.files} touched</dd>
          </div>
          <div>
            <dt>Answers</dt>
            <dd>{report.answers}</dd>
          </div>
        </dl>
      )}

      {report?.answers === 0 && <p className="account-muted">Nothing to do.</p>}
    </div>
  );
}
