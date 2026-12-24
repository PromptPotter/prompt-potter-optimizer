import { BulletinPopup } from "@/components/account/Bulletins";
import { AccessGate, ConsentGate, SignInDialog } from "@/components/account/Gates";
import { Studio } from "@/components/studio/Studio";
import { ErrorBoundary } from "@/components/ui";
import { WorkspaceListener } from "@/lib/state/workspace";
import { mount } from "./mount";

mount(
  <ErrorBoundary>
    <WorkspaceListener />
    <Studio />
    <BulletinPopup />
    <AccessGate />
    <ConsentGate />
    <SignInDialog />
  </ErrorBoundary>,
);
