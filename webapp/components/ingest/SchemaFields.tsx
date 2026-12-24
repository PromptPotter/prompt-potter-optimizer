import { CommitInput, Select } from "@/components/ui";
import { childOf as child, type FieldSchema } from "@/lib/derivations";
import { CAP_AXIS_INFO, type DraftPatch } from "@/lib/api/types";
import { isCapAxis, parseCapIn } from "@/lib/run-limits";

// `writeOnly`: the value rides Start and is stored nowhere; otherwise it is the draft patch at `path`.
export type Commit = (path: string[], value: unknown, writeOnly: boolean) => void;

type Json = Record<string, unknown>;

// The draft patch setting one stored field. A blank is sent as the field's served `blank`, else as null, which
// drops the draft's own value: a key left out would keep it.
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

const INVALID = Symbol("invalid");

// A refused number stays INVALID, so the typed text stays on screen uncommitted.
function parse(field: FieldSchema, text: string, required: boolean, scale: number): unknown {
  const s = text.trim();
  if (s === "") return required ? INVALID : (field.blank ?? null);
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
}: {
  schema: FieldSchema;
  values: unknown;
  onCommit: Commit;
  writeOnly?: boolean;
}) {
  return Object.entries(schema.properties ?? {}).map(([key, field]) => (
    <SchemaField
      key={key}
      name={key}
      field={field}
      value={child(values, key)}
      required={schema.required?.includes(key) ?? false}
      writeOnly={writeOnly || field.writeOnly === true}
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
  onCommit,
}: {
  name: string;
  field: FieldSchema;
  value: unknown;
  required: boolean;
  writeOnly: boolean;
  onCommit: Commit;
}) {
  const note = field.description ? <span className="field-note">{field.description}</span> : null;

  if (field.type === "object") {
    const inner = <SchemaFields schema={field} values={value} writeOnly={writeOnly} onCommit={onCommit} />;
    // An untitled object only nests the patch; it draws no box of its own.
    return field.title ? (
      <fieldset>
        <legend>{field.title}</legend>
        {inner}
        {note}
      </fieldset>
    ) : (
      inner
    );
  }

  const text = value === undefined || value === null ? "" : String(value);
  if (field.enum) {
    return (
        <label className="field">
          <span className="field-name">{field.title}</span>
          <Select
            value={text}
            placeholder="— pick —"
            options={field.enum.map((v) => ({ value: v, label: v }))}
            onChange={(v) => onCommit([], v, writeOnly)}
          />
          {note}
        </label>
    );
  }

  const integer = field.type === "integer";
  const numeric = integer || field.type === "number";
  // A run cap is typed in its served unit; the wire carries `scale` times it.
  const cap = isCapAxis(name) ? CAP_AXIS_INFO[name] : null;
  const scale = cap ? cap.scale : 1;
  return (
      <label className="field">
        <span className="field-name">{field.title}{cap ? ` (${cap.unit})` : null}</span>
        <CommitInput
          value={typeof value === "number" ? String(value / scale) : text}
          type={numeric ? "number" : "text"}
          inputMode={integer ? "numeric" : numeric ? "decimal" : undefined}
          step={cap ? cap.step : integer ? 1 : numeric ? "any" : undefined}
          min={field.minimum === undefined ? undefined : field.minimum / scale}
          max={field.maximum === undefined ? undefined : field.maximum / scale}
          minLength={field.minLength}
          maxLength={field.maxLength}
          required={required}
          called={field.title}
          validate={(draft) => parse(field, draft, required, scale) !== INVALID}
          onCommit={(draft) => onCommit([], parse(field, draft, required, scale), writeOnly)}
        />
        {note}
      </label>
  );
}
