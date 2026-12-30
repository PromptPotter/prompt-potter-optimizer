import { CommitInput, Select } from "@/components/ui";
import { childOf as child, type FieldSchema } from "@/lib/derivations";
import { CAP_AXIS_INFO, type DraftPatch } from "@/lib/api/types";
import { capRefusal, isCapAxis, numberInput } from "@/lib/run-limits";

// The draft patch at `path`.
export type Commit = (path: string[], value: unknown) => void;

type Json = Record<string, unknown>;

// The draft patch setting one stored field. A blank is sent as the field's served `blank`, else as null, the clear: a
// key left out would keep it.
export const patchAt = (path: string[], value: unknown): DraftPatch =>
  path.reduceRight<unknown>((inner, key) => ({ [key]: inner }), value) as DraftPatch;

// On the launch form, stored nowhere, null clears the key: a blank field is the absent value.
export function setIn<T extends object>(target: T, path: string[], value: unknown): T {
  const [head, ...rest] = path;
  if (head === undefined) return target;
  const out: Json = { ...(target as Json) };
  const next = rest.length > 0 ? setIn((child(target, head) as Json | undefined) ?? {}, rest, value) : value;
  if (next === null || next === undefined) delete out[head];
  else out[head] = next;
  return out as T;
}

// A number the text does not spell goes as typed: the server says what it should be.
function parse(field: FieldSchema, text: string, scale: number): unknown {
  const s = text.trim();
  if (s === "") return field.blank ?? null;
  const n = field.type === "string" ? NaN : Number(s) * scale;
  return Number.isFinite(n) ? n : s;
}

export function SchemaFields({
  schema,
  values,
  onCommit,
  wide = false,
}: {
  schema: FieldSchema;
  values: unknown;
  onCommit: Commit;
  // Text fields as tall as what they hold: an expression, read whole.
  wide?: boolean;
}) {
  return Object.entries(schema.properties ?? {}).map(([key, field]) => (
    <SchemaField
      key={key}
      name={key}
      field={field}
      value={child(values, key)}
      required={schema.required?.includes(key) ?? false}
      wide={wide}
      onCommit={(path, v) => onCommit([key, ...path], v)}
    />
  ));
}

function SchemaField({
  name,
  field,
  value,
  required,
  wide,
  onCommit,
}: {
  name: string;
  field: FieldSchema;
  value: unknown;
  required: boolean;
  wide: boolean;
  onCommit: Commit;
}) {
  const note = field.description ? <small> {field.description}</small> : null;

  if (field.type === "object") {
    const inner = <SchemaFields schema={field} values={value} wide={wide} onCommit={onCommit} />;
    if (field.folded !== undefined) {
      return (
        <details>
          <summary>
            {field.title}: {field.folded}
          </summary>
          {inner}
          {note ? <p>{note}</p> : null}
        </details>
      );
    }
    // An untitled object only nests the patch; it draws no box of its own.
    return field.title ? (
      <fieldset>
        <legend>{field.title}</legend>
        {inner}
        {note ? <p>{note}</p> : null}
      </fieldset>
    ) : (
      inner
    );
  }

  const text = value === undefined || value === null ? "" : String(value);
  if (field.enum) {
    return (
      <p>
        <label>
          {field.title}
          {note}{" "}
          <Select
            value={text}
            {...(field.clears === undefined ? { placeholder: "— pick —" } : {})}
            options={[
              ...(field.clears === undefined ? [] : [{ value: "", label: field.clears }]),
              ...field.enum.map((v) => ({ value: v, label: v })),
            ]}
            onChange={(v) => onCommit([], v === "" ? null : v)}
          />
        </label>
      </p>
    );
  }

  const integer = field.type === "integer";
  // A run cap is typed in its served unit; the wire carries `scale` times it.
  const cap = isCapAxis(name) ? CAP_AXIS_INFO[name] : null;
  const scale = cap ? cap.scale : 1;
  const input = {
    value: typeof value === "number" ? String(value / scale) : text,
    minLength: field.minLength,
    maxLength: field.maxLength,
    required,
    refusal: cap
      ? capRefusal({ integer, minimum: field.minimum, exclusive_minimum: field.exclusiveMinimum, scale })
      : undefined,
    onCommit: (draft: string) => onCommit([], parse(field, draft, scale)),
  };
  return (
    <p>
      <label>
        {field.title}
        {cap ? ` (${cap.unit})` : null}
        {note}{" "}
        {wide && field.type === "string" ? (
          // One line of text, however many it is drawn on.
          <CommitInput
            {...input}
            rows={Math.max(1, Math.ceil(text.length / 60))}
            onCommit={(draft) => input.onCommit(draft.replace(/\s*\n\s*/g, " "))}
          />
        ) : (
          <CommitInput
            {...input}
            {...(integer || field.type === "number" ? numberInput({ integer }) : { type: "text" })}
          />
        )}
      </label>
    </p>
  );
}
