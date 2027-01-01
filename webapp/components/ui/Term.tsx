import type { ReactNode } from "react";
import { HoverCard } from "./HoverCard";
import s from "./Term.module.css";

// A word with its explanation under it; with no word of its own, the one info mark beside what it explains, never
// inside a field's label, which takes the tap.
export function Term({
  children = <span role="img" aria-label="What this is">ⓘ</span>,
  content,
  className,
  layout = "inline",
}: {
  children?: ReactNode;
  content: ReactNode;
  className?: string | undefined;
  layout?: "inline" | "control";
}) {
  return (
    <HoverCard content={content} layout={layout} focusable>
      <span className={className ? `${s.hint} ${className}` : s.hint}>
        {children}
      </span>
    </HoverCard>
  );
}
