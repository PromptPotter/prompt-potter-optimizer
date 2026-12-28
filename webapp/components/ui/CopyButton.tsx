import { useState, type ReactNode } from "react";
import { failureKind, operatorMessage } from "@/lib/api";
import { COPIED_FLASH_MS, COPY_FAILURE_NOTICE_MS } from "@/lib/cadence";
import { cx } from "@/lib/cx";
import { reportIncident } from "@/lib/diagnostics";
import { Button } from "./Button";
import { Icon } from "./icons";
import { Menu, MenuItem } from "./Menu";
import s from "./CopyButton.module.css";

interface CopyChoice {
  key: string;
  label: string;
  data: unknown;
}

type Props = {
  title?: string;
  children?: ReactNode;
  disabled?: boolean;
} & (
  | { data: unknown; choices?: never }
  | { data?: never; choices: readonly CopyChoice[] }
);

export function CopyButton({ data, title = "Copy as JSON", choices, children, disabled }: Props) {
  const [copied, setCopied] = useState(false);
  // The sentence a failed copy leaves on the control until it lapses; null while none stands.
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

  const face = failure ? (
    children ? (
      "Copy failed"
    ) : (
      FAIL_ICON
    )
  ) : children ? (
    copied ? (
      "Copied"
    ) : (
      children
    )
  ) : copied ? (
    CHECK_ICON
  ) : (
    COPY_ICON
  );
  const stateClass = failure ? s.failed : undefined;

  if (choices && choices.length === 0) return null;

  const only = choices?.length === 1 ? choices[0] : null;

  if (!choices || only) {
    const name = failure ?? (only ? `${title} — ${only.label}` : title);
    return (
      <Button
        variant="ghost"
        className={cx(s.copy, !!children && s.text, stateClass)}
        disabled={disabled}
        onClick={() => void copy(only ? only.data : data)}
        aria-label={copied ? "Copied" : name}
        title={name}
        role={failure ? "alert" : undefined}
      >
        {face}
      </Button>
    );
  }

  return (
    <Menu
      align="right"
      renderTrigger={({ open, toggle }) => (
        <Button
          variant="ghost"
          className={cx(s.copy, !!children && s.text, stateClass)}
          disabled={disabled}
          onClick={toggle}
          aria-haspopup="menu"
          aria-expanded={open}
          aria-label={copied ? "Copied" : (failure ?? title)}
          title={failure ?? title}
        >
          {face}
        </Button>
      )}
    >
      {({ close }) => (
        <>
          {choices.map((c) => (
            <MenuItem
              key={c.key}
              onClick={() => {
                close();
                void copy(c.data);
              }}
            >
              {c.label}
            </MenuItem>
          ))}
        </>
      )}
    </Menu>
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
