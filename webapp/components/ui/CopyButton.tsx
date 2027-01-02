import { useState, type ReactNode } from "react";
import { failureKind, operatorMessage } from "@/lib/api";
import { COPIED_FLASH_MS, COPY_FAILURE_NOTICE_MS } from "@/lib/cadence";
import { cx } from "@/lib/cx";
import { reportIncident } from "@/lib/diagnostics";
import { Button } from "./Button";
import { Icon } from "./icons";
import { MenuCheck } from "./Menu";
import s from "./CopyButton.module.css";

type Payload = { data: unknown };

// The one way to the clipboard: whether it just took a copy, or the sentence a failed one leaves until it lapses.
function useCopy() {
  const [copied, setCopied] = useState(false);
  const [failure, setFailure] = useState<string | null>(null);
  const fail = (message: string) => {
    setFailure(message);
    window.setTimeout(() => setFailure(null), COPY_FAILURE_NOTICE_MS);
  };
  const copy = async (payload: unknown) => {
    // A thunk resolves at click, not render: a payload stamping "captured: …" must mean the ask.
    // It may be async (a served serialization is fetched at the click that asks for it), so the
    // clipboard takes the pending text at the click itself: a write after the fetch has outlived
    // the click's activation, and Safari and Firefox refuse it.
    const text = (async () => {
      const value = typeof payload === "function" ? await (payload as () => unknown)() : payload;
      return typeof value === "string" ? value : JSON.stringify(value, null, 2);
    })();
    try {
      const blob = text.then((t) => new Blob([t], { type: "text/plain" }));
      await navigator.clipboard.write([new ClipboardItem({ "text/plain": blob })]);
      setCopied(true);
      window.setTimeout(() => setCopied(false), COPIED_FLASH_MS);
    } catch {
      // The payload's own failure says why; else the clipboard refused.
      const why = await text.then(
        () => null,
        (e: unknown) => e ?? new Error("The copy's payload failed."),
      );
      if (why === null) {
        fail("The clipboard refused the copy.");
      } else {
        reportIncident(why, { surface: "copy" });
        fail(operatorMessage(why, failureKind(why)));
      }
    }
  };

  return { copied, failure, copy };
}

export function CopyButton({ data, title = "Copy as JSON", children, disabled }: Payload & { title?: string; children?: ReactNode; disabled?: boolean }) {
  const { copied, failure, copy } = useCopy();
  return (
    <Button
      variant="ghost"
      className={cx(s.copy, children !== undefined && s.text, failure && s.failed)}
      disabled={disabled}
      onClick={() => void copy(data)}
      aria-label={copied ? "Copied" : (failure ?? title)}
      title={failure ?? title}
      role={failure ? "alert" : undefined}
    >
      {failure ? (children ? "Copy failed" : FAIL_ICON) : copied ? (children ? "Copied" : CHECK_ICON) : (children ?? COPY_ICON)}
    </Button>
  );
}

// The same in a menu, which stays open to say how it went.
export function CopyItem({ data, children }: Payload & { children: ReactNode }) {
  const { copied, failure, copy } = useCopy();
  return (
    <MenuCheck on={copied} onClick={() => void copy(data)}>
      {failure ?? children}
    </MenuCheck>
  );
}

const COPY_ICON = (
  <Icon size={14} strokeWidth={2}>
    <rect x="9" y="9" width="13" height="13" rx="2" ry="2" />
    <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
  </Icon>
);

const FAIL_ICON = (
  <Icon size={14} strokeWidth={2.4}>
    <path d="M18 6 6 18M6 6l12 12" />
  </Icon>
);

const CHECK_ICON = (
  <Icon size={14} strokeWidth={2.4}>
    <path d="M20 6 9 17l-5-5" />
  </Icon>
);
