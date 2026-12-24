import { Reading } from "@/components/ui";
import { activeRead } from "@/lib/api";
import { useRead } from "@/lib/hooks/useRead";
import { useAddress } from "@/lib/nav";
import { useRunAt } from "@/lib/state/run";
import { mount } from "./mount";

function NameAndState({ address }: { address: string }) {
  const { run, read } = useRunAt(address);
  return (
    <Reading read={read} what="the run">
      {() => run && <p>{run.campaign.label}: {run.cycle.state.status.label}</p>}
    </Reading>
  );
}

function Page() {
  const { subject } = useAddress();
  const active = useRead(activeRead());
  if (subject && "run" in subject) return <NameAndState address={subject.run} />;
  return <Reading read={active} what="your runs">{(a) => (a.address ? <NameAndState address={a.address} /> : <p>No run yet.</p>)}</Reading>;
}

mount(<Page />);
