import { Fragment, useMemo, type CSSProperties, type ReactNode } from "react";
import {
  MOVABLE_AGENT_LABELS,
  NODE_KIND_INFO,
  type NodeReach,
  type PipelineGraph,
  type PipelineView,
  type PipelineViewNode,
  type RoundStep,
} from "@/lib/api/types";
import { nodeOfKey, nodeThing, stepOf, type NodeScope } from "@/lib/address";
import type { ReadResult } from "@/lib/read-cache";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useScopeName } from "@/lib/hooks/useConnector";
import { PHONE, useMediaQuery } from "@/lib/hooks/useMediaQuery";
import { usePoint } from "@/lib/hooks/usePoint";
import { useSteps } from "@/lib/hooks/useSteps";
import { press as open, useChosen } from "@/lib/state/workspace";
import { flowOf, interiorNodes, isStep, nodeModel, stepName, stepsOf, stepStands } from "@/lib/derivations";
import { HoverCard, Icon, IconLock, ReadState, Term } from "@/components/ui";
import { cx } from "@/lib/cx";

const ATTACH_ICON = (
  <Icon size={28} viewBox="0 0 20 20" strokeWidth={1.4}>
    <polyline points="18 10 13 10 11.5 12.5 8.5 12.5 7 10 2 10" />
    <path d="M4.6 4.4 2 10v5a1.5 1.5 0 0 0 1.5 1.5h13a1.5 1.5 0 0 0 1.5-1.5v-5l-2.6-5.6a1.5 1.5 0 0 0-1.36-.9H5.96a1.5 1.5 0 0 0-1.36.9Z" />
  </Icon>
);

const ANSWER_ICON = (
  <Icon size={28} viewBox="0 0 20 20" strokeWidth={1.4}>
    <path d="M5 2h6l4 4v11a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1Z" />
    <path d="M11 2v5h4" />
    <path d="M6.5 12.5h6" />
    <path d="m10.5 10.5 2.5 2-2.5 2" />
  </Icon>
);

const LLM_ICON = (
  <Icon size={30} strokeWidth={1.6}>
    <path d="M12 2.5 6.5 18h11Z" fill="currentColor" fillOpacity="0.18" />
    <path d="M5 18c2.4 1.6 4.7 2 7 2s4.6-.4 7-2" />
    <path d="M5 18h14" />
    <path
      d="m13.6 8.4.55 1.55 1.55.55-1.55.55-.55 1.55-.55-1.55-1.55-.55 1.55-.55Z"
      fill="currentColor"
    />
    <circle cx="10.2" cy="13.2" r="0.7" fill="currentColor" />
  </Icon>
);

// The one drawing's two sizes, in px: a step's height, the room between two of a column, a line's length (`ring`: over
// steps on a way back, where there is room), its corner and its head, and the height of a way back.
const LARGE = { step: 50, row: 14, gap: 40, ring: 96, turn: 8, head: 9, back: 34 };
const SMALL = { step: 22, row: 6, gap: 24, ring: 24, turn: 5, head: 6, back: 24 };
type Size = typeof LARGE;
// How much taller than the pipeline it runs a step stands: its own line over it and the room around both, which a finger
// asks more of.
const HOLDS = { hand: 36, finger: 72 };

export interface PipelineLayer {
  // As served, at the viewed config. A node absent from its `reach` is UNKNOWN — never draw it as shut.
  pipeline: PipelineGraph | null;
  // The read that served it: an empty view under a pending read is in flight, never empty.
  read: ReadResult<unknown>;
  // A nested level's own (`NestedPipelineRef.dataset`); absent on the campaign's levels, which the masthead names.
  dataset?: string;
  connector: string | null;
  // Null on a nested dataset's: declared, run by no config, so nothing of it is picked, lit or modelled.
  scope: NodeScope | null;
  nestsNode: string | null;
}

interface PipelineFlowProps {
  layer: PipelineLayer;
  small?: boolean;
  // What goes in and what comes out stand at either side.
  ends?: boolean;
  // On the line its input comes in by.
  inspector?: ReactNode;
  // What its nesting step runs, drawn in that step.
  nest?: PipelineLayer;
  // What a press on a step does; absent, it opens.
  onStep?: (id: string) => void;
}

