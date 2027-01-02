import { Icon } from "@/components/ui";
import { stepsOf } from "@/lib/derivations";
import { usePoint } from "@/lib/hooks/usePoint";
import { useSteps } from "@/lib/hooks/useSteps";
import { useViewedDashboard } from "@/lib/state/dashboard";

const GAP = 0.3;

// The optimizer as a mark: an arc a step, in its ink where the round on show ran it.
export function StepsRing({ size }: { size: number }) {
  const { ids, inkOf } = useSteps();
  const ran = stepsOf(useViewedDashboard().dash, usePoint().round).map((s) => s.node);
  return (
    <Icon size={size} viewBox="0 0 20 20" strokeWidth={3}>
      {ids.map((id, i) => (
        <circle
          key={id}
          cx={10}
          cy={10}
          r={8}
          pathLength={ids.length}
          strokeDasharray={`${1 - GAP} ${ids.length - 1 + GAP}`}
          strokeDashoffset={-i}
          style={{ stroke: ran.includes(id) ? inkOf(id) : "var(--color-border)" }}
        />
      ))}
    </Icon>
  );
}
