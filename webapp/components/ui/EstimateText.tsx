import type { Estimate } from "@/lib/api/types";
import { PLACEHOLDER } from "@/lib/format";
import s from "./EstimateText.module.css";

/** An estimate as served: its `text`, then its `se_text` muted (inline on a desktop, its own line on a phone);
 * the placeholder where none was read. */
export function EstimateText({ estimate }: { estimate: Estimate | null | undefined }) {
  if (estimate == null) return PLACEHOLDER;
  return (
    <>
      {estimate.text}
      {estimate.se_text != null && <span className={s.se}>{estimate.se_text}</span>}
    </>
  );
}
