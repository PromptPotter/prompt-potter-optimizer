import { useMemo } from "react";
import type { MeasuredUnit, VerificationMark, VerifyReading } from "@/lib/api/types";
import { useDashboard } from "@/lib/state/dashboard";

interface VerifyState {
  readings: ReadonlyMap<string, VerifyReading>;
  // served: each line arm's latest verify pass on the cycle, by `arm.key`.
  passes: ReadonlyMap<string, VerificationMark>;
  unit: MeasuredUnit | null;
}

export function useVerify(
  address: string | null,
  // Set only while a pass is awaited: nothing else moves another cycle's dashboard read.
): VerifyState {
  const { dash } = useDashboard(address);
  const rounds = dash?.rounds;
  const line = dash?.line;
  const unit = dash?.measured_unit ?? null;
  return useMemo(() => {
    const readings = new Map<string, VerifyReading>();
    for (const r of rounds ?? []) {
      for (const { reading } of r.candidates) {
        if (reading.verify) readings.set(reading.arm.key, reading.verify);
      }
    }
    const passes = new Map(
      (line ?? []).flatMap((a) => (a.verify ? [[a.reading.arm.key, a.verify] as const] : [])),
    );
    return { readings, passes, unit };
  }, [rounds, line, unit]);
}
