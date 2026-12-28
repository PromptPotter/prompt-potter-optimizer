import { useState } from "react";
import { commands, mintCommandId } from "@/lib/api/commands";
import { useCommand } from "@/lib/hooks/useCommand";

/** A paid pass and its Stop, the `cancel` of the command pressed. *on* is the subject it was pressed on: another
 * paints no Stop of it. */
export function useStoppable<V extends string>(verb: V, scope: string | null, on = scope) {
  const cmd = useCommand<V>(verb, scope);
  const stopping = useCommand<"cancel">("cancel", scope);
  const [acting, setActing] = useState<{ on: string | null; id: string } | null>(null);
  const id = acting?.on === on ? acting.id : null;
  return {
    sending: cmd.pending !== null,
    failure: cmd.failure,
    stopping,
    stop: id === null ? null : () => void stopping.run("cancel", () => commands.cancel({ command_id: id })),
    press<R>(send: (commandId: string) => Promise<R>, then?: (r: R) => void) {
      const commandId = mintCommandId();
      setActing({ on, id: commandId });
      void cmd
        .run(verb, () => send(commandId), then)
        .finally(() => setActing((a) => (a?.id === commandId ? null : a)));
    },
  };
}
