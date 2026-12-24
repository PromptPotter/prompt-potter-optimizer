// What the host has to say. One marked to pop up opens on every load until this account dismisses it; closing it
// only waits for the next load. Every one stays in the list under the account's preferences.

import { useState } from "react";
import { ACCOUNT, bulletinsRead, commands } from "@/lib/api";
import type { ServedBulletin } from "@/lib/api/types";
import { fmtDateTime } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { useAuth } from "@/lib/state/auth";
import { Button, Dialog, FailureLine, Rows } from "@/components/ui";

function useBulletins() {
  const { status } = useAuth();
  const read = useRead(status === "authed" ? bulletinsRead() : null);
  const cmd = useCommand<"dismiss-bulletin">("bulletins", ACCOUNT);
  const dismiss = (b: ServedBulletin) => (
    <Button disabled={cmd.pending !== null} onClick={() => void cmd.run("dismiss-bulletin", () => commands["dismiss-bulletin"]({ bulletin_id: b.id }))}>{cmd.pending !== null ? "Dismissing…" : "Dismiss"}</Button>
  );
  return { bulletins: shownData(read)?.bulletins ?? [], dismiss, failure: cmd.failure };
}

export function BulletinList() {
  const { bulletins, dismiss, failure } = useBulletins();
  if (bulletins.length === 0) return null;
  return (
    <section>
      <h2>From the host</h2>
      <Rows items={bulletins.map((b) => ({ key: b.id, label: b.text, note: fmtDateTime(b.posted_at), act: b.dismissed ? undefined : dismiss(b) }))} />
      <FailureLine failure={failure} />
    </section>
  );
}

export function BulletinPopup() {
  const { bulletins, dismiss, failure } = useBulletins();
  const [closed, setClosed] = useState<ReadonlySet<string>>(new Set());
  const next = bulletins.find((b) => b.pops_up && !b.dismissed && !closed.has(b.id));
  if (!next) return null;
  return (
    <Dialog open title="From the host" onClose={() => setClosed(new Set([...closed, next.id]))} footer={dismiss(next)}>
      <p>{next.text}</p>
      <p className="quiet">{fmtDateTime(next.posted_at)}</p>
      <FailureLine failure={failure} />
    </Dialog>
  );
}
