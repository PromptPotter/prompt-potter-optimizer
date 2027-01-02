import type { PipelineView, PipelineViewNode } from "@/lib/api/types";

// A way from a later column back to an earlier one, through the node it stands on where one is fired there.
interface FlowReturn {
  from: number;
  to: number;
  via: PipelineViewNode | null;
}

interface Flow {
  // Each column's nodes, top down; a null is a line that passes the column by.
  columns: (PipelineViewNode | null)[][];
  // Ahead of each column but the first, its lines: the row each leaves and the one it reaches.
  links: [number, number][][];
  returns: FlowReturn[];
}

// A step a reader follows; where a view runs rounds its code is part of one.
export const isStep = ({ id, step }: PipelineViewNode): boolean => step === id;

// The served flow (`domain/pipeline_parsing.py::derive_pipeline_view`) as columns: a node not *shown* leaves its
// lines joined, one a round only fires takes its way along.
export function flowOf(view: PipelineView, shown: (node: PipelineViewNode) => boolean): Flow {
  let edges = view.edges;
  for (const { id } of view.nodes.filter((n) => !shown(n))) {
    const out = edges.filter((e) => e.from === id);
    const through = edges
      .filter((e) => e.to === id && e.kind !== "alternative")
      .flatMap((a) => out.map((b) => ({ from: a.from, to: b.to, kind: a.kind === "forward" ? b.kind : a.kind })));
    edges = [...edges.filter((e) => e.from !== id && e.to !== id), ...through];
  }
  const fired = new Set(edges.filter((e) => e.kind === "alternative").map((e) => e.to));
  const flow = view.nodes.filter((n) => shown(n) && !fired.has(n.id)).sort((a, b) => a.rank - b.rank || a.tier - b.tier);
  const columns: Flow["columns"] = [...new Set(flow.map((n) => n.rank))].map((rank) => flow.filter((n) => n.rank === rank));
  const columnOf = (id: string) => columns.findIndex((column) => column.some((n) => n?.id === id));
  const rowOf = (id: string) => columns[columnOf(id)]!.findIndex((n) => n?.id === id);

  const links: Flow["links"] = columns.slice(1).map(() => []);
  for (const { from, to } of edges.filter((e) => e.kind === "forward")) {
    let row = rowOf(from);
    for (let c = columnOf(from) + 1; c <= columnOf(to); c += 1) {
      const next = c === columnOf(to) ? rowOf(to) : columns[c]!.push(null) - 1;
      links[c - 1]!.push([row, next]);
      row = next;
    }
  }
  const loops = edges.filter((e) => e.kind === "loop").map((e) => ({ from: columnOf(e.from), to: columnOf(e.to), via: null }));
  const beside = view.nodes.flatMap((via) => {
    const into = edges.find((e) => e.kind === "alternative" && e.to === via.id);
    const back = edges.find((e) => e.kind === "directive" && e.from === via.id);
    return into && back ? [{ from: columnOf(into.from), to: columnOf(back.to), via }] : [];
  });
  return { columns, links, returns: [...loops, ...beside] };
}

// A step's name: its id, less the word every step of a round leads with.
export function stepName(view: PipelineView, id: string): string {
  const [lead] = id.split("_", 1);
  const round = view.nodes.filter((n) => view.cycle.includes(n.id) && isStep(n));
  const shared = round.length > 1 && round.some((n) => n.id === id) && round.every((n) => n.id.startsWith(`${lead}_`));
  return shared ? id.slice(`${lead}_`.length) : id;
}
