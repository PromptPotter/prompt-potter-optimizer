import { CommitInput, Select } from "@/components/ui";
import { childOf as child, type FieldSchema } from "@/lib/derivations";
import { CAP_AXIS_INFO } from "@/lib/api/types";
import { isCapAxis, parseCapIn } from "@/lib/run-limits";

// `writeOnly`: the value rides Start and is stored nowhere; otherwise it is the draft patch at `path`.
export type Commit = (path: string[], value: unknown, writeOnly: boolean) => void;

type Json = Record<string, unknown>;

// Null clears the key: a blank field is the absent value.
export function setIn<T extends object>(target: T, path: string[], value: unknown): T {
  const [head, ...rest] = path;
  if (head === undefined) return target;
  const out: Json = { ...(target as Json) };
  const next = rest.length > 0 ? setIn((child(target, head) as Json | undefined) ?? {}, rest, value) : value;
  if (next === null || next === undefined) delete out[head];
  else out[head] = next;
  return out as T;
}

// A stored field shows the draft's value, so only a `writeOnly` one starts from the served `default`.
export function writeOnlyDefaults(schema: FieldSchema, writeOnly = false): Json {
  let out: Json = {};
  for (const [key, field] of Object.entries(schema.properties ?? {})) {
    const w = writeOnly || field.writeOnly === true;
    if (field.type === "object") {
      const inner = writeOnlyDefaults(field, w);
      if (Object.keys(inner).length > 0) out = { ...out, [key]: inner };
    } else if (w && field.default !== undefined) out = { ...out, [key]: field.default };
  }
  return out;
}

const INVALID = Symbol("invalid");

// A refused number stays INVALID, so the typed text stays on screen uncommitted.
function parse(field: FieldSchema, text: string, required: boolean, scale: number): unknown {
  const s = text.trim();
  if (s === "") return required ? INVALID : null;
  if (field.type === "integer" || field.type === "number") {
    const cap = parseCapIn(s, {
      integer: field.type === "integer",
      minimum: field.minimum,
      maximum: field.maximum,
      exclusive_minimum: field.exclusiveMinimum,
      scale,
    });
    return "value" in cap ? cap.value : INVALID;
  }
  return field.pattern && !new RegExp(`^(?:${field.pattern})$`).test(s) ? INVALID : s;
}

export function SchemaFields({
  schema,
  values,
  onCommit,
  writeOnly = false,
  wide = false,
}: {
  schema: FieldSchema;
  values: unknown;
  onCommit: Commit;
  writeOnly?: boolean;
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
      writeOnly={writeOnly || field.writeOnly === true}
      wide={wide}
      onCommit={(path, v, w) => onCommit([key, ...path], v, w)}
    />
  ));
}

function SchemaField({
  name,
  field,
  value,
  required,
  writeOnly,
  wide,
  onCommit,
}: {
  name: string;
  field: FieldSchema;
  value: unknown;
  required: boolean;
  writeOnly: boolean;
  wide: boolean;
  onCommit: Commit;
}) {
  const note = field.description ? <small> {field.description}</small> : null;

  if (field.type === "object") {
    const inner = <SchemaFields schema={field} values={value} writeOnly={writeOnly} wide={wide} onCommit={onCommit} />;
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
            placeholder="— pick —"
            options={field.enum.map((v) => ({ value: v, label: v }))}
            onChange={(v) => onCommit([], v, writeOnly)}
          />
        </label>
      </p>
    );
  }

  const integer = field.type === "integer";
  const numeric = integer || field.type === "number";
  // A run cap is typed in its served unit; the wire carries `scale` times it.
  const cap = isCapAxis(name) ? CAP_AXIS_INFO[name] : null;
  const scale = cap ? cap.scale : 1;
  const input = {
    value: typeof value === "number" ? String(value / scale) : text,
    minLength: field.minLength,
    maxLength: field.maxLength,
    required,
    validate: (draft: string) => parse(field, draft, required, scale) !== INVALID,
    onCommit: (draft: string) => onCommit([], parse(field, draft, required, scale), writeOnly),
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
            type={numeric ? "number" : "text"}
            inputMode={integer ? "numeric" : numeric ? "decimal" : undefined}
            step={cap ? cap.step : integer ? 1 : numeric ? "any" : undefined}
            min={field.minimum === undefined ? undefined : field.minimum / scale}
            max={field.maximum === undefined ? undefined : field.maximum / scale}
          />
        )}
      </label>
    </p>
  );
}
