import { AccessGate } from "@/components/onboarding/AccessGate";
import { App } from "@/components/desk/App";
import { ConsentGate } from "@/components/onboarding/ConsentGate";
import { WelcomeLockoutModal } from "@/components/onboarding/WelcomeLockoutModal";
import { ErrorBoundary } from "@/components/ui";
import { WorkspaceListener } from "@/lib/state/workspace";
import { mount } from "./mount";

mount(
    <ErrorBoundary>
      <WorkspaceListener />
      <App />
      <AccessGate />
      <ConsentGate />
      <WelcomeLockoutModal />
    </ErrorBoundary>,
);
