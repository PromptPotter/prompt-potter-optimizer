import { useState, type ReactNode } from "react";
import { nestedPipelinesRead } from "@/lib/api";
import type { DatasetPipelineResponse } from "@/lib/api/types";
import { BRAND } from "@/lib/brand";
import { useConnector } from "@/lib/hooks/useConnector";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { heldRead, type ReadResult } from "@/lib/read-cache";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { ConnectorInspector } from "./ConnectorInspector";
import { PipelineFlow, type PipelineLayer } from "./PipelineFlow";

interface Layer extends PipelineLayer {
  key: string;
  // One per dataset its cells measure.
  inner: Layer[];
  // Not the connector: pp-self's target runs on the optimizer's own.
  label: string;
}

function ZoomGlyph({ depth }: { depth: number }) {
  const pitch = 4;
  const top = (16 - (depth * pitch - 2)) / 2;
  return (
    <svg viewBox="0 0 16 16" width="13" height="13" fill="currentColor" aria-hidden="true">
      {Array.from({ length: depth }, (_, i) => (
        <rect key={i} x={3} y={top + i * pitch} width={10} height={2} rx={1} />
      ))}
    </svg>
  );
}

interface Props {
  datasetName: string | null;
}

const CAMPAIGN_LEVEL = 1;
const CAMPAIGN_LAYER = "campaign";

// *dataset*'s layer and what it nests; without an answer it stands as its *read* does. *unread* gathers why a nest is missing.
function nestedLayer(
  parent: string,
  dataset: string,
  read: ReadResult<unknown>,
  served: DatasetPipelineResponse | null,
  unread: string[],
): Layer {
  const key = `${parent}>${dataset}`;
  const inner = served?.nests.flatMap((n) => {
    if (n.pipeline !== null) return [nestedLayer(key, n.dataset, heldRead(n.pipeline), n.pipeline, unread)];
    if (n.unread !== null) unread.push(n.unread);
    return [];
  });
  return {
    key,
    inner: inner ?? [],
    label: dataset,
    view: served?.view ?? null,
    read,
    dataset,
    connector: served?.connector ?? null,
    reach: served?.reach ?? null,
    // Read-only: an id collision in another dataset's namespace would light a node not running.
    scope: null,
    nestsNode: served?.nests[0]?.node ?? null,
    active: null,
    isLive: false,
  };
}

export function PipelineStack({ datasetName }: Props) {
  const read = useConnector();
  const served = shownData(read);
  const nests = served?.nests ?? [];
  const { dash, isLive } = useViewedDashboard();
  const [outermost, setOutermost] = useState(CAMPAIGN_LEVEL);
  // What the campaign's pipeline nests, once that resolved: each dataset's read serves its whole nest.
  const nested = useRead(nests.length > 0 ? nestedPipelinesRead(nests) : null);
  const active = dash?.active ?? null;
  const unread: string[] = [];

  const campaign: Layer = {
    key: CAMPAIGN_LAYER,
    inner: nests.map(({ dataset }, i) => {
      const own = nested.status === "ready" ? nested.data[i]! : nested;
      return nestedLayer(CAMPAIGN_LAYER, dataset, own, own.status === "ready" ? own.data : null, unread);
    }),
    label: datasetName ?? "this campaign's pipeline",
    view: served?.view ?? null,
    read,
    connector: served?.connector ?? null,
    reach: served?.reach ?? null,
    scope: "target",
    nestsNode: nests[0]?.node ?? null,
    active,
    isLive,
  };
  const optimizer: Layer = {
    key: "optimizer",
    inner: [campaign],
    label: served ? `the ${served.optimizer} optimization loop` : "the optimization loop",
    view: served?.optimizer_setup.view ?? null,
    read,
    connector: BRAND.provider.name,
    reach: served?.optimizer_setup.reach ?? null,
    scope: "optimizer",
    nestsNode: served?.optimizer_setup.measurement_node ?? null,
    active,
    isLive,
  };
  const levels = [[optimizer]];
  for (let next = optimizer.inner; next.length > 0; next = next.flatMap((l) => l.inner)) levels.push(next);
  const anchor = levels.length - 1;
  // Levels count from the OUTSIDE in, so a choice survives deeper levels resolving.
  const start = Math.min(outermost, anchor);
  const inspected = levels[anchor]![0];

  const zoomStrip = (
    <div className="pipeline-zoom">
      {Array.from({ length: anchor }, (_, level) => {
        const shown = level >= start;
        const named = levels[level]!;
        const label = named.length === 1 ? named[0]!.label : `${named.length} datasets`;
        return (
          <button
            key={level}
            type="button"
            className="pipeline-zoom-btn"
            aria-controls="pipeline-stack"
            aria-pressed={shown}
            aria-label={`Show ${label}`}
            title={`${shown ? "Hide" : "Show"} ${label}`}
            onClick={() => setOutermost(shown ? level + 1 : level)}
          >
            <ZoomGlyph depth={anchor - level + 1} />
          </button>
        );
      })}
    </div>
  );

  const draw = (l: Layer, level: number): ReactNode => (
    <PipelineFlow
      key={l.key}
      layer={l}
      inspector={l === inspected ? <ConnectorInspector /> : undefined}
      nested={l.inner.length > 0 ? l.inner.map((c) => draw(c, level + 1)) : undefined}
      tone={(anchor - level) % 2 === 0 ? "accent" : "neutral"}
    />
  );

  return (
    <div className="pipeline-stack" id="pipeline-stack">
      {zoomStrip}
      {levels[start]!.map((l) => draw(l, start))}
      {unread.length > 0 && (
        <p className="pipeline-stack-note">Stack incomplete — {unread.join("; ")}.</p>
      )}
    </div>
  );
}
