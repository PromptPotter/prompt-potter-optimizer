import { read } from "@/lib/api";
import { BRAND } from "@/lib/brand";
import { useConnector } from "@/lib/hooks/useConnector";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { heldRead } from "@/lib/read-cache";
import { useIngest } from "@/lib/state/ingest-flow";
import { closeView } from "@/lib/state/workspace";
import { ReadState, SegmentedControl } from "@/components/ui";
import { PipelineFlow } from "@/components/pipeline/PipelineFlow";
import { NodeKnobsPanel } from "@/components/pipeline/NodeKnobsPanel";

// Reads the connector read its knobs panel and graph read: a check-in's draft is its transport.
// A fork keeps its campaign's optimizer, so only that one's knobs are offered.
export function OptimizerSetupSection({ picks }: { picks: boolean }) {
  const { applyPatch } = useIngest();
  const pipeline = shownData(useConnector());
  const optimizer = pipeline?.optimizer ?? null;
  const setup = pipeline?.optimizer_setup ?? null;

  return (
    <>
      {picks && <OptimizerPick optimizer={optimizer} />}

      <NodeKnobsPanel onApply={applyPatch} />

      {setup && (
        <PipelineFlow
          layer={{
            pipeline: setup,
            read: heldRead(setup),
            connector: BRAND.provider.name,
            scope: "optimizer",
            nestsNode: setup.measurement_node,
          }}
          tone="neutral"
        />
      )}
    </>
  );
}

function OptimizerPick({ optimizer }: { optimizer: string | null }) {
  const { applyPatch } = useIngest();
  const rosterRead = useRead(read("optimizers"));
  return (
    <>
      <p className="bnode-role">
        Which optimizer searches this campaign. Every one is scored, stopped and billed by the
        same bench, so their results compare. Switching starts the new one at its own defaults.
      </p>

      <ReadState read={rosterRead} subject="the optimizers this install runs" className="mech-empty">
        {(roster) => {
          const entry = roster.optimizers.find((o) => o.name === optimizer);
          return (
            <div>
              <SegmentedControl<string>
                options={roster.optimizers.map((o) => ({
                  value: o.name,
                  label: o.name === roster.default ? `${o.name} · default` : o.name,
                }))}
                value={optimizer ?? ""}
                onChange={(name) => {
                  if (name === optimizer) return;
                  closeView("node");
                  applyPatch({ config: { optimization: { optimizer: name } } });
                }}
                ariaLabel="Optimizer"
              />
              <p>
                {!entry
                  ? null
                  : entry.paper
                    ? `Runs ${entry.paper} at its paper configuration, version ${entry.version}.`
                    : entry.origin === null
                      ? `PromptPotter's own optimizer, version ${entry.version}.`
                      : `Installed from ${entry.origin}, version ${entry.version}.`}
              </p>
            </div>
          );
        }}
      </ReadState>
    </>
  );
}
