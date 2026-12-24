import { armsBuiltBy } from "@/lib/derivations";
import type { L1GenerateOutput, ServedArm } from "@/lib/api/types";
import { fmtSampleTag } from "@/lib/format";
import { CandidateRows } from "@/components/windows/Race";

// What the writing step wrote, by the candidates it became: each opens as a candidate, where its text stands
// marked against the start's. What no arm carries is said here: its claim, the examples it aims at, a
// reply no candidate is linked to.
export function L1Variants({ said, arms, callId }: { said: L1GenerateOutput; arms: ServedArm[]; callId: string }) {
  const built = armsBuiltBy(arms, callId);
  const items = [
    ...said.variants.map((v, i) => ({ item: `variants.${i}`, claim: v.mechanism, aims: v.targets_rows })),
    ...said.recombinations.map((r, i) => ({ item: `recombinations.${i}`, claim: `${r.changes_description} (${r.donor} put into ${r.main})`, aims: [] })),
  ];
  return (
    <section className="wrote" aria-label="The candidates it wrote">
      <h3>What it wrote</h3>
      {items.map(({ item, claim, aims }) => {
        const became = built.filter((b) => b.item === item).map((b) => b.arm);
        return (
          <div key={item}>
            {became.length > 0 ? <CandidateRows arms={became} /> : <p>{claim}</p>}
            {became.length > 0 && claim && <p className="quiet">{claim}</p>}
            {aims.length > 0 && <p className="quiet">Aims at {aims.map((id) => fmtSampleTag(id)).join(" ")}</p>}
          </div>
        );
      })}
    </section>
  );
}
