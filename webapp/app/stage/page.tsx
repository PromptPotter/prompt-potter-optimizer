import { Stage } from "@/components/stage/Stage";
import { ErrorBoundary } from "@/components/ui";
import { WorkspaceListener } from "@/lib/state/workspace";
import { mount } from "../mount";

mount(
  <ErrorBoundary>
    <WorkspaceListener />
    <Stage />
  </ErrorBoundary>,
);
