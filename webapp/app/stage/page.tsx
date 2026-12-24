import { Across } from "@/components/studio/Outside";
import { ErrorBoundary } from "@/components/ui";
import { WorkspaceListener } from "@/lib/state/workspace";
import { mount } from "../mount";

mount(
  <ErrorBoundary>
    <WorkspaceListener />
    <Across />
  </ErrorBoundary>,
);
