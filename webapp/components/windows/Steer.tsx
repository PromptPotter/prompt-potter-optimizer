import { Empty, Loading } from "@/components/ui";
import { SteerForkPanel } from "@/components/searchpoint/SteerForkPanel";
import { useObserveSubject } from "@/lib/hooks/useObserveSubject";
import { usePickedCandidate } from "@/lib/hooks/usePickedCandidate";
import { closeWindow, navigate, usePick, useViewed } from "@/lib/state/workspace";

// A hand edit of the candidate in view and the run it starts; no pick edits the best one.
export function SteerWindow() {
  const viewed = useViewed();
  const pick = usePick();
  const picked = usePickedCandidate();
  const { point } = useObserveSubject();
  const at = picked ?? (pick === null && point ? { round: point.round, arm: point.key, label: point.title } : null);
  if (viewed === null) return <Empty>No run is open.</Empty>;
  if (at === null) return pick ? <Loading /> : <Empty>There is no candidate to change yet.</Empty>;
  return (
    <SteerForkPanel
      key={`${viewed.address}/${at.arm}`}
      candidate={at}
      address={viewed.address}
      onDone={(fork) => {
        closeWindow("steer");
        navigate({ cycle: fork });
      }}
      onCancel={() => closeWindow("steer")}
    />
  );
}
