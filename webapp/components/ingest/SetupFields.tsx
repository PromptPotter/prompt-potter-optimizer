import type { DraftPatch, SetupGroup, SetupRow } from "@/lib/api/types";
import { settingText, settingValue } from "@/lib/setting";
import { SettingRow, type SettingLook } from "@/components/setting/SettingRow";
import { Select, Term } from "@/components/ui";

type Setup = SetupRow | SetupGroup;

// The draft patch at `path`.
export type Commit = (path: string[], value: unknown) => void;

// The draft patch setting one stored field; null is the clear, since a key left out would keep it.
export const patchAt = (path: string[], value: unknown): DraftPatch =>
  path.reduceRight<unknown>((inner, key) => ({ [key]: inner }), value) as DraftPatch;

export const LOOK: SettingLook = { as: "label" };

const noteOf = (of: Setup) => (of.description ? <small> {of.description}</small> : null);

interface Held {
  onCommit: Commit;
  // Text boxes as tall as what they hold, an expression read whole.
  wide?: boolean;
  // What Start would cost, by the path of the setting it is about.
  about?: Record<string, string> | undefined;
}

export function SetupFields({ rows, ...held }: Held & { rows: Setup[] }) {
  return rows.map((row) => {
    const note = noteOf(row);
    if ("path" in row) return <SetupField key={row.path.join(".")} row={row} {...held} />;
    const inner = (
      <>
        <SetupFields rows={row.rows} {...held} />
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

function SetupField({ row, wide, about, onCommit }: Held & { row: SetupRow }) {
  const { title, unit, clears, blank } = row;
  const text = settingText(row, row.value);
  const words = unit ? `${title} (${unit})` : title;
  const said = about?.[row.path.join(".")];
  const set = (value: unknown) => onCommit(row.path, value);
  return (
    <p>
      <SettingRow
        look={LOOK}
        type={row}
        name={words}
        label={
          <>
            {said ? <Term content={said}>{words}</Term> : words}
            {noteOf(row)}{" "}
          </>
        }
        text={text}
        blank={row.stands}
        required={row.required}
        maxLength={row.max_length ?? undefined}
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

// One line naming a step's current answer, in its rows' own order and words.
export const stepAnswer = (rows: Setup[]): string =>
  rows.map((row) => ("path" in row && typeof row.value === "string" ? row.value : "")).filter(Boolean).join(" · ");
