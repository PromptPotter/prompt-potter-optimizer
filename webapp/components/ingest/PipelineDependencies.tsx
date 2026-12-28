import { useRef, useState } from "react";
import type { DraftCampaignWire, DraftDependency } from "@/lib/api/types";
import { useIngest } from "@/lib/state/ingest-flow";
import { Select } from "@/components/ui";

// Soft: the answers already in the data are a runnable pool, so it never gates Start.
export function PipelineDependencies({ draft }: { draft: DraftCampaignWire }) {
  return draft.dependencies.map((dep) => (
    <DependencyRow key={`${dep.kind}:${dep.node}`} dep={dep} draft={draft} />
  ));
}

function DependencyRow({ dep, draft }: { dep: DraftDependency; draft: DraftCampaignWire }) {
  const { busy, uploadAnswerTerms, buildAnswerTermsFromColumn } = useIngest();
  const { headers, column_ground_truth: targetColumn } = draft.held;
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [column, setColumn] = useState(
    targetColumn !== null && headers.includes(targetColumn) ? targetColumn : (headers[0] ?? ""),
  );
  return (
    <fieldset>
      <legend>
        {dep.title} — {dep.fulfilled ? `✓ ${draft.answer_terms_size} targets` : "missing"}
      </legend>
      <p>{dep.hint}</p>
      {headers.length > 0 ? (
        <p>
          <Select
            value={column}
            disabled={busy}
            options={headers.map((h) => ({ value: h, label: h }))}
            onChange={setColumn}
            aria-label="Dataset column to build the library from"
          />{" "}
          <button type="button" disabled={busy || !column} onClick={() => buildAnswerTermsFromColumn(column)}>
            Build from this column
          </button>
        </p>
      ) : null}
      <input
        ref={inputRef}
        type="file"
        hidden
        accept=".txt,.csv,.tsv,.json,.jsonl,.ndjson,.xlsx"
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) uploadAnswerTerms(f);
          e.target.value = "";
        }}
      />
      <button type="button" disabled={busy} onClick={() => inputRef.current?.click()}>
        {dep.fulfilled ? "Replace with a file" : "or drop a file"}
      </button>
    </fieldset>
  );
}
