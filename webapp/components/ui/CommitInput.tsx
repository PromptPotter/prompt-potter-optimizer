import {
  useRef,
  useState,
  type ChangeEvent,
  type InputHTMLAttributes,
  type TextareaHTMLAttributes,
} from "react";
import { askedBy } from "@/lib/asker";
import { Said } from "./Said";

type Own = {
  value: string;
  onCommit: (value: string) => void;
  // Why a text no server is asked about is refused, which puts the box back to `value`; the server says its own.
  refusal?: ((draft: string) => string | null) | undefined;
  required?: boolean | undefined;
  // Each keystroke is handed on, to a host that keeps the text itself and asks for its offer before a press leaves the box.
  asTyped?: boolean | undefined;
};

type Owned = "value" | "onChange" | "onBlur" | "onKeyDown";

type OneLine = Own & Omit<InputHTMLAttributes<HTMLInputElement>, Owned>;
type MultiLine = Own & { rows: number } & Omit<
    TextareaHTMLAttributes<HTMLTextAreaElement>,
    Owned | "rows"
  >;

// Edits refused on this page so far.
let refusals = 0;

/** A button's press, dropped where the same press left a box whose text was refused: it would send another value. */
export function usePress(act: () => void) {
  const at = useRef<number | null>(null);
  const mark = () => {
    at.current = refusals;
  };
  return {
    onPointerDown: mark,
    onKeyDown: mark,
    onClick: () => {
      const dropped = at.current !== null && at.current !== refusals;
      at.current = null;
      if (!dropped) act();
    },
  };
}

const intoView = (note: HTMLElement | null) => note?.scrollIntoView({ block: "nearest" });

// `sent` is what a caller has not adopted: blur never re-fires it, Enter is asked, so it does.
function useCommitted<E extends HTMLElement>({ value, onCommit, refusal, required, asTyped = false }: Own) {
  // Null shows `value`, what runs.
  const [draft, setDraft] = useState<string | null>(null);
  const [seen, setSeen] = useState(value);
  const [sent, setSent] = useState<string | null>(null);
  const [why, setWhy] = useState<string | null>(null);
  const box = useRef<E>(null);
  if (value !== seen) {
    setSeen(value);
    setSent(null);
    // Typed past a send in flight, the text is newer than its answer.
    if (sent === null || draft === sent) setDraft(null);
  }
  const refuse = (said: string) => {
    refusals += 1;
    setDraft(null);
    setSent(null);
    setWhy(said);
    return box.current !== null;
  };
  const commit = (asked: boolean, text = draft ?? value) => {
    if (text === (asked ? value : (sent ?? value))) return;
    const off = required && text.trim() === "" ? "it may not be blank" : refusal?.(text);
    if (off) {
      refuse(`Not set: ${off}.`);
      return;
    }
    setSent(text);
    askedBy(refuse, () => onCommit(text));
  };
  return {
    commit,
    note:
      why === null ? null : (
        <span ref={intoView} role="alert" className="commit-note">
          <Said tone="warn" label={why} />
        </span>
      ),
    field: {
      ref: box,
      value: draft ?? value,
      onBlur: () => commit(false),
      onChange: (e: ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
        setDraft(e.target.value);
        setWhy(null);
        if (asTyped) commit(false, e.target.value);
      },
    },
  };
}

// Defaults a caller may override: a key or a password field asks the browser for its own.
const DEFAULTS = { spellCheck: false, autoComplete: "off" } as const;

// A range commits on release too, so a drag is one commit.
const released = (commit: (asked: boolean) => void) => ({
  onPointerUp: () => commit(false),
  onKeyUp: () => commit(false),
});

function Line({ value, onCommit, refusal, asTyped, ...rest }: OneLine) {
  const { required } = rest;
  const { commit, field, note } = useCommitted<HTMLInputElement>({ value, onCommit, refusal, required, asTyped });
  return (
    <>
      <input
        {...DEFAULTS}
        {...rest}
        {...field}
        {...(rest.type === "range" ? released(commit) : {})}
        onKeyDown={(e) => {
          if (e.key !== "Enter") return;
          e.preventDefault();
          commit(true);
        }}
      />
      {note}
    </>
  );
}

function Area({ value, onCommit, refusal, asTyped, rows, ...rest }: MultiLine) {
  const { required } = rest;
  const { field, note } = useCommitted<HTMLTextAreaElement>({ value, onCommit, refusal, required, asTyped });
  return (
    <>
      <textarea {...DEFAULTS} {...rest} {...field} rows={rows} />
      {note}
    </>
  );
}

export function CommitInput(props: OneLine | MultiLine) {
  return "rows" in props ? <Area {...props} /> : <Line {...props} />;
}
