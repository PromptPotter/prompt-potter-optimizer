import { useCallback, useMemo } from "react";
import { cx } from "@/lib/cx";
import { read } from "@/lib/api";
import type { FileEntry, FilesResponse } from "@/lib/api/types";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { failureOf, useRead } from "@/lib/hooks/useRead";
import { fmtAgo, fmtBytes } from "@/lib/format";
import { flipRow, setViewState, useViewState } from "@/lib/state/view-state";
import { useViewed } from "@/lib/state/workspace";
import { Empty, FailureLine, ReadState, Tree, TreeRow, Unasked, type TreeNode, type TreeRowAt } from "@/components/ui";

export type FilePick = Pick<FileEntry, "scope" | "path">;

// The Files pane's one picked file, kept under the viewed cycle, and its one writer.
export function useFilePick(): [FilePick | null, (f: FilePick | null) => void] {
  const subject = useViewed()?.address ?? null;
  return [useViewState(subject, "filePick"), (f) => setViewState(subject, { filePick: f })];
}

// A folder starts open; its flip is kept under the viewed cycle, as the pick is.
type FileNode = TreeNode<FileNode> & { label: string } & ({ kind: "dir" } | { kind: "file"; file: FileEntry });

// *entries* all lie under *under*, a scope and a folder's path. The served order, grouped: a folder's directories
// before its files is the tree's layout; a Map, since a record lists an integer-like name first.
function nodesUnder(entries: FileEntry[], under: string): FileNode[] {
  const dirs = new Map<string, FileEntry[]>();
  const files: FileNode[] = [];
  for (const file of entries) {
    const key = `${file.scope}:${file.path}`;
    const label = key.slice(under.length);
    const dir = label.slice(0, label.indexOf("/") + 1);
    if (dir === "") files.push({ kind: "file", label, file, key });
    else if (!dirs.get(dir)?.push(file)) dirs.set(dir, [file]);
  }
  const folders = [...dirs].map(([label, held]): FileNode => {
    const key = `${under}${label}`;
    return { kind: "dir", label, key, starts: "open", branch: nodesUnder(held, key) };
  });
  return [...folders, ...files];
}

// With no viewed cycle the pane says so: there is no listing, so no pick is offered.
export function FileTree() {
  const viewed = useViewed();
  const registryFailure = failureOf(useRegistry().read);
  const pointerFailure = failureOf(useRead(read("active-session")));
  const served = useRead(viewed?.root ? read("cycle-files", { address: viewed.root }) : null);
  const netFailure = pointerFailure ?? registryFailure;

  return (
    <ReadState
      read={served}
      subject="this cycle’s files"
      idle={
        netFailure !== null ? (
          <FailureLine failure={netFailure} />
        ) : (
          <Unasked>
            <Empty>No active campaign — pick one from the sidebar, or start one in a terminal.</Empty>
          </Unasked>
        )
      }
    >
      {(listing) => viewed && <FileScopes listing={listing} subject={viewed.address} />}
    </ReadState>
  );
}

// The cycle scope is named by the cycle the listing served: a fork's own, never "the root".
function FileScopes({ listing, subject }: { listing: FilesResponse; subject: string }) {
  const nodes = useMemo(() => {
    const scoped = (scope: FileEntry["scope"], label: string): FileNode[] => {
      const key = `${scope}:`;
      const branch = nodesUnder(listing.entries.filter((e) => e.scope === scope), key);
      return branch.length === 0 ? [] : [{ kind: "dir", label, key, starts: "open", branch }];
    };
    return [...scoped("cycle", `cycle ${listing.cycle_id}`), ...scoped("campaign", "campaign (telemetry)")];
  }, [listing]);
  const flip = useCallback((node: FileNode) => flipRow(subject, node.key), [subject]);
  return <Tree ariaLabel="Files" nodes={nodes} Row={FileRow} flipped={useViewState(subject, "flipped")} flip={flip} />;
}

function FileRow({ node, row }: { node: FileNode; row: TreeRowAt }) {
  if (node.kind === "file") return <FileLeafRow name={node.label} file={node.file} row={row} />;
  return (
    <TreeRow row={row} className="tree-dir">
      {node.label}
    </TreeRow>
  );
}

function FileLeafRow({ name, file, row }: { name: string; file: FileEntry; row: TreeRowAt }) {
  const [picked, pick] = useFilePick();
  const selected = picked?.scope === file.scope && picked.path === file.path;
  return (
    <TreeRow
      row={row}
      press={() => pick({ scope: file.scope, path: file.path })}
      current={selected}
      className={cx("tree-row", selected && "selected")}
    >
      <span className="tree-name">{name}</span>
      <span className="tree-note">
        {fmtBytes(file.size)} · {fmtAgo(file.mtime)}
      </span>
    </TreeRow>
  );
}
