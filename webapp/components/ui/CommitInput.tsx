import {
  createContext,
  useContext,
  useEffect,
  useId,
  useState,
  type ChangeEvent,
  type InputHTMLAttributes,
  type TextareaHTMLAttributes,
} from "react";

type Own = {
  value: string;
  onCommit: (value: string) => void;
  // False keeps the draft on screen uncommitted, marked invalid until it is typed on. Not `accept`: a DOM attribute would merge silently.
  validate?: (draft: string) => boolean;
  // What the form it stands in calls it where its text is refused; its `aria-label` where unsaid.
  called?: string | undefined;
};

// The fields of one form showing text they refuse, by field: what sends the form names them and waits,
// or it would send the last value each took.
export type RefusedFields = ReadonlyMap<string, string>;
type SetRefused = (field: string, called: string | null) => void;
const Refused = createContext<SetRefused | null>(null);
export const RefusedProvider = Refused.Provider;

export function useRefusedFields(): [RefusedFields, SetRefused] {
  const [fields, setFields] = useState<RefusedFields>(new Map());
  const [set] = useState(
    (): SetRefused => (field, called) =>
    setFields((was) => {
      const next = new Map(was);
      if (called === null) next.delete(field);
      else next.set(field, called);
      return next;
    }),
  );
  return [fields, set];
}

/** Which fields hold the form back, by the names it calls them; null where none refuses its text. */
export function refusedLine(fields: RefusedFields): string | null {
  const called = [...new Set(fields.values())];
  if (called.length === 0) return null;
  return `${called.join(", ")}: what is typed there is refused. Correct it or clear it first.`;
}

type Owned = "value" | "onChange" | "onBlur" | "onKeyDown";

type OneLine = Own & Omit<InputHTMLAttributes<HTMLInputElement>, Owned>;
type MultiLine = Own & { rows: number } & Omit<
    TextareaHTMLAttributes<HTMLTextAreaElement>,
    Owned | "rows"
  >;

// Two latches: a caller that rejects a commit keeps its old `value`, so blur alone would re-fire it.
// Enter is asked, so it resends a draft the caller never adopted — a failed commit is retried there.
function useCommitted(
  value: string,
  onCommit: (value: string) => void,
  validate: ((draft: string) => boolean) | undefined,
  called: string,
) {
  const [draft, setDraft] = useState(value);
  const [seen, setSeen] = useState(value);
  const [sent, setSent] = useState(value);
  const [refused, setRefused] = useState<string | null>(null);
  if (value !== seen) {
    setSeen(value);
    setSent(value);
    setDraft(value);
  }
  const shown = refused === draft;
  const field = useId();
  const setRefusedField = useContext(Refused);
  useEffect(() => {
    if (!shown || setRefusedField === null) return;
    setRefusedField(field, called);
    return () => setRefusedField(field, null);
  }, [shown, setRefusedField, field, called]);
  const commit = (asked: boolean) => {
    if (draft === (asked ? value : sent)) return;
    if (validate && !validate(draft)) return setRefused(draft);
    setSent(draft);
    onCommit(draft);
  };
  return {
    commit,
    field: {
      value: draft,
      ...(shown ? { "aria-invalid": true } : {}),
      onBlur: () => commit(false),
      onChange: (e: ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => setDraft(e.target.value),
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

function Line({ value, onCommit, validate, called, ...rest }: OneLine) {
  const { commit, field } = useCommitted(value, onCommit, validate, called ?? rest["aria-label"] ?? "");
  return (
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
  );
}

function Area({ value, onCommit, validate, called, rows, ...rest }: MultiLine) {
  const { field } = useCommitted(value, onCommit, validate, called ?? rest["aria-label"] ?? "");
  return <textarea {...DEFAULTS} {...rest} {...field} rows={rows} />;
}

export function CommitInput(props: OneLine | MultiLine) {
  return "rows" in props ? <Area {...props} /> : <Line {...props} />;
}
