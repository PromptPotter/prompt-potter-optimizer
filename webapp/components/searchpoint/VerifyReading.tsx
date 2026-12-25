import {
  type GradedParts,
  type MeasuredUnit,
  type VerifyReading as Reading,
  VERIFY_STRATEGY_LABELS,
} from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { PLACEHOLDER, unitCount } from "@/lib/format";
import { EstimateText, Term } from "@/components/ui";
import { PairedLift } from "@/components/searchpoint/PairedLift";

// `parts` is the cycle's: each level is named by the part its role reads.
export function VerifyReading({ reading, unit, parts }: { reading: Reading; unit: MeasuredUnit; parts: GradedParts | null }) {
  const { fresh, recorded } = reading;
  return (
    <div className="verify-reading">
      {reading.held !== null && (
        <span className={cx("verify-verdict", reading.held ? "held" : "dropped")}>
          {reading.held ? "held" : "dropped"}
        </span>
      )}
      <dl className="verify-facts">
        <div>
          <dt>
            <Term content="The level on the cells this candidate's round bought, then on the fresh cells alone with their 95% band. Different cells, so the step between them is not a paired difference.">
              {parts?.fitness ?? PLACEHOLDER}
            </Term>
          </dt>
          <dd>
            <EstimateText estimate={recorded.fitness} /> →{" "}
            <strong>
              <EstimateText estimate={fresh.fitness} />
            </strong>{" "}
            ({reading.fitness_difference?.point ?? PLACEHOLDER})
          </dd>
        </div>
        <div>
          <dt>
            <Term content="The same two sets of cells under the cycle's scoring formula, which charges cost and length — so it is never the change in the hit rate.">
              {parts?.composite ?? PLACEHOLDER}
            </Term>
          </dt>
          <dd>
            <EstimateText estimate={recorded.composite} /> →{" "}
            <strong>
              <EstimateText estimate={fresh.composite} />
            </strong>{" "}
            ({reading.composite_difference?.point ?? PLACEHOLDER})
          </dd>
        </div>
        <div>
          <dt>
            <Term content="This candidate over the campaign origin, paired cell by cell on every cell both scored — the round's and the fresh ones alike. A band spanning zero has not separated the two.">
              lift over origin
            </Term>
          </dt>
          <dd>
            <PairedLift reading={reading.vs_origin} unread="sentence">
              {({ estimate }, shared) => (
                <>
                  <strong>
                    <EstimateText estimate={estimate} />
                  </strong>{" "}
                  on {shared} shared
                </>
              )}

            </PairedLift>
          </dd>
        </div>
        <div>
          <dt>
            <Term content="Fresh cells that returned a verdict, and how they were picked. Hardest-first cells sit below the candidate's level by construction, so that read carries no held / dropped call — read the lift.">
              fresh
            </Term>
          </dt>
          <dd>
            <strong>{unitCount(reading.fresh.n, unit)}</strong>,{" "}
            {VERIFY_STRATEGY_LABELS[reading.strategy]}
          </dd>
        </div>
      </dl>
    </div>
  );
}
