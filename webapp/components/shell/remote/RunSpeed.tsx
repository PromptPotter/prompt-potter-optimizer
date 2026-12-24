import { Button, FailureLine, Popover } from "@/components/ui";
import { SamplesInFlight } from "./SamplesInFlight";
import { useRemoteModel } from "./useRemoteModel";

// What a run at work takes besides pause: skip the candidate being measured, step into the run inside it, and
// how much goes out at once.
export function RunSpeed() {
  const m = useRemoteModel();
  if (!m) return null;
  const { innerHop, skipping } = m;
  return (
    <div className="run-speed">
      {innerHop && <Button onClick={() => m.toInner(innerHop)}>See the run inside</Button>}
      {skipping && m.skipRefusal === "" && m.files("skip-searchpoint") && (
        <Button disabled={m.pending !== null} onClick={() => m.skip(skipping.key)}>
          Skip {skipping.label}
        </Button>
      )}
      <FailureLine failure={m.failure} />
      <Popover
        renderTrigger={({ open, toggle }) => (
          <Button aria-expanded={open} onClick={toggle}>Speed</Button>
        )}
      >
        {() => (
          <div className="speed">
            {m.babysat && <p className="quiet">Somebody stepped into this run by hand, so it cannot be repeated exactly.</p>}
            <SamplesInFlight model={m} />
          </div>
        )}
      </Popover>
    </div>
  );
}
