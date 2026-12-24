import { useViewed } from "@/lib/state/workspace";
import { useRound } from "@/lib/hooks/useRound";
import { MeasurementsPane } from "@/components/measurements/MeasurementsPane";
import { CandidateRows } from "@/components/windows/Race";
import { Empty, ReadState } from "@/components/ui";

// What the measuring step did in a round: the candidates it scored, then every answer.
export function MeasurementRun({ round }: { round: number }) {
  const { read, arms } = useRound(useViewed()?.address ?? null, round);
  return (
    <section aria-label="What this step scored">
      <ReadState read={read} subject={`round ${round}`}>
        {() =>
          arms.length === 0 ? (
            <Empty>Round {round} has no candidate yet. They show here as they are measured.</Empty>
          ) : (
            <>
              <CandidateRows arms={arms} />
              <MeasurementsPane preset={{ round, scope: "cycle", groupBy: "candidate" }} />
            </>
          )
        }
      </ReadState>
    </section>
  );
}
