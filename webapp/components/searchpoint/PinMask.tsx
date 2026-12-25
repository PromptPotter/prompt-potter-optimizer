import { useState } from "react";
import type { Pin } from "@/lib/address";
import { LensEditor } from "@/components/criterion/Criterion";
import { Button } from "@/components/ui";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import type { ReadFailure } from "@/lib/read-cache";
import { lensOf } from "@/lib/state/scoring-mask";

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
  const parts = useServedCriterion();
  const [lens, setLens] = useState(pin.lens ?? "");
  const [samples, setSamples] = useState((pin.samples ?? []).join(","));

  const commit = (nextLens: string, nextSamples: string) => {
    const listed = nextSamples.trim();
    const samples = /^\d+(,\d+)*$/.test(listed) ? listed.split(",").map(Number) : null;
    onApply({ lens: lensOf(nextLens, null), samples });
  };

  return (
    <div className="ev-expr" role="group" aria-label={`Scoring mask for ${label}`}>
      <p className="ev-expr-label">
        What if <code>{label}</code> had been scored differently?
      </p>
      <LensEditor
        startRung={1}
        parts={parts}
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
        invalid={invalid}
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