// A pipeline, drawn as its served view says: a fork's branches meet again, a loop returns beneath.
export function PipelineFlow(props: PipelineFlowProps) {
  const view = props.layer.pipeline?.view;
  return (
    <ReadState read={props.layer.read} subject="the pipeline" idle={<PipelineNone />}>
      {() => (view == null || interiorNodes(view).length === 0 ? <PipelineNone /> : <Drawing {...props} view={view} />)}
    </ReadState>
  );
}

// No node to draw: a read still out or failed is `ReadState`'s line, never a fabricated node, which a
// failed read would pass off as a real single-LLM pipeline.
function PipelineNone() {
  return (
    <div className="flow-card llm" aria-label="Pipeline none">
      <div className="head">
        <div className="ico">{LLM_ICON}</div>
        <div className="lbl">Pipeline</div>
      </div>
      <div className="val">
        <Term content="No dataset bound to this campaign.">none</Term>
      </div>
    </div>
  );
}

// How tall a pipeline is drawn small, over its ways back.
function smallHeight(view: PipelineView | null | undefined): number {
  if (!view) return SMALL.step;
  const { columns, returns } = flowOf(view, isStep);
  const rows = Math.max(1, ...columns.map((column) => column.length));
  return rows * (SMALL.step + SMALL.row) - SMALL.row + returns.length * SMALL.back;
}

function Drawing({ view, layer, small = false, ends = false, inspector, nest, onStep }: PipelineFlowProps & { view: PipelineView }) {
  const { scope } = layer;
  const { dash } = useViewedDashboard();
  const { round } = usePoint();
  const { columns, links, returns } = useMemo(
    () => flowOf(view, (n) => (n.kind === "io" ? ends : isStep(n))),
    [view, ends],
  );
  const size = small ? SMALL : nest ? { ...LARGE, gap: SMALL.gap } : LARGE;
  const gap = returns.some((r) => r.via) ? size.ring : size.gap;
  const rows = Math.max(...columns.map((column) => column.length));
  const sole = !small && returns.length === 0 && columns.flat().filter((n) => n?.kind !== "io").length === 1;
  const ran = scope === "optimizer" ? stepsOf(dash, round) : [];
  const drawn = { view, layer, ran, small, sole, onStep };
  const finger = useMediaQuery("(pointer: coarse)");
  const holds = nest ? smallHeight(nest.pipeline?.view) + HOLDS[finger ? "finger" : "hand"] : 0;
  const tallest = Math.max(rows * (size.step + size.row) - size.row, holds);

  return (
    <div className={cx("flow", small && "is-small", sole && "is-sole")}>
      {!sole && <FlowTag layer={layer} />}
      <div
        className="flow-grid"
        style={
          {
            gridTemplateColumns: columns.map(() => "auto").join(` minmax(${sole ? 18 : size.gap}px,${gap}px) `),
            "--step-h": `${size.step}px`,
            "--row-gap": `${size.row}px`,
            "--head": `${size.head}px`,
            "--turn": `${size.turn}px`,
            "--back-h": `${size.back}px`,
            // From the end of the tallest column up to a step that stands alone in its own.
            "--rise": `${(tallest - size.step) / 2}px`,
            "--holds-h": `${holds}px`,
          } as CSSProperties
        }
      >
        {columns.map((column, c) => (
          <Fragment key={c}>
            {c > 0 && (
              <div className="flow-gap" style={{ gridColumn: 2 * c }}>
                <Lines links={links[c - 1]!} from={columns[c - 1]!} to={column} rows={rows} gap={gap} size={size} />
                {c === 1 && inspector}
              </div>
            )}
            <div className="flow-column" style={{ gridColumn: 2 * c + 1 }}>
              {column.map((n, i) => {
                if (n === null) return <i key={i} className="flow-pass" />;
                if (n.kind === "io") return <End key={n.id} input={n.id === "input"} scope={scope} small={small} />;
                return <Step key={n.id} node={n} {...drawn} nest={n.id === layer.nestsNode ? nest : undefined} />;
              })}
            </div>
          </Fragment>
        ))}
        {returns.map(({ from, to, via }, i) => {
          const gridColumn = `${2 * to + 1} / ${2 * from + 2}`;
          return (
            <Fragment key={via?.id ?? i}>
              <i
                className={cx("flow-back", via && (ran.some((s) => s.node === via.id) ? "is-on" : "is-idle"))}
                style={{ gridColumn, gridRow: `2 / ${i + 3}` }}
              />
              <div className="flow-via" style={{ gridColumn, gridRow: i + 2 }}>
                {via ? <Step node={via} fired {...drawn} /> : !small && scope === "optimizer" && <span className="flow-word">next round</span>}
              </div>
            </Fragment>
          );
        })}
      </div>
    </div>
  );
}

