import { useState, type ReactNode } from "react";
import { failureKind, operatorMessage } from "@/lib/api";
import { COPIED_FLASH_MS, COPY_FAILURE_NOTICE_MS } from "@/lib/cadence";
import { reportIncident } from "@/lib/diagnostics";
import { Button } from "./Button";

// The one clipboard write. A thunk resolves at the press: a payload fetched then must mean that ask, and the
// clipboard takes the pending text at the press itself, or Safari and Firefox refuse it.
export function Copy({
  data,
  children,
  variant = "plain",
  disabled,
}: {
  data: unknown;
  children: ReactNode;
  variant?: "plain" | "default" | "primary";
  disabled?: boolean;
}) {
  const [said, setSaid] = useState<string | null>(null);
  const say = (words: string, ms: number) => {
    setSaid(words);
    window.setTimeout(() => setSaid(null), ms);
  };
  const copy = async () => {
    const text = (async () => {
      const value = typeof data === "function" ? await (data as () => unknown)() : data;
      return typeof value === "string" ? value : JSON.stringify(value, null, 2);
    })();
    try {
      const blob = text.then((t) => new Blob([t], { type: "text/plain" }));
      await navigator.clipboard.write([new ClipboardItem({ "text/plain": blob })]);
      say("Copied", COPIED_FLASH_MS);
    } catch {
      // The payload's own failure says why; else the clipboard refused.
      const why = await text.then(
        () => null,
        (e: unknown) => e ?? new Error("The copy's payload failed."),
      );
      if (why !== null) reportIncident(why, { surface: "copy" });
      say(why === null ? "The clipboard refused the copy." : operatorMessage(why, failureKind(why)), COPY_FAILURE_NOTICE_MS);
    }
  };
  return (
    <Button variant={variant} disabled={disabled} onClick={() => void copy()}>
      <span role="status">{said ?? children}</span>
    </Button>
  );
}
