import { Component, type ErrorInfo, type ReactNode } from "react";
import { buildIsStale } from "@/lib/api";
import { STORAGE_KEYS } from "@/lib/storage-keys";
import s from "./ErrorBoundary.module.css";

interface Props {
  // What the reader is told is untouched.
  spared: string;
  children: ReactNode;
}

type ReloadOutcome = "reloading" | "already-tried" | "cannot-track";

interface State {
  error: Error | null;
  reload: ReloadOutcome | null;
}

// What a lazy load throws once the old build's chunk (or its CSS) is gone; a failed hover prefetch throws nothing.
const MISSING_CHUNK =
  /dynamically imported module|Importing a module script failed|Unable to preload CSS/i;

// Two faces of one cause: a piece of the old build is gone from disk, or the build read an answer
// another API shaped (its contract is not the server's: `lib/api/client.ts::send`).
function fromStaleBuild(error: Error): boolean {
  return buildIsStale() || MISSING_CHUNK.test(`${error.name} ${error.message}`);
}

// Reload ONCE. A time, not a flag, so a later rebuild heals too without anyone clearing it.
const RELOAD_GUARD_MS = 20_000;

function reloadOnceForStaleBuild(): ReloadOutcome {
  try {
    const stamp = sessionStorage.getItem(STORAGE_KEYS.chunkReloadAt);
    const last = stamp === null ? null : Number(stamp);
    if (last !== null && Number.isFinite(last) && Date.now() - last < RELOAD_GUARD_MS) return "already-tried";
    sessionStorage.setItem(STORAGE_KEYS.chunkReloadAt,String(Date.now()));
  } catch {
    // Storage blocked: the stamp is the only bound, so reloading here would loop. Ask instead.
    return "cannot-track";
  }
  window.location.reload();
  return "reloading";
}

export class ErrorBoundary extends Component<Props, State> {
  override state: State = { error: null, reload: null };

  static getDerivedStateFromError(error: Error): State {
    return { error, reload: null };
  }

  override componentDidCatch(error: Error, info: ErrorInfo): void {
    console.error("[dashboard] render error", error, info.componentStack);
    if (fromStaleBuild(error)) {
      this.setState({ reload: reloadOnceForStaleBuild() });
    }
  }

  override render(): ReactNode {
    const { error, reload } = this.state;
    if (!error) return this.props.children;
    const stale = fromStaleBuild(error);
    const { spared } = this.props;
    return (
      <div role="alert" className={s.panel}>
        <h1 className={s.heading}>
          {stale ? "This tab's build does not match the server" : "The dashboard hit a render error"}
        </h1>
        <p className={s.body}>
          {!stale
            ? `A render error never writes to disk — your ${spared} is untouched. Reloading usually clears it; if it repeats, the console has the component stack.`
            : reload === "already-tried"
              ? `Your ${spared} is untouched. Reloading was tried once and did not clear it: the webapp the server holds is older than the server, or its build is still running. Once it is rebuilt (\`npm run build\` in \`webapp/\`), reload.`
              : `Your ${spared} is untouched — this tab was built against another version of the server. Reload once any build has finished.`}
        </p>
        <pre className={s.detail}>{error.message}</pre>
        <button type="button" className={s.action} onClick={() => window.location.reload()}>
          Reload
        </button>
      </div>
    );
  }
}