// What goes in or comes out. The input IS the query in flight, when the run names one.
function End({ input, scope, small }: { input: boolean; scope: NodeScope | null; small: boolean }) {
  const { dash, isLive } = useViewedDashboard();
  if (small) return <span className="flow-word">{input ? "in" : "out"}</span>;
  const query = (scope !== null && isLive && dash?.current_query_payload) || "Query";
  const label = input ? "Input" : "Output";
  const value = input ? query : "Answer";
  return (
    <div className="flow-card flow-end" aria-label={`${label}: ${value}`}>
      <span className="ico">{input ? ATTACH_ICON : ANSWER_ICON}</span>
      <span className="text-col">
        <span className="lbl">{label}</span>
        <span className="val" title={value}>
          {value}
        </span>
      </span>
    </div>
  );
}

interface StepProps {
  node: PipelineViewNode;
  view: PipelineView;
  layer: PipelineLayer;
  // The steps of the round on show, in the optimizer's own drawing.
  ran: readonly RoundStep[];
  small: boolean;
  // The pipeline's one step is the whole card.
  sole: boolean;
  // It runs on the way back, in some rounds alone.
  fired?: boolean;
  nest?: PipelineLayer | undefined;
  onStep: ((id: string) => void) | undefined;
}

function Step({ node, view, layer, ran, small, sole, fired = false, nest, onStep }: StepProps) {
  const { pipeline, scope, nestsNode } = layer;
  const { dash } = useViewedDashboard();
  const point = usePoint();
  const chosen = useChosen();
  const selected = chosen?.kind === "node" ? nodeOfKey(chosen.of) : null;
  const read = chosen?.kind === "round" ? stepOf(chosen.of) : null;
  const { inkOf } = useSteps();
  const phone = useMediaQuery(PHONE);
  const { id } = node;
  const isSelected =
    scope !== null && ((selected?.scope === scope && selected.id === id) || (scope === "optimizer" && read === id));
  // The served `active` is null unless the cycle is appending.
  const active = scope === "optimizer" && point.live && dash?.active?.node === id;
  const state = cx(isSelected && "selected", active && "active");
  const button = {
    type: "button" as const,
    "aria-pressed": isSelected,
    "aria-label": `Node: ${id}`,
    disabled: scope === null,
    onClick: () => (onStep ? onStep(id) : scope && open(nodeThing({ id, scope }))),
  };
  const name = <NodeName name={stepName(view, id)} />;
  const model = scope === null ? "" : nodeModel(pipeline?.node_config_schema, id);
  if (sole) {
    return (
      <div className={cx("flow-card", "llm", state)}>
        <FlowTag layer={layer} />
        {/* Spans, not divs: a `<button>` takes phrasing content only. */}
        <button className="flow-sole" {...button}>
          <span className="head">
            <span className="ico">{LLM_ICON}</span>
            {name}
          </span>
          {model && <span className="val">{model}</span>}
        </button>
      </div>
    );
  }
  const step = ran.find((s) => s.node === id);
  const reach = scope === null ? undefined : pipeline?.reach[id];
  const beneath = scope !== "optimizer" ? model : step ? stepStands(step) : fired && node.description;
  const box = {
    className: cx("flow-step", state, step ? "has-ink" : (fired || ran.length > 0) && "is-idle"),
    style: { "--ink": inkOf(id) } as CSSProperties,
  };
  const line = (
    <>
      <span className="flow-name">
        {name}
        {!small && scope === "target" && reach?.state === "locked" && <IconLock />}
      </span>
      {!small && beneath && <span className="val">{beneath}</span>}
    </>
  );
  const press = (
    <HoverCard content={<StepSaid node={node} model={model} nests={id === nestsNode} reach={reach} />} layout="block">
      <button className="flow-press" {...button}>
        {nest ? <span className="flow-line-name">{line}</span> : <span {...box}>{line}</span>}
      </button>
    </HoverCard>
  );
  if (!nest) return press;
  return (
    <div {...box} className={cx(box.className, "flow-holds")}>
      {press}
      <PipelineFlow small ends={!phone} layer={nest} />
    </div>
  );
}

