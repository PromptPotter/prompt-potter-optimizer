import { useState } from "react";
import type { Pin } from "@/lib/address";
import { LensEditor } from "@/components/criterion/Criterion";
import { Button } from "@/components/ui";
import { servedSubject } from "@/lib/api/reads";
import { useEntry } from "@/lib/hooks/useRegistry";
import type { ReadFailure } from "@/lib/read-cache";
import { useCycleAt } from "@/lib/state/lineage";
import { lensOf, sampleList } from "@/lib/state/scoring-mask";

// Opens on the pin's own mask: its lens and its samples.
export function PinMask({
  pin,
  label,
  invalid,
  onApply,
  onClose,
}: {
  pin: Pin;
  label: string;
  invalid: ReadFailure | null;
  onApply: (mask: { lens: string | null; samples: number[] | null }) => void;
  onClose: () => void;
}) {
  // The cycle a line's pin reads: its leader's.
  const cycle = servedSubject(useEntry(pin.address) ?? undefined) ?? pin.address;
  const facts = useCycleAt(cycle)?.facts;
  const [lens, setLens] = useState(pin.lens ?? "");
  const [samples, setSamples] = useState((pin.samples ?? []).join(","));

  const commit = (nextLens: string, nextSamples: string) => {
    // The field commits only a text that reads as a list (`Criterion`).
    onApply({ lens: lensOf(nextLens, null), samples: sampleList(nextSamples) ?? null });
  };

  return (
    <div className="ev-expr" role="group" aria-label={`Scoring mask for ${label}`}>
      <p className="ev-expr-label">
        What if <code>{label}</code> had been scored differently?
      </p>
      <LensEditor
        startRung={1}
        address={cycle}
        parts={facts?.graded_parts ?? null}
        own={facts?.composite_formula ?? ""}
        lens={lens}
        onLens={(next) => {
          setLens(next);
          commit(next, samples);
        }}
        samples={samples}
        onSamples={(raw) => {
          setSamples(raw);
          commit(lens, raw);
        }}
        failure={invalid}
      />
      <p className="l4-subtle">
        A criterion re-decides this branch&rsquo;s elections and reads it at the winner that would
        have stood; a sample list drops rows, so every value left is one this branch actually
        recorded. Clear both to go back to the record.
      </p>
      <Button variant="ghost" onClick={onClose}>
        Done
      </Button>
    </div>
  );
}
