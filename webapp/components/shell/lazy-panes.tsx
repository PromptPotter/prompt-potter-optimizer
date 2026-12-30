import { lazy, Suspense, useState, type ComponentType } from "react";
import { Loading, Pane } from "@/components/ui";

const PANE_LOADING = (
  <Pane>
    <Loading />
  </Pane>
);

const loads: (() => Promise<unknown>)[] = [];

// One connection's worth at a time, beside the reads of the pane on screen. A miss is swallowed: it
// resurfaces at the real load, which `ui/ErrorBoundary` owns.
async function loadRest(): Promise<void> {
  for (const load of loads) await load().catch(() => undefined);
}

function lazyPane<P extends object>(load: () => Promise<ComponentType<P>>) {
  let loaded: ComponentType<P> | null = null;
  const fetched = async () => (loaded = await load());
  loads.push(fetched);
  const Awaited = lazy(async () => {
    const pane = await fetched();
    void loadRest();
    return { default: pane };
  });
  return function LazyPane(props: P) {
    // Code already here draws at once: a fallback, once drawn, stands 300 ms whatever has landed. Held
    // from the mount, so a pane that waited keeps its state.
    const [Drawn] = useState<ComponentType<P>>(() => loaded ?? Awaited);
    return (
      <Suspense fallback={PANE_LOADING}>
        <Drawn {...props} />
      </Suspense>
    );
  };
}

// Every surface that draws a plot, and the chat, files and account panes, loads out of the first-paint
// chunk: the one opened first, then the rest behind it, so no press waits for code.
export const ChatPane = lazyPane(() => import("@/components/chat/ChatPane").then((m) => m.ChatPane));
export const FilesPane = lazyPane(() => import("@/components/files/FilesPane").then((m) => m.FilesPane));
export const AccountView = lazyPane(() => import("@/components/account/AccountView").then((m) => m.AccountView));
export const CandidatesPane = lazyPane(() => import("@/components/candidates/CandidatesPane").then((m) => m.CandidatesPane));
export const SpendPane = lazyPane(() => import("@/components/dashboard/scoring/SpendPane").then((m) => m.SpendPane));
