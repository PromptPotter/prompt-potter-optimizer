// What the run wrote down: its steps in order, what the backend warned of, its files, and what one can take away.

import { useMemo, useState } from "react";
import { exportText, exportUrl } from "@/lib/api";
import { cycleFileRead, filesRead } from "@/lib/api/reads";
import { EXPORT_TIER_INFO, type FileEntry } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { fmtAgo, fmtBytes, fmtDateTime, fmtDuration } from "@/lib/format";
import { useRead } from "@/lib/hooks/useRead";
import { renderMarkdownSafe } from "@/lib/markdown";
import { useTimeRay } from "@/lib/state/dashboard";
import { openDoc, setAt, useAt, useViewed } from "@/lib/state/workspace";
import { Button, Copy, Fold, ReadState, Rows, Segments } from "@/components/ui";
import type { Scene } from "@/components/picture/useScene";
import { Doc, Part } from "./parts";

export function LogDoc({ scene }: { scene: Scene }) {
  const ray = useTimeRay();
  const at = useAt();
  const warnings = scene.dash?.recent_backend_warnings ?? [];
  const steps = [...ray.steps].reverse();
  return (
    <Doc title="What happened, latest first" lead={<><p className="quiet">Press a moment and the picture stands as it stood then.</p><div className="acts"><Button onClick={() => openDoc("files")}>All files</Button></div></>}>
      <TakeAway address={scene.address} />
      {warnings.length > 0 && (
        <Fold title="What the backend warned of" glance={String(warnings.length)}>
          <Rows
            items={warnings.toReversed().map((w, i) => ({
              key: String(i),
              label: [w.kind.replaceAll("_", " "), w.status_code, w.error_class].filter(Boolean).join(" · "),
              value: <time dateTime={w.timestamp}>{fmtDateTime(w.timestamp)}</time>,
              note: `try ${w.attempt} of ${w.max_attempts}, ${w.final ? "the last" : `the next after ${w.wait_s_text}`}`,
              tone: w.final ? "danger" : undefined,
            }))}
          />
        </Fold>
      )}
      <Part title="Steps">
        {at !== null && <Button variant="plain" onClick={() => setAt(null)}>Back to where it stands now</Button>}
        <Rows
          empty="Nothing is written down yet."
          items={steps.map((s) => ({
            key: s.address,
            label: s.facts.activity.label,
            value: <time dateTime={s.facts.ts}>{fmtDateTime(s.facts.ts)}</time>,
            note: [s.facts.activity.value, s.facts.activity.sub, s.facts.gap_before_s > 60 ? `after ${fmtDuration(s.facts.gap_before_s)}` : null].filter(Boolean).join(" · ") || null,
            tone: s.facts.activity.tone,
            on: at === s.facts.offset,
            onPress: () => setAt(s.facts.offset),
          }))}
        />
        {ray.hasMore && <Button onClick={() => ray.loadOlder()}>Earlier steps</Button>}
      </Part>
    </Doc>
  );
}

// The run as one text or file: a tier that is pasted copies, the others save.
export function TakeAway({ address }: { address: string }) {
  return (
    <Fold title="Take it with you" glance="copy or save">
      <Rows
        items={wordRows(EXPORT_TIER_INFO).map(([tier, info]) => {
          const href = exportUrl(address, tier);
          return {
            key: tier,
            label: info.label,
            act: info.pasted || href === null ? <Copy data={() => exportText(address, tier)}>Copy</Copy> : <a className="btn" href={href} download>Save</a>,
          };
        })}
      />
    </Fold>
  );
}

const UNSHOWN = 2 * 1024 * 1024;

function FileText({ address, file }: { address: string; file: FileEntry }) {
  const read = useRead(cycleFileRead(address, file.scope, file.path));
  return (
    <ReadState read={read} subject={file.path}>
      {(f) => {
        if (f.content === null) return <p>{f.size > UNSHOWN ? `It is ${fmtBytes(f.size)}, too large to show here.` : "It holds no text to show."}</p>;
        return (
          <>
            <div className="acts"><Copy data={f.content}>Copy the file</Copy></div>
            {f.content_type === "markdown" ? <Markdown text={f.content} /> : <pre className="raw">{f.content}</pre>}
          </>
        );
      }}
    </ReadState>
  );
}

function Markdown({ text }: { text: string }) {
  const html = useMemo(() => renderMarkdownSafe(text), [text]);
  return <div className="md" dangerouslySetInnerHTML={{ __html: html }} />;
}

export function FilesDoc({ scene, path }: { scene: Scene; path: string | null }) {
  const root = useViewed()?.root ?? scene.address;
  const read = useRead(filesRead(root));
  const [scope, setScope] = useState<FileEntry["scope"]>("cycle");
  return (
    <ReadState read={read} subject="this run's files">
      {({ entries }) => {
        const file = path === null ? undefined : entries.find((e) => `${e.scope}/${e.path}` === path);
        if (file) {
          return (
            <Doc title={file.path.split("/").at(-1)} lead={<><p className="quiet mono">{file.path}</p><Button variant="plain" onClick={() => openDoc("files")}>All files</Button></>}>
              <FileText key={path} address={root} file={file} />
            </Doc>
          );
        }
        const own = entries.filter((e) => e.scope === scope);
        const both = new Set(entries.map((e) => e.scope)).size > 1;
        return (
          <Doc title="Everything on file" lead={<p className="quiet">The run as it lies on the server&apos;s disk, readable without this page.</p>}>
            <TakeAway address={scene.address} />
            {both && <Segments label="Whose files" value={scope} options={[{ value: "cycle", label: "This branch" }, { value: "campaign", label: "The whole run" }]} onChange={setScope} />}
            <Rows
              empty="No file yet."
              items={(both ? own : entries).map((e) => ({ key: `${e.scope}/${e.path}`, label: <span className="mono">{e.path}</span>, value: fmtBytes(e.size), note: fmtAgo(e.mtime), onPress: () => openDoc("files", `${e.scope}/${e.path}`) }))}
            />
          </Doc>
        );
      }}
    </ReadState>
  );
}
