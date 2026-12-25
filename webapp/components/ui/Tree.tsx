import { createContext, useContext, useMemo, type ComponentType, type ReactElement, type ReactNode } from "react";
import { cx } from "@/lib/cx";
import { flipRow, useFlippedUnder } from "@/lib/state/view-state";
import { ownPress } from "./press";
import { Rows, rowsItem, type RowAt } from "./Rows";
import s from "./Tree.module.css";

// One row of a served hierarchy. `branch` is what it opens to: rows in hand, or an element mounted
// only while the row is open (a read on expand).
export interface TreeNode<N> {
  key: string;
  kind: string;
  // Where its flip is kept (`view-state.ts::flipRow`).
  subject: string | null;
  branch?: readonly N[] | ReactElement;
  // A header is always open and has no twist. Unset starts closed.
  starts?: "open" | "closed" | "header";
}

// What the skin hands a row renderer for `TreeRow`.
export interface TreeRowAt {
  at: RowAt;
  level: number;
  // Undefined on a row with nothing to fold.
  open: boolean | undefined;
  flip: () => void;
}

type RowRenderer<N> = ComponentType<{ node: N; row: TreeRowAt }>;

const TreeScope = createContext<{ Row: RowRenderer<unknown>; level: number } | null>(null);

// The Tree skin of `Rows`: a hierarchy drawn as nested branches under one roving index, its row
// kinds the host's renderers, each drawing through `TreeRow`.
export function Tree<N extends TreeNode<N>>({
  ariaLabel,
  nodes,
  Row,
}: {
  ariaLabel: string;
  nodes: readonly N[];
  Row: RowRenderer<N>;
}) {
  const scope = useMemo(() => ({ Row: Row as unknown as RowRenderer<unknown>, level: 1 }), [Row]);
  return (
    <TreeScope.Provider value={scope}>
      <Level role="tree" nodes={nodes} ariaLabel={ariaLabel} />
    </TreeScope.Provider>
  );
}

// A branch whose rows arrived after its row opened: what a `branch` element draws once it has read.
export function TreeBranch<N extends TreeNode<N>>({ nodes }: { nodes: readonly N[] }) {
  return <Level role="group" nodes={nodes} />;
}

function Level<N extends TreeNode<N>>({
  role,
  nodes,
  ariaLabel,
}: {
  role: "tree" | "group";
  nodes: readonly N[];
  ariaLabel?: string;
}) {
  const scope = useContext(TreeScope);
  if (scope === null) throw new Error("a TreeBranch is drawn inside a Tree");
  const flipped = useFlippedUnder(nodes);
  const items = useMemo(
    () =>
      nodes.map((node) => {
        const folds = node.branch !== undefined && node.starts !== "header";
        const base = { key: node.key, depth: scope.level, kind: node.kind, node, shown: node.branch !== undefined };
        return folds ? { ...base, open: (node.starts === "open") !== flipped.has(node.key) } : base;
      }),
    [nodes, flipped, scope.level],
  );
  const deeper = useMemo(() => ({ Row: scope.Row, level: scope.level + 1 }), [scope]);
  const flip = (key: string) => {
    const node = nodes.find((n) => n.key === key);
    if (node) flipRow(node.subject, key);
  };
  return (
    <Rows
      items={items}
      role={role}
      ariaLabel={ariaLabel}
      className={role === "group" ? s.branch : s.tree}
      flip={flip}
      empty={null}
    >
      {(item, at) => {
        const open = "open" in item ? item.open : undefined;
        const { branch } = item.node;
        return (
          <div key={item.key} role="none" className={s.node}>
            <scope.Row node={item.node} row={{ at, level: scope.level, open, flip: () => flip(item.key) }} />
            {branch !== undefined && open !== false && (
              <TreeScope.Provider value={deeper}>
                {Array.isArray(branch) ? <TreeBranch nodes={branch as readonly N[]} /> : (branch as ReactElement)}
              </TreeScope.Provider>
            )}
          </div>
        );
      }}
    </Rows>
  );
}

// The one spelling of a tree row: the twist, then what the renderer draws. `press` is the row's own
// act, on a press of its frame and on Enter or Space; a row with none folds instead.
export function TreeRow({
  row,
  press,
  current,
  withheld,
  className,
  children,
}: {
  row: TreeRowAt;
  press?: (() => void) | undefined;
  // The row is the one its pane shows.
  current?: boolean | undefined;
  // The row's own act is withheld; one with a branch still folds. Never `aria-disabled`, which would say it of every
  // control the row holds.
  withheld?: boolean | undefined;
  className?: string | undefined;
  children: ReactNode;
}) {
  const act = press ?? (row.open === undefined ? undefined : row.flip);
  return (
    <div
      {...row.at}
      tabIndex={row.at.tabIndex}
      role="treeitem"
      aria-level={row.level}
      aria-expanded={row.open}
      aria-selected={current === true}
      data-withheld={withheld ? "" : undefined}
      className={cx(rowsItem, s.row, className)}
      onClick={(e) => {
        if (act && ownPress(e.currentTarget, e.target)) act();
      }}
      onKeyDown={(e) => {
        if (!act || e.target !== e.currentTarget || (e.key !== "Enter" && e.key !== " ")) return;
        e.preventDefault();
        act();
      }}
    >
      {row.open !== undefined && (
        <button
          type="button"
          // The row is the tab stop, and its arrows fold it.
          tabIndex={-1}
          className={s.twist}
          aria-label={row.open ? "Collapse" : "Expand"}
          aria-expanded={row.open}
          onClick={row.flip}
        >
          {row.open ? "▼" : "▶"}
        </button>
      )}
      {children}
    </div>
  );
}
