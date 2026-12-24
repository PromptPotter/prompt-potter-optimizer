import { Button } from "@/components/ui";
import { AccountSpend } from "@/components/shell/sidebar/AccountSpend";
import { SidebarContent } from "@/components/shell/sidebar/SidebarContent";
import { WinHead } from "@/components/desk/WinHead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { navigate, useChosen } from "@/lib/state/workspace";

// Every run, what came out first. Following the newest keeps the desk on whichever run is at work.
export function RunsWindow() {
  const chosen = useChosen();
  const { running } = useRegistry();
  return (
    <div className="runs">
      <WinHead>{chosen && running.length > 0 && <Button variant="ghost" className="win-act" onClick={() => navigate(null)}>Follow the newest</Button>}<Button variant="primary" className="win-act" onClick={() => navigate({ draftId: null })}>New run</Button></WinHead>
      <SidebarContent />
      <AccountSpend />
    </div>
  );
}
