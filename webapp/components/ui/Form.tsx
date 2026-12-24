import { useId, useState, type ComponentProps, type ReactNode } from "react";
import { cx } from "@/lib/cx";

export function Button({ main, danger, className, ...props }: ComponentProps<"button"> & { main?: boolean; danger?: boolean }) {
  return <button type="button" {...props} className={cx("btn", main === true && "main", danger === true && "danger", className)} />;
}

/** Copies what is on the page. A lazy *text* is read at the press; a clipboard the browser withholds is said. */
export function Copy({ text, children, main }: { text: string | (() => string | Promise<string>); children: ReactNode; main?: boolean }) {
  const [state, setState] = useState<"idle" | "copied" | "refused">("idle");
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(typeof text === "string" ? text : await text());
      setState("copied");
    } catch {
      setState("refused");
    }
    setTimeout(() => setState("idle"), 2000);
  };
  return (
    <Button main={main === true} onClick={() => void copy()} aria-live="polite">
      {state === "copied" ? "Copied" : state === "refused" ? "The browser would not copy" : children}
    </Button>
  );
}

/** One of a few, or some of a few: what is on is filled and says so. */
export function Choice<T extends string>({
  label,
  options,
  value,
  onPick,
  disabled,
}: {
  label: string;
  options: readonly { value: T; label: ReactNode; disabled?: boolean }[];
  value: T | null | ReadonlySet<T>;
  onPick: (value: T) => void;
  disabled?: boolean;
}) {
  const on = (v: T) => (value instanceof Set ? value.has(v) : value === v);
  return (
    <div className="choice" role="group" aria-label={label}>
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          aria-pressed={on(o.value)}
          disabled={disabled === true || o.disabled === true}
          onClick={() => onPick(o.value)}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}

interface FieldProps {
  label: ReactNode;
  hint?: ReactNode;
  value: string;
  /** Sent when the reader is done with it: Enter on one line, or leaving it. A text that did not change sends nothing. */
  onCommit: (value: string) => void;
  /** Why the typed text cannot be sent, or null. */
  check?: (value: string) => string | null;
  rows?: number;
  disabled?: boolean;
  placeholder?: string;
  type?: "text" | "password" | "number" | "email";
  /** Empty again once sent: a secret, a new name. */
  clears?: boolean;
  /** Told of every keystroke, for a form that sends elsewhere. */
  onType?: (value: string) => void;
}

/** The one field: it holds what is typed until it is sent, and lays the served value anew when that moves. */
export function Field({ label, hint, value, onCommit, check, rows, disabled, placeholder, type = "text", clears, onType }: FieldProps) {
  const id = useId();
  const [typed, setTyped] = useState(value);
  const [held, setHeld] = useState(value);
  if (held !== value) {
    setHeld(value);
    setTyped(value);
  }
  const why = typed === value ? null : (check?.(typed) ?? null);
  const commit = () => {
    if (typed === value || why !== null) return;
    onCommit(typed);
    if (clears === true) setTyped("");
  };
  const props = {
    id,
    value: typed,
    disabled,
    placeholder,
    "aria-invalid": why !== null,
    "aria-describedby": `${id}-hint`,
    onBlur: clears === true ? undefined : commit,
    onChange: (e: { target: { value: string } }) => {
      setTyped(e.target.value);
      onType?.(e.target.value);
    },
  };
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      {rows !== undefined ? (
        <textarea {...props} rows={rows} />
      ) : (
        <input
          {...props}
          type={type}
          inputMode={type === "number" ? "decimal" : undefined}
          autoComplete="off"
          spellCheck={false}
          onKeyDown={(e) => {
            if (e.key === "Enter") commit();
          }}
        />
      )}
      {(why !== null || (hint !== undefined && hint !== null && hint !== "")) && (
        <p id={`${id}-hint`} className={why !== null ? "wrong" : "quiet"}>
          {why ?? hint}
        </p>
      )}
    </div>
  );
}

export function Select({
  label,
  hint,
  value,
  options,
  onPick,
  disabled,
}: {
  label: ReactNode;
  hint?: ReactNode;
  value: string;
  options: readonly { value: string; label: string; disabled?: boolean }[];
  onPick: (value: string) => void;
  disabled?: boolean;
}) {
  const id = useId();
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <select id={id} value={value} disabled={disabled} onChange={(e) => onPick(e.target.value)}>
        {options.map((o) => (
          <option key={o.value} value={o.value} disabled={o.disabled}>
            {o.label}
          </option>
        ))}
      </select>
      {hint !== undefined && hint !== null && hint !== "" && <p className="quiet">{hint}</p>}
    </div>
  );
}

export function Tick({ label, checked, onTick, disabled }: { label: ReactNode; checked: boolean; onTick: (on: boolean) => void; disabled?: boolean }) {
  return (
    <label className="tick">
      <input type="checkbox" checked={checked} disabled={disabled} onChange={(e) => onTick(e.target.checked)} />
      <span>{label}</span>
    </label>
  );
}
