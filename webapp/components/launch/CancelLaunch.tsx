import { Button, FailureLine } from "@/components/ui";
import { ACCOUNT, commands } from "@/lib/api";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";

// The reader's own waiting launch withdrawn by its job id, wherever it is looked at: nothing ran, nothing was spent.
export function CancelLaunch({ jobId }: { jobId: string }) {
  const cmd = useCommand<"cancel">("queue", ACCOUNT);
  if (!useFiles("account")("cancel-queued")) return null;
  return (
    <>
      <Button
        disabled={cmd.pending !== null}
        onClick={() => void cmd.run("cancel", () => commands["cancel-queued"]({ job_id: jobId }))}
      >
        {cmd.pending !== null ? "Cancelling…" : "Cancel"}
      </Button>
      <FailureLine failure={cmd.failure} />
    </>
  );
}
