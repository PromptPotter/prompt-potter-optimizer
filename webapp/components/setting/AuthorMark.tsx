import { HoverCard, IconBolt, IconChecklist, IconDatabase, IconMore, IconPerson, IconServer, IconTree } from "@/components/ui";
import type { WrittenBy } from "@/lib/api/types";
import s from "./AuthorMark.module.css";

const GLYPH = {
  person: IconPerson,
  step: IconBolt,
  checkin: IconChecklist,
  dataset: IconDatabase,
  backend: IconServer,
  campaign: IconTree,
} satisfies Record<NonNullable<WrittenBy["kind"]>, unknown>;

/** The one drawing of who wrote something: its kind's icon, the served words behind it, or beside it where `expanded`. */
export function AuthorMark({ by: { kind, said }, expanded = false }: { by: WrittenBy; expanded?: boolean }) {
  const Glyph = kind === null ? IconMore : GLYPH[kind];
  if (expanded) return <span className={s.expanded}><Glyph size={12} /><span>{said}</span></span>;
  return (
    <HoverCard content={said} focusable>
      <span className={s.mark} role="img" aria-label={`Who wrote it: ${said}`}><Glyph size={12} /></span>
    </HoverCard>
  );
}
