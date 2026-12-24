import { Button } from "@/components/ui";
import { AccountSpend } from "@/components/shell/sidebar/AccountSpend";
import { SidebarContent } from "@/components/shell/sidebar/SidebarContent";
import { WinHead } from "@/components/desk/WinHead";
import { navigate } from "@/lib/state/workspace";

export function RunsWindow() {
  return (
    <div className="runs">
      <WinHead><Button variant="primary" className="win-act" onClick={() => navigate({ draftId: null })}>New run</Button></WinHead>
      <SidebarContent />
      <AccountSpend />
    </div>
  );
}
