import { useState } from "react";
import type { ObserveState } from "@/lib/address";
import { Button, Pane, SegmentedControl } from "@/components/ui";
import { hasTag } from "@/lib/derivations";
import type { EvidenceAsk } from "@/lib/hooks/useEvidence";
import { useLeaderEvidence } from "@/lib/hooks/useLeaderEvidence";
import { useObserveSubject } from "@/lib/hooks/useObserveSubject";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewedCycle } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { NONE_VIEWED, setViewKeys, useViewed } from "@/lib/state/workspace";
import { readyData } from "@/lib/hooks/useRead";
import { ActButton } from "@/components/act/ActMenu";
import { OuterSignalPanel } from "@/components/dashboard/scoring/OuterSignalPanel";
import { EvidenceDetail } from "./EvidenceDetail";
import type { EvidenceView } from "./EvidenceCharts";
import { LeaderRoster } from "./LeaderRoster";
import { RoundFacts } from "./RoundFacts";
import { SearchpointDocument } from "./SearchpointDocument";
import { WinnerStanding } from "./WinnerStanding";

const FIRST_ASK: EvidenceAsk = {};

// The viewed run's leader, read beside its origin and every pin in ONE evidence read; its Evidence is
// the pane's one detail; at an L4 root, its outer signal under it. I1: until the viewed cycle's
// dashboard lands, the pane says why it shows no leader.
export function LeaderPane() {
  const { read } = useViewedDashboard();
  const viewed = useViewed();
  const rootSelfOpt = hasTag(useEntry(viewed?.rootCampaign ?? null), "self_optimization");
  const subject = useObserveSubject();
  const point = subject.point?.address ?? null;
  const [ask, setAsk] = useState<EvidenceAsk>(FIRST_ASK);
  const [view, setView] = useState<EvidenceView>("grouped");
  // The one detail: the Evidence, or a pin's Document, by its evidence key.
  const [open, setOpen] = useState<"evidence" | { pin: string } | null>(null);
  const leader = useLeaderEvidence(point, ask);
  const evidence = readyData(leader.read);
  const pinned = typeof open === "object" && open !== null ? (evidence?.subjects.find((s) => s.key === open.pin) ?? null) : null;
  const cycle = useViewedCycle();
  const standing = cycle?.facts.standing ?? null;
  // A new roster drops what the last one asked for: a metric another campaign lacks refuses the read.
  // By address, so a pin re-masked in place keeps the ask.
  const rosterKey = leader.roster.map((r) => r.pin.address).join("~");
  const [seen, setSeen] = useState(rosterKey);
  if (rosterKey !== seen) {
    setSeen(rosterKey);
    setAsk(FIRST_ASK);
  }
  return (
    <Pane
      toolbar={
        <>
          <span className="bench-grade">
            <ActButton act={cycle?.acts.find((act) => act.kind === "final-test")} subject={viewed?.address ?? null} />
          </span>
          <Button
            aria-expanded={open === "evidence"}
            disabled={leader.roster.length === 0}
            onClick={() => setOpen((o) => (o === "evidence" ? null : "evidence"))}
          >
            Evidence
          </Button>
        </>
      }
      read={read}
      subject="the viewed run's leader"
      unasked={NONE_VIEWED}
      detail={
        open === "evidence"
          ? {
              subject: open,
              label: "Evidence",
              onClose: () => setOpen(null),
              children: (
                <EvidenceDetail
                  leader={leader}
                  controls={{ ask, onAsk: (patch) => setAsk((a) => ({ ...a, ...patch })), view, onView: setView }}
                />
              ),
            }
          : pinned
            ? {
                subject: open,
                label: pinned.label,
                onClose: () => setOpen(null),
                children: (
                  <SearchpointDocument
                    // Keyed: a pin's folds and edits are its own.
                    key={pinned.key}
                    cycle={pinned.cycle.address}
                    at={pinned.address}
                    label={pinned.label}
                    beside={{
                      origin: leader.origin,
                      shown: pinned,
                      vsOrigin:
                        evidence?.metric.pairwise.find(
                          (p) => p.subject_a === leader.roster[0]?.subject && p.subject_b === pinned.key,
                        ) ?? null,
                    }}
                  />
                ),
              }
            : null
      }
    >
      <SearchpointDocument
        cycle={viewed?.address ?? null}
        at={point}
        label={subject.title}
        beside={leader}
        head={
          subject.options.length > 1 ? (
            <SegmentedControl<ObserveState>
              options={subject.options}
              value={subject.state}
              onChange={(observe) => setViewKeys({ observe })}
              ariaLabel="Which searchpoint to show"
            />
          ) : null
        }
      />
      {subject.state === "best" && standing ? <WinnerStanding standing={standing} /> : null}
      <RoundFacts reading={subject.reading} />
      <LeaderRoster leader={leader} onRead={(pin) => setOpen({ pin })} />
      {viewed !== null && viewed.root === viewed.address && rootSelfOpt && <OuterSignalPanel />}
    </Pane>
  );
}
