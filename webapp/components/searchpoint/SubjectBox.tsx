import { useViewedCycle } from "@/lib/state/lineage";
import { useObserveSubject } from "@/lib/hooks/useObserveSubject";
import { useOrigin } from "@/lib/hooks/useOrigin";
import { useOriginEvidence } from "@/lib/hooks/useOriginEvidence";
import { useSearchpointRead } from "@/lib/hooks/useSearchpointRead";
import { useSearchpointCopy } from "@/lib/hooks/useSearchpointCopy";
import { setViewKeys, useViewed } from "@/lib/state/workspace";
import type { ObserveState } from "@/lib/address";
import { CopyButton, Empty, ReadState, SegmentedControl } from "@/components/ui";
import { RoundFacts, RoundVerdict } from "./RoundFacts";
import { SubjectDiff } from "./SubjectDiff";
import { SubjectFlips } from "./SubjectFlips";
import { SubjectHeadline } from "./SubjectHeadline";
import { SubjectSignals } from "./SubjectSignals";
import { WinnerStanding } from "./WinnerStanding";

// No searchpoint to read and a read with no config are one state: nothing measured.
const nothing = <Empty>Nothing measured yet.</Empty>;

export function SubjectBox() {
  const setObserve = (observe: ObserveState) => setViewKeys({ observe });
  const subject = useObserveSubject();
  const { point, reading } = subject;
  const shown = useSearchpointRead(point);
  const origin = useOrigin();
  const cycle = useViewedCycle();
  const standing = cycle?.facts.standing ?? null;

  const cfg = shown.cfg;
  const evidence = useOriginEvidence(point);
  const viewed = useViewed();
  const copy = useSearchpointCopy({
    path: viewed?.path ?? null,
    round: point?.round ?? null,
    arm: point?.key ?? null,
    label: point?.title ?? "",
    datasetName: null,
  });

  return (
    <div className="subject-box">
      <SubjectSignals origin={evidence.origin} shown={evidence.shown} compare={evidence.compare} />
      <div className="subject-head">
        <SubjectHeadline reading={shown.reading} />
        {subject.options.length > 1 ? (
          <SegmentedControl<ObserveState>
            options={subject.options}
            value={subject.state}
            onChange={setObserve}
            ariaLabel="Which searchpoint to show"
          />
        ) : null}
        <CopyButton choices={copy.choices} title="Copy this searchpoint" />
      </div>
      {subject.state === "best" && standing ? (
        <WinnerStanding standing={standing} />
      ) : null}
      <RoundFacts reading={reading} />
      <ReadState read={shown.read} subject="the searchpoint" idle={nothing} empty={() => (cfg ? null : nothing)}>
        {() =>
          cfg && (
            <SubjectDiff
              cfg={cfg}
              changes={evidence.changes}
              read={evidence.read}
              verdict={<RoundVerdict reading={reading} />}
            />
          )
        }
      </ReadState>
      <SubjectFlips
        vsOrigin={evidence.vsOrigin}
        partial={
          evidence.shown?.status === "proposed" || evidence.shown?.status === "measuring"
            ? { scored: evidence.shown.n_cells, expected: evidence.shown.expected_samples }
            : null
        }
        before={origin}
        after={point}
      />
    </div>
  );
}
