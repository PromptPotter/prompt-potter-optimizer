// served: `SubjectReading.cell_means` — each side a mean over that point's own cells, worded.
import type { LeaderEvidence } from "@/lib/hooks/useLeaderEvidence";
import { cx } from "@/lib/cx";

export function SubjectSignals({
  origin,
  shown,
}: Pick<LeaderEvidence, "origin" | "shown">) {
  const rows = (origin?.cell_means ?? []).map((was) => ({
    was,
    now: shown?.cell_means.find((m) => m.key === was.key),
  }));
  if (rows.length === 0) return null;

  return (
    <div className="subject-signals">
      <dl>
        {rows.map(({ was, now }) => (
          <div key={was.key} className={cx("subject-signal", was.lead && "is-lead")}>
            <dt>{was.label}</dt>
            <dd>
              {now === undefined ? (
                was.text
              ) : (
                <>
                  <span className="subject-signal-was">{was.text}</span>
                  <span className="subject-signal-arrow" aria-label="origin to this searchpoint">
                    →
                  </span>
                  <span
                    className={cx(
                      "subject-signal-now",
                      now.value < was.value && "is-lower",
                      now.value > was.value && "is-higher",
                    )}
                  >
                    {now.text}
                  </span>
                </>
              )}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
