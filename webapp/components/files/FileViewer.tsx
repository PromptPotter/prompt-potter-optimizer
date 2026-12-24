import { useMemo } from "react";
import { renderMarkdownSafe } from "@/lib/markdown";
import { cycleFileRead } from "@/lib/api";
import type { FileContentResponse } from "@/lib/api/types";
import { useRead } from "@/lib/hooks/useRead";
import { ReadState } from "@/components/ui";

interface Props {
  // The cycle whose record the file is in.
  address: string;
  selected: { scope: string; path: string };
}

interface ViewerState {
  body: string;
  isMarkdown: boolean;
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

export function FileViewer({ address, selected }: Props) {
  const read = useRead(cycleFileRead(address, selected.scope, selected.path));

  // Pane's detail names the file; the read says its size and kind.
  return (
    <div className="viewer-pane">
      <ReadState read={read} subject="this file" className="viewer-body">
        {(f) => (
          <>
            <p className="viewer-meta">
              {f.size} B • {f.content_type}
            </p>
            <FileBody file={f} />
          </>
        )}
      </ReadState>
    </div>
  );
}

function FileBody({ file }: { file: FileContentResponse }) {
  const shown = useMemo(() => viewerState(file), [file]);
  return shown.isMarkdown ? (
    <div className="viewer-body markdown" dangerouslySetInnerHTML={{ __html: shown.body }} />
  ) : (
    <div className="viewer-body">{shown.body}</div>
  );
}