// The lines between two columns, right-angled, each into the node it reaches; *from* and *to* sit centred on *rows*.
function Lines({
  links,
  from,
  to,
  rows,
  gap,
  size: { step, row, gap: least, turn, head },
}: {
  links: readonly [number, number][];
  from: readonly unknown[];
  to: readonly unknown[];
  rows: number;
  gap: number;
  size: Size;
}) {
  const pitch = step + row;
  const height = rows * pitch - row;
  const yOf = (column: readonly unknown[], at: number) => (at + (rows - column.length) / 2) * pitch + step / 2;
  // A line that finds less room is cut at its start, so it bends in the part that is always there.
  const mid = gap - (least + head) / 2;
  return (
    <svg className="flow-lines" width={gap} height={height} viewBox={`0 0 ${gap} ${height}`} aria-hidden="true">
      {links.map(([a, b]) => {
        const y = yOf(from, a);
        const end = yOf(to, b);
        const through = to[b] === null;
        const way = Math.sign(end - y) * Math.min(turn, Math.abs(end - y) / 2);
        const bend =
          way === 0 ? "" : `H${mid - turn}Q${mid} ${y} ${mid} ${y + way}V${end - way}Q${mid} ${end} ${mid + turn} ${end}`;
        return (
          <Fragment key={`${a}>${b}`}>
            <path className="flow-line" d={`M0 ${y}${bend}H${through ? gap : gap - head / 2}`} />
            {!through && <path className="flow-head" d={`M${gap - head} ${end - head * 0.55}L${gap} ${end}L${gap - head} ${end + head * 0.55}z`} />}
          </Fragment>
        );
      })}
    </svg>
  );
}

// A node id wraps at its underscores, never mid-word.
function NodeName({ name }: { name: string }) {
  return (
    <span className="lbl">
      {name.split("_").map((part, i) => (
        <Fragment key={i}>
          {i > 0 && (
            <>
              _<wbr />
            </>
          )}
          {part}
        </Fragment>
      ))}
    </span>
  );
}

// Its dataset, or which optimizer it is where there are two, the connector beneath; else the connector alone.
function FlowTag({ layer: { dataset, connector, scope } }: { layer: PipelineLayer }) {
  const scopeName = useScopeName(scope ?? "target");
  const name = dataset ?? (connector !== null && scopeName !== scope ? scopeName : undefined);
  if (name === undefined) return connector && <div className="flow-tag">{connector}</div>;
  return (
    <div className="flow-tag is-named">
      {name}
      {connector && <span className="flow-tag-sub">{connector}</span>}
    </div>
  );
}

// A step behind its name: who answers, what it does, and how much of it the search may change.
function StepSaid({
  node,
  model,
  nests,
  reach,
}: {
  node: PipelineViewNode;
  model: string;
  nests: boolean;
  reach: NodeReach | undefined;
}) {
  return (
    <>
      <p className="mech-card-title">{node.id}</p>
      {model && <p className="mech-card-meta">{model}</p>}
      <p className="mech-card-text">{nests ? "Runs a whole pipeline of its own." : node.description || NODE_KIND_INFO[node.kind].role}</p>
      {reach && reach.state !== "nothing" && (
        <p className="mech-card-meta">
          {reach.open === 0
            ? `None of its ${reach.openable} settings is open to the search${reach.held ? ", narrowed at the start" : ""}. Open one by forking.`
            : `${reach.open} of its ${reach.openable} settings are open to ${reach.agents.map((a) => MOVABLE_AGENT_LABELS[a]).join(", ")}.`}
        </p>
      )}
    </>
  );
}
