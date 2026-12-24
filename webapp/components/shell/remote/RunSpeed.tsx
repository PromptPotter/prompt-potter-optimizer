import { Button, FailureLine, IconMore, Popover } from "@/components/ui";
import { SamplesInFlight } from "./SamplesInFlight";
import { useRemoteModel } from "./useRemoteModel";

// What a run at work takes besides pause: skip the candidate being measured, step into the run inside it, and
// how much goes out at once.
export function RunSpeed() {
  const m = useRemoteModel();
  if (!m) return null;
  const { innerHop, skipping } = m;
  return (
    <>
      {innerHop && <Button variant="ghost" className="bar-act" onClick={() => m.toInner(innerHop)}>See the run inside</Button>}
      {skipping && m.files("skip-searchpoint") && (
        <Button variant="ghost" className="bar-act" disabled={m.pending !== null || m.skipRefusal !== ""} title={m.skipRefusal || undefined} onClick={() => m.skip(skipping.key)}>
          Skip {skipping.label}
        </Button>
      )}
      <FailureLine failure={m.failure} />
      <Popover
        renderTrigger={({ open, toggle }) => (
          <Button variant="ghost" className="bar-act bar-icon" aria-label="Speed, and calls out now" aria-expanded={open} onClick={toggle}><IconMore size={17} /></Button>
        )}
      >
        {() => (
          <div className="speed">
            {m.babysat && <p className="quiet">Somebody stepped into this run by hand, so it cannot be repeated exactly.</p>}
            <SamplesInFlight model={m} />
          </div>
        )}
      </Popover>
    </>
  );
}
