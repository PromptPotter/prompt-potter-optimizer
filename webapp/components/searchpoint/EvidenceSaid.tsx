import type { Evidence } from "@/lib/api/types";
import { Said } from "@/components/ui";

// The read's own sentences (`Evidence.said`), by key: every one is worded on the server.
export function EvidenceSaid({ evidence, keys }: { evidence: Evidence; keys: (key: string) => boolean }) {
  return evidence.said
    .filter((s) => keys(s.key))
    .map((s) => (
      <p key={s.key} className="note-lede">
        <Said tone={s.tone} label={s.label} sub={s.sub} detail={s.detail} />
      </p>
    ));
}
