import { useState } from "react";
import { commands } from "@/lib/api";
import type { HierarchyResponse } from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { Button, Dialog, FailureLine, Term } from "@/components/ui";

// A run set aside whole: its words and Delete are all this release has of it.
export function OlderRunRow({ run }: { run: HierarchyResponse["unreadable"][number] }) {
  const cmd = useCommand<"delete">("campaign-menu", run.campaign_id);
  const [confirming, setConfirming] = useState(false);
  const files = useFiles("account");
  const runDelete = () => {
    setConfirming(false);
    void cmd.run("delete", () => commands["delete-campaign"]({ campaign_id: run.campaign_id, keep_results: false }));
  };
  return (
    <div className="sidebar-tree-note note-empty">
      <Term content={run.fault}>
        <span>{run.campaign_id} older release</span>
      </Term>{" "}
      {files("delete-campaign") && (
        <button
          type="button"
          className="quiet-btn campaign-menu-danger"
          disabled={cmd.pending !== null}
          aria-label={`Delete ${run.campaign_id}`}
          onClick={() => setConfirming(true)}
        >
          Delete
        </button>
      )}
      <FailureLine failure={cmd.failure} className="campaign-menu-err" />
      <Dialog
        open={confirming}
        title={`Delete "${run.campaign_id}"?`}
        onClose={() => setConfirming(false)}
        footer={
          <>
            <Button onClick={() => setConfirming(false)}>Cancel</Button>
            <Button variant="danger" onClick={runDelete}>
              Delete
            </Button>
          </>
        }
      >
        <p>{run.fault}</p>
        <p>Its folder goes for good. What it spent stays on your account.</p>
      </Dialog>
    </div>
  );
}
