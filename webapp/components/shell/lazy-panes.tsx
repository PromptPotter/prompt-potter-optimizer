import { lazy, Suspense, type ComponentType } from "react";
import { Loading, Pane } from "@/components/ui";

const PANE_LOADING = (
  <Pane>
    <Loading />
  </Pane>
);

const loads: (() => Promise<unknown>)[] = [];

function lazyPane<P extends object>(load: () => Promise<ComponentType<P>>) {
  loads.push(load);
  const Loaded: ComponentType<P> = lazy(() => load().then((pane) => ({ default: pane })));
  return function Suspended(props: P) {
    return (
      <Suspense fallback={PANE_LOADING}>
        <Loaded {...props} />
      </Suspense>
    );
  };
}

// Every surface that draws a plot, and the chat, files and account panes, loads on first
// use, out of the first-paint chunk.
export const ChatPane = lazyPane(() => import("@/components/chat/ChatPane").then((m) => m.ChatPane));
export const FilesPane = lazyPane(() => import("@/components/files/FilesPane").then((m) => m.FilesPane));
export const AccountView = lazyPane(() => import("@/components/account/AccountView").then((m) => m.AccountView));
export const CandidatesPane = lazyPane(() => import("@/components/candidates/CandidatesPane").then((m) => m.CandidatesPane));
export const SpendPane = lazyPane(() => import("@/components/dashboard/scoring/SpendPane").then((m) => m.SpendPane));

// A miss is swallowed: it resurfaces at the real load, which `ui/ErrorBoundary` owns.
export function preloadLazyPanes(): void {
  for (const load of loads) void load().catch(() => undefined);
}
