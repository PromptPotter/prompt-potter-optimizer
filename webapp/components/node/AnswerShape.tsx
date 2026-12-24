// The shape a node answers in: read as served, or written field by field where its host may author it.

import type { NodeOutputSchema } from "@/lib/api/types";
import { Button, Check, CommitInput, Rows, Select } from "@/components/ui";

type Schema = Record<string, unknown>;
type Fields = (readonly [string, Schema])[];

const asObj = (v: unknown): Schema => (v !== null && typeof v === "object" && !Array.isArray(v) ? (v as Schema) : {});
const str = (v: unknown): string => (typeof v === "string" ? v : "");
const fieldsOf = (o: Schema): Fields => Object.entries(asObj(o.properties)).map(([k, v]) => [k, asObj(v)] as const);
// The server says each field and closes each object.
const withFields = (o: Schema, fields: Fields): Schema => ({ ...o, type: "object", properties: Object.fromEntries(fields) });
const leaf = (type: string): Schema => ({ type, description: "" });

function retyped(field: Schema, type: string): Schema {
  const description = str(field.description);
  if (type === "array") return { type, description, items: { type: "string" } };
  if (type === "object") return { ...withFields({}, [["field", leaf("string")]]), description };
  return { type, description };
}

function freshName(taken: readonly string[]): string {
  let i = taken.length + 1;
  while (taken.includes(`field_${i}`)) i += 1;
  return `field_${i}`;
}

// A list's `items` adds no path segment.
function branchOf(field: Schema): Schema | undefined {
  const holder = field.type === "array" ? asObj(field.items) : field;
  return holder.type === "object" ? holder : undefined;
}

function withChild(field: Schema): Schema {
  const branch = branchOf(field);
  const kids = branch ? fieldsOf(branch) : [];
  const next = withFields(branch ?? {}, [...kids, [freshName(kids.map(([k]) => k)), leaf("string")]]);
  return field.type === "array" ? { ...field, items: next } : { ...next, description: str(field.description) };
}

interface Author {
  types: readonly string[];
  locks: Record<string, boolean>;
  onLock: ((path: string, locked: boolean) => void) | undefined;
}

function FieldList({ of, prefix, answers, onAnswer, onChange, ...author }: Author & { of: Schema; prefix: string; answers?: readonly string[] | undefined; onAnswer?: (name: string) => void; onChange: (next: Schema, answers?: string[]) => void }) {
  const fields = fieldsOf(of);
  const names = fields.map(([k]) => k);
  const put = (i: number, entry: readonly [string, Schema]) => fields.map((f, j) => (j === i ? entry : f));
  return (
    <ul>
      {fields.map(([name, field], i) => {
        const path = prefix + name;
        const type = str(field.type) || "string";
        const branch = branchOf(field);
        const locked = author.locks[path];
        const own = (next: Schema) => onChange(withFields(of, put(i, [name, next])));
        return (
          <li key={name} className="part">
            <div className="field-row">
              <CommitInput
                value={name}
                aria-label="Field name"
                validate={(d) => {
                  const to = d.trim();
                  return to !== "" && !to.includes(".") && (to === name || !names.includes(to));
                }}
                onCommit={(d) => {
                  const to = d.trim();
                  if (to !== name) onChange(withFields(of, put(i, [to, field])), answers?.includes(name) ? answers.map((a) => (a === name ? to : a)) : undefined);
                }}
              />
              <Select aria-label={`${name}'s type`} value={type} options={[...new Set([type, ...author.types])].map((t) => ({ value: t, label: t }))} onChange={(t) => own(retyped(field, t))} />
            </div>
            <CommitInput rows={2} value={str(field.description)} placeholder="What the model writes here" aria-label={`What ${name} holds`} onCommit={(d) => own({ ...field, description: d })} />
            <div className="ticks">
              {onAnswer && <Check checked={answers?.includes(name) === true} onChange={() => onAnswer(name)}>This is the answer</Check>}
              {author.onLock && locked !== undefined && <Check checked={!locked} onChange={(on) => author.onLock?.(path, !on)}>The search may reword it</Check>}
            </div>
            <div className="acts">
              <Button variant="plain" onClick={() => own(withChild(field))}>Add a field inside</Button>
              {fields.length > 1 && <Button variant="plain" onClick={() => onChange(withFields(of, fields.filter((_, j) => j !== i)))}>Remove {name}</Button>}
            </div>
            {branch && <div className="path"><FieldList of={branch} prefix={`${path}.`} onChange={(next) => own(type === "array" ? { ...field, items: next } : next)} {...author} /></div>}
          </li>
        );
      })}
    </ul>
  );
}

// Reasoning first, so it is in context before the answer.
const STARTER = withFields({}, [["reasoning", leaf("string")], ["answer", leaf("string")]]);

export function ShapeEditor({ schema, answers, onChange, ...author }: Author & { schema: Schema | undefined; answers: readonly string[] | undefined; onChange: (next: Schema, answers?: string[]) => void }) {
  if (!schema) return <Button onClick={() => onChange(STARTER)}>Ask for named fields instead of free text</Button>;
  const names = fieldsOf(schema).map(([k]) => k);
  return (
    <>
      <FieldList
        of={schema}
        prefix=""
        answers={answers}
        // The answers keep the shape's order, and the last one stays.
        onAnswer={(name) => {
          const held = answers ?? [];
          const next = held.includes(name) ? held.filter((a) => a !== name) : [...held, name];
          if (next.length > 0) onChange(schema, names.filter((n) => next.includes(n)));
        }}
        onChange={onChange}
        {...author}
      />
      <Button onClick={() => onChange(withFields(schema, [...fieldsOf(schema), [freshName(names), leaf("string")]]))}>Add a field</Button>
    </>
  );
}

export function Shape({ schema }: { schema: NodeOutputSchema | null | undefined }) {
  if (!schema || schema.contract.length === 0) return <p className="quiet">It answers in free text, and the answer is read out of it.</p>;
  return (
    <Rows
      items={schema.contract.map((f) => ({
        key: f.path,
        label: <span className="mono">{" ".repeat(f.depth * 2)}{f.name}</span>,
        value: [f.type, f.limit].filter(Boolean).join(" "),
        note: [f.description, f.enums.length > 0 ? `one of ${f.enums.join(", ")}` : "", f.required ? "" : "may be left out"].filter(Boolean).join(" · "),
      }))}
    />
  );
}
