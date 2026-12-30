import { AccessGate } from "@/components/onboarding/AccessGate";
import { AppShell } from "@/components/shell/AppShell";
import { ConsentGate } from "@/components/onboarding/ConsentGate";
import { WelcomeLockoutModal } from "@/components/onboarding/WelcomeLockoutModal";
import { ErrorBoundary } from "@/components/ui";
import { WorkspaceListener } from "@/lib/state/workspace";
import { mount } from "./mount";

mount(
    <ErrorBoundary spared="campaign">
      <WorkspaceListener />
      <AppShell />
      <AccessGate />
      <ConsentGate />
      <WelcomeLockoutModal />
    </ErrorBoundary>,
);
