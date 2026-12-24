import { RunLarge } from "@/components/Run";
import { Reading, Said } from "@/components/ui";
import { activeRead } from "@/lib/api";
import { useRead } from "@/lib/hooks/useRead";
import { useAddress } from "@/lib/nav";
import { RunProvider, useRunAt } from "@/lib/state/run";
import { mount } from "../mount";

function At({ address }: { address: string }) {
  const { run, read } = useRunAt(address);
  if (run)
    return (
      <RunProvider run={run}>
        <RunLarge />
      </RunProvider>
    );
  return <Reading read={read} what="the run">{() => <p>There is no run at this address.</p>}</Reading>;
}

// A run read from across a room, with nothing to press: the one in the address, else the one its account follows.
function Stage() {
  const { subject } = useAddress();
  const read = useRead(activeRead());
  if (subject !== null && "run" in subject) return <At address={subject.run} />;
  return (
    <Reading read={read} what="the run to follow">
      {({ address, said }) => (address === null ? <Said {...said} /> : <At address={address} />)}
    </Reading>
  );
}

mount(
  <main className="stage">
    <Stage />
  </main>,
);
