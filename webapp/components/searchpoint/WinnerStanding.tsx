import type { RunStanding } from "@/lib/api/types";
import { Details } from "@/components/ui";
import { fmtCompact, fmtDuration, PLACEHOLDER } from "@/lib/format";

// What the rounds did. A round moves the search on at a bare point estimate, which is no result; it shows a real
// gain when its pick's lift over the start excludes zero, the one count a result quotes.
export function WinnerStanding({ standing }: { standing: RunStanding }) {
  if (standing.rounds_closed === 0) return null;
  return (
    <Details
      summary="What the rounds did"
      facts={[
        { key: "improved", label: "Rounds that found something better to go on from", value: fmtCompact(standing.improved) },
        { key: "advanced", label: "Rounds whose gain is more than luck", value: fmtCompact(standing.advanced) },
        { key: "rounds_without_advance", label: "Rounds since the last such gain", value: fmtCompact(standing.rounds_without_advance) },
        { key: "candidates_tested", label: "Candidates tried", value: fmtCompact(standing.candidates_tested) },
        { key: "search_usd", label: "Spent on the search", value: standing.search_usd_text ?? PLACEHOLDER },
        { key: "worked_s", label: "Time at work", value: fmtDuration(standing.worked_s) },
      ]}
    />
  );
}
