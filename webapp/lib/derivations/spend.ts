import {
  type MeteredSpend,
  SPEND_KIND_LABELS,
  type SpendRow,
  type TokenUsageKind,
} from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";

interface SpendLine {
  key: TokenUsageKind;
  label: string;
  spent: SpendRow;
  metered: string;
}

// A kind the wire lacks is dropped, never zeroed.
export function spendLines(m: MeteredSpend): SpendLine[] {
  return wordRows(SPEND_KIND_LABELS).flatMap(([key, label]) => {
    const [spent, metered] = [m.kinds[key], m.metered_usd_text[key]];
    const known = spent !== undefined && metered !== undefined;
    return known ? [{ key, label, spent, metered }] : [];
  });
}