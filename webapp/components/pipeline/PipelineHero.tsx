import type { ReactNode } from "react";
import { nestedPipelinesRead } from "@/lib/api/campaign-reads";
import type { DatasetPipelineResponse } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { useRead } from "@/lib/hooks/useRead";
import { heldRead, type ReadResult } from "@/lib/read-cache";
import { setDevice, useDevice } from "@/lib/state/view-state";
import { ConnectorInspector } from "./ConnectorInspector";
import { Optimizer, OptimizerActs } from "./OptimizerPane";
import { PipelineFlow, type PipelineLayer } from "./PipelineFlow";
import { PipelineSmall, useTarget } from "./PipelineSmall";
import { StepsRing } from "./StepsRing";

interface Layer extends PipelineLayer {
  key: string;
  // One per dataset its cells measure.
  inner: Layer[];
}

// THE run's pipeline, small over its figures and large in its chat; its ring opens the optimizer around it.
export function PipelineHero({ small = false }: { small?: boolean }) {
  const open = useDevice("optimizerOpen");
  return (
    <div className={cx("hero", small && "is-small", open && "is-open")}>
      <div className="hero-rail">
        <button
          type="button"
          className="quiet-btn hero-ring"
          aria-expanded={open}
          aria-label="The optimizer"
          title={`${open ? "Hide" : "Show"} the optimizer`}
          onClick={() => setDevice({ optimizerOpen: !open })}
        >
          <StepsRing size={small ? 16 : 22} />
        </button>
        {open && <OptimizerActs />}
      </div>
      <div className="hero-body">{open ? <Optimizer /> : small ? <PipelineSmall /> : <PipelineNest />}</div>
    </div>
  );
}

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
    pipeline: served,
    read,
    dataset,
    connector: served?.connector ?? null,
    // Read-only: an id collision in another dataset's namespace would light a node not running.
    scope: null,
    nestsNode: served?.nests[0]?.node ?? null,
  };
}

// The campaign's pipeline whole, and in it each dataset's that its cells measure.
function PipelineNest() {
  const target = useTarget();
  const nests = target.pipeline?.nests ?? [];
  // What the campaign's pipeline nests, once that resolved: each dataset's read serves its whole nest.
  const nested = useRead(nests.length > 0 ? nestedPipelinesRead(nests) : null);
  const unread: string[] = [];
  const campaign: Layer = {
    ...target,
    connector: target.pipeline?.connector ?? null,
    key: "campaign",
    inner: nests.map(({ dataset }, i) => {
      const own = nested.status === "ready" ? nested.data[i]! : nested;
      return nestedLayer("campaign", dataset, own, own.status === "ready" ? own.data : null, unread);
    }),
  };
  let innermost = campaign;
  while (innermost.inner[0]) innermost = innermost.inner[0];

  const draw = (l: Layer, depth: number): ReactNode =>
    l.inner.length === 0 ? (
      <PipelineFlow key={l.key} layer={l} ends={l === innermost} inspector={l === innermost && <ConnectorInspector />} />
    ) : (
      <div key={l.key} className={cx("flow-level", depth % 2 === 1 && "is-accent")}>
        <PipelineFlow small layer={l} />
        <div className="flow-nested">{l.inner.map((c) => draw(c, depth + 1))}</div>
      </div>
    );

  return (
    <>
      {draw(campaign, 0)}
      {unread.length > 0 && <p className="hero-note">Stack incomplete — {unread.join("; ")}.</p>}
    </>
  );
}
