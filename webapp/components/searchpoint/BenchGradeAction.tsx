import { Button, FailureLine, Term } from "@/components/ui";
import { commands } from "@/lib/api/commands";
import { PASS_REFUSAL_INFO } from "@/lib/api/types";
import { useStoppable } from "@/lib/hooks/useStoppable";
import { useViewedCycle } from "@/lib/state/lineage";
import { useViewed } from "@/lib/state/workspace";

// The bench's one control, on the Leader it grades: a refusal is the served reason, read on its Term.
export function BenchGradeAction() {
  const viewed = useViewed();
  const status = useViewedCycle()?.facts.bench ?? null;
  const pass = useStoppable("held-out", viewed?.address ?? null);
  if (!viewed || !status?.offered) return null;
  const grading = pass.sending || status.refusal === "in_flight";
  const campaign = viewed.rootCampaign;
  function grade() {
    if (campaign === null) return;
    pass.press((commandId) => commands["held-out"]({ campaign_id: campaign }, commandId));
  }
  const button = (
    <Button disabled={grading || campaign === null || !status.can_run} onClick={grade}>
      {grading ? "Grading…" : "Grade held-out"}
    </Button>
  );
  return (
    <span className="bench-grade">
      {status.refusal === null ? (
        button
      ) : (
        <Term content={PASS_REFUSAL_INFO[status.refusal]}>{button}</Term>
      )}
      {pass.stop && (
        <Button disabled={pass.stopping.pending !== null} onClick={pass.stop}>
          Stop
        </Button>
      )}
      <FailureLine failure={pass.failure} />
      <FailureLine failure={pass.stopping.failure} />
    </span>
  );
}
