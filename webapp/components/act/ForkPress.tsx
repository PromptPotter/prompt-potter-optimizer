import type { ReactNode } from "react";
import type { CommandPayloads } from "@/lib/api/types";
import { useFork } from "@/lib/hooks/useFork";
import { FailureLine, HoverCard, usePress } from "@/components/ui";

// THE press of every fork a page offers.
export function ForkPress({
  ask,
  hint,
  children,
}: {
  ask: CommandPayloads["open-fork-draft"];
  hint: string;
  children: ReactNode;
}) {
  const { open, pending, failure } = useFork(ask);
  const press = usePress(() => void open?.());
  if (!open) return null;
  return (
    <>
      <HoverCard content={hint}>
        <button type="button" className="fork-button" disabled={pending} {...press}>
          {children}
        </button>
      </HoverCard>
      <FailureLine failure={failure} lead="fork:" />
    </>
  );
}
