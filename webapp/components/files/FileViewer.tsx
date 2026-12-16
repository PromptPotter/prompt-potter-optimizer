import { useMemo } from "react";
import { renderMarkdownSafe } from "@/lib/markdown";
import { cycleFileRead } from "@/lib/api";
import type { FileContentResponse } from "@/lib/api/types";
import { useRead } from "@/lib/hooks/useRead";
import type { CyclePath } from "@/lib/ids";
import { ReadState } from "@/components/ui";
import { RoundFileView } from "./RoundFileView";

interface Props {
  // The cycle whose record the file is in.
  path: CyclePath;
  selected: { scope: string; path: string };
}

interface ViewerState {
  body: string;
  isMarkdown: boolean;
}

const ROUND_FILE_RE = /^rounds\/round_(\d+)\.json$/;

function roundOfFile(selected: { scope: string; path: string }): number | null {
  const n = selected.scope === "cycle" ? ROUND_FILE_RE.exec(selected.path)?.[1] : undefined;
  return n === undefined ? null : Number(n);
}

function viewerState(r: FileContentResponse): ViewerState {
  if (r.content == null) {
    return {
      body:
        r.size > 2 * 1024 * 1024
          ? "(preview truncated — file > 2 MiB)"
          : "(preview unavailable — binary)",
      isMarkdown: false,
    };
  }
  if (r.content_type === "json") {
    let body = r.content;
    try {
      body = JSON.stringify(JSON.parse(r.content), null, 2);
    } catch {
      /* keep raw */
    }
    return { body, isMarkdown: false };
  }
  if (r.content_type === "markdown") {
    // `renderMarkdownSafe`, never `marked.parse`: tenant-supplied text reaches `dangerouslySetInnerHTML`.
    return { body: renderMarkdownSafe(r.content), isMarkdown: true };
  }
  return { body: r.content, isMarkdown: false };
}

export function FileViewer({ path, selected }: Props) {
  const read = useRead(cycleFileRead(path, selected.scope, selected.path));
  const round = roundOfFile(selected);

  // Pane's detail names the file; the read says its size and kind.
  return (
    <div className="viewer-pane">
      <ReadState read={read} subject="this file" className="viewer-body">
        {(f) => (
          <>
            <p className="viewer-meta">
              {f.size} B • {f.content_type}
            </p>
            <FileBody file={f} path={path} round={round} />
          </>
        )}
      </ReadState>
    </div>
  );
}

function FileBody({ file, path, round }: { file: FileContentResponse; path: CyclePath; round: number | null }) {
  const shown = useMemo(() => viewerState(file), [file]);
  if (round !== null) {
    return (
      <div className="viewer-body viewer-structured">
        <RoundFileView path={path} round={round} raw={shown.body} />
      </div>
    );
  }
  return shown.isMarkdown ? (
    <div className="viewer-body markdown" dangerouslySetInnerHTML={{ __html: shown.body }} />
  ) : (
    <div className="viewer-body">{shown.body}</div>
  );
}
