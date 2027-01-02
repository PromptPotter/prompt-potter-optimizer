import { useContext } from "react";
import { Button, IconTakeOut, Standing } from "@/components/ui";
import type { Thing } from "@/lib/boxes";
import { takeOut } from "@/lib/state/arrangement";

// A box of its own for a part of what is read; none where no box moves.
export function TakeOut({ label, box }: { label: string; box: Thing }) {
  const { moves } = useContext(Standing);
  if (!moves) return null;
  return (
    <Button variant="ghost" title="Take out into a box of its own" aria-label={`Take ${label} out into a box of its own`} onClick={() => takeOut(box)}>
      <IconTakeOut />
    </Button>
  );
}
