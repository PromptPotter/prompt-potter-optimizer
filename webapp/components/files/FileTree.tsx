import { useMemo } from "react";
import { cx } from "@/lib/cx";
import { filesRead } from "@/lib/api";
import type { FileEntry, FilesResponse } from "@/lib/api/types";
import { useActivePointer, useRegistry } from "@/lib/hooks/useRegistry";
import { failureOf, useRead } from "@/lib/hooks/useRead";
import { fmtAgo, fmtBytes } from "@/lib/format";
import { setViewState, useViewState } from "@/lib/state/view-state";
import { useViewed } from "@/lib/state/workspace";
import { Empty, FailureLine, ReadState, Tree, TreeRow, type TreeNode, type TreeRowAt } from "@/components/ui";

interface DirNode {
  dirs: Record<string, DirNode>;
  files: FileLeaf[];
}

interface FileLeaf {
  name: string;
  path: string;
  scope: string;
  size: number;
  mtime: string;
}

interface ScopedTree {
  cycle: DirNode;
  campaign: DirNode;
}

function makeNode(): DirNode {
  return { dirs: {}, files: [] };
}

function buildTree(entries: FileEntry[]): ScopedTree {
  const tree: ScopedTree = { cycle: makeNode(), campaign: makeNode() };
  for (const e of entries) {
    const scope = e.scope === "campaign" ? "campaign" : "cycle";
    const parts = e.path.split("/");
    const name = parts.pop();
    if (!name) continue;
    let cur = tree[scope];
    for (const seg of parts) {
      const child = cur.dirs[seg] ?? makeNode();
      cur.dirs[seg] = child;
      cur = child;
    }
    cur.files.push({ name, path: e.path, scope, size: e.size, mtime: e.mtime });
  }
  return tree;
}

export type FilePick = { scope: string; path: string };

// The Files pane's one picked file, kept under the viewed cycle, and its one writer.
export function useFilePick(): [FilePick | null, (f: FilePick | null) => void] {
  const subject = useViewed()?.address ?? null;
  return [useViewState(subject, "filePick"), (f) => setViewState(subject, { filePick: f })];
}

// A folder starts open; its flip is kept under the viewed cycle, as the pick is.
type FileNode = TreeNode<FileNode> & ({ kind: "dir"; label: string } | { kind: "file"; file: FileLeaf });

// The listing is served in the order the disk was walked, so the names are ordered here: a served
// order is the read's to give.
function dirNodes(node: DirNode, scope: string, under: string, subject: string): FileNode[] {
  const dirs = Object.entries(node.dirs).sort(([a], [b]) => a.localeCompare(b));
  const files = node.files.slice().sort((a, b) => a.name.localeCompare(b.name));
  return [
    ...dirs.map(([name, child]): FileNode => {
      const path = `${under}${name}/`;
      return { kind: "dir", label: `${name}/`, key: `${scope}:${path}`, subject, starts: "open", branch: dirNodes(child, scope, path, subject) };
    }),
    ...files.map((file): FileNode => ({ kind: "file", file, key: `${scope}:${file.path}`, subject })),
  ];
}

// With no viewed cycle the pane says so: there is no listing, so no pick is offered.
export function FileTree() {
  const viewed = useViewed();
  const registryFailure = failureOf(useRegistry().read);
  const pointerFailure = failureOf(useActivePointer().read);
  const read = useRead(viewed ? filesRead(viewed.root.campaignId, viewed.root.cycleId) : null);
  const netFailure = pointerFailure ?? registryFailure;

  return (
    <ReadState
      read={read}
      subject="this cycle’s files"
      idle={
        netFailure !== null ? (
          <FailureLine failure={netFailure} />
        ) : (
          <Empty>No active campaign — pick one from the sidebar, or start one in a terminal.</Empty>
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
    const tree = buildTree(listing.entries);
    const scopes: [string, string, DirNode][] = [
      ["cycle", `cycle ${listing.cycle_id}`, tree.cycle],
      ["campaign", "campaign (telemetry)", tree.campaign],
    ];
    return scopes.flatMap(([scope, label, node]): FileNode[] => {
      const branch = dirNodes(node, scope, "", subject);
      return branch.length === 0 ? [] : [{ kind: "dir", label, key: `${scope}:`, subject, starts: "open", branch }];
    });
  }, [listing, subject]);
  return <Tree ariaLabel="Files" nodes={nodes} Row={FileRow} />;
}

function FileRow({ node, row }: { node: FileNode; row: TreeRowAt }) {
  if (node.kind === "file") return <FileLeafRow file={node.file} row={row} />;
  return (
    <TreeRow row={row} className="tree-dir">
      {node.label}
    </TreeRow>
  );
}

function FileLeafRow({ file, row }: { file: FileLeaf; row: TreeRowAt }) {
  const [picked, pick] = useFilePick();
  const selected = picked?.scope === file.scope && picked.path === file.path;
  return (
    <TreeRow
      row={row}
      press={() => pick({ scope: file.scope, path: file.path })}
      current={selected}
      className={cx("tree-row", selected && "selected")}
    >
      <span className="tree-name">{file.name}</span>
      <span className="tree-note">
        {fmtBytes(file.size)} · {fmtAgo(file.mtime)}
      </span>
    </TreeRow>
  );
}
