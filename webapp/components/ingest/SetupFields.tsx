import type { DraftPatch, SetupGroup, SetupRow } from "@/lib/api/types";
import { capText, settingRefusal, settingText, settingValue } from "@/lib/setting";
import { SettingRow, type SettingLook } from "@/components/setting/SettingRow";
import { Select } from "@/components/ui";

type Setup = SetupRow | SetupGroup;

// The draft patch at `path`.
export type Commit = (path: string[], value: unknown) => void;

// The draft patch setting one stored field; null is the clear, since a key left out would keep it.
export const patchAt = (path: string[], value: unknown): DraftPatch =>
  path.reduceRight<unknown>((inner, key) => ({ [key]: inner }), value) as DraftPatch;

const LOOK: SettingLook = { as: "label" };

const noteOf = (of: Setup) => (of.description ? <small> {of.description}</small> : null);

// `wide`: text boxes as tall as what they hold, an expression read whole.
export function SetupFields({ rows, onCommit, wide = false }: { rows: Setup[]; onCommit: Commit; wide?: boolean }) {
  return rows.map((row) => {
    const note = noteOf(row);
    if ("path" in row) return <SetupField key={row.path.join(".")} row={row} wide={wide} onCommit={onCommit} />;
    const inner = (
      <>
        <SetupFields rows={row.rows} wide={wide} onCommit={onCommit} />
        {note ? <p>{note}</p> : null}
      </>
    );
    return row.folded === null ? (
      <fieldset key={row.title}>
        <legend>{row.title}</legend>
        {inner}
      </fieldset>
    ) : (
      <details key={row.title}>
        <summary>
          {row.title}: {row.folded}
        </summary>
        {inner}
      </details>
    );
  });
}

function SetupField({ row, wide, onCommit }: { row: SetupRow; wide: boolean; onCommit: Commit }) {
  const { title, unit, clears, blank } = row;
  const text = settingText(row, row.value);
  const words = unit ? `${title} (${unit})` : title;
  const set = (value: unknown) => onCommit(row.path, value);
  return (
    <p>
      <SettingRow
        look={LOOK}
        type={row}
        name={words}
        label={
          <>
            {words}
            {noteOf(row)}{" "}
          </>
        }
        text={text}
        required={row.required}
        maxLength={row.max_length ?? undefined}
        refusal={unit ? settingRefusal(row) : undefined}
        rows={wide ? Math.max(1, Math.ceil(text.length / 60)) : undefined}
        // One line of text, however many it is drawn on.
        onCommit={(typed) => set(settingValue(row, typed.trim().replace(/\s*\n\s*/g, " ")) ?? blank)}
        instead={
          row.kind === "enum" ? (
            <Select
              value={text}
              {...(clears === null ? { placeholder: "— pick —" } : {})}
              options={[...(clears === null ? [] : [["", clears]]), ...row.options.map((o) => [o, o])].map(
                ([value = "", label = ""]) => ({ value, label }),
              )}
              onChange={(v) => set(v === "" ? null : v)}
            />
          ) : undefined
        }
      />
    </p>
  );
}

function answers(row: Setup): string[] {
  if (!("path" in row)) {
    if (row.folded !== null) return [`${row.title} ${row.folded}`];
    const inner = row.rows.flatMap(answers);
    // A blank group reads as what its served description says a blank binds.
    return inner.length > 0 || !row.description ? inner : [row.description];
  }
  const { value, title, unit } = row;
  if (typeof value === "number") return [`${title} ${unit ? capText(row, value) : value}`];
  return typeof value === "string" && value !== "" ? [value] : [];
}

// One line naming a step's current answer, in its rows' own order and words.
export const stepAnswer = (rows: Setup[]): string => rows.flatMap(answers).join(" · ");
