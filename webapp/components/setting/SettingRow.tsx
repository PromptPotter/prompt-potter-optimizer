import type { ReactNode } from "react";
import { CommitInput, Switch, ValueList } from "@/components/ui";
import { AuthorMark } from "./AuthorMark";
import { ChangedValue } from "./Changed";
import { cx } from "@/lib/cx";
import { LAYER_SET_BY, type NodeConfigParam } from "@/lib/api/types";
import { fmtValue } from "@/lib/format";
import { settingRefusal, type Setting } from "@/lib/setting";

interface Box {
  type: Setting;
  name: string;
  text: string;
  // What an emptied box means where it stands.
  blank?: string | undefined;
  disabled?: boolean;
  // Marked by a host that holds what is typed whole, for a later press.
  invalid?: boolean;
  asTyped?: boolean;
  required?: boolean;
  maxLength?: number | undefined;
  // A text's box drawn on as many lines.
  rows?: number | undefined;
  className?: string | undefined;
  onCommit: (text: string) => void;
}

// The one widget a value is set in, by its served kind.
export function SettingBox({ type, name, text, blank, disabled = false, invalid, className, rows, onCommit, ...typed }: Box) {
  const { kind, integer, options = [] } = type;
  if (kind === "bool") {
    const on = text === "true";
    const flip = () => onCommit(on ? "false" : "true");
    return <Switch checked={on} label={name} locked={disabled} lockedNote="read-only" onChange={flip} />;
  }
  if (kind === "enum") {
    const values = [...(text ? [text] : []), ...options.filter((o) => o !== text)];
    return <ValueList name={name} values={values} readOnly={disabled} onPick={onCommit} />;
  }
  const field = {
    ...typed,
    value: text,
    disabled,
    // Typed for a later press, its host marks it instead.
    refusal: kind === "number" && !typed.asTyped ? settingRefusal(type) : undefined,
    placeholder: [blank, ...options].filter(Boolean).join(" · ") || undefined,
    "aria-label": name,
    "aria-invalid": invalid ? true : undefined,
    onCommit,
  };
  if (kind === "nested") return <CommitInput rows={6} className={cx(className, "is-structured")} {...field} />;
  if (kind === "list") return <CommitInput rows={1} className={cx(className, "is-list")} {...field} />;
  if (kind === "string" && rows) return <CommitInput rows={rows} className={className} {...field} />;
  // Drawn as text: a `type="number"` hands over "" for what the browser cannot read.
  const mode = kind === "number" ? (integer ? "numeric" : "decimal") : undefined;
  return <CommitInput type="text" inputMode={mode} className={className} {...field} />;
}

const shown = (value: unknown) => (value == null ? undefined : fmtValue(value));

// The value a row stood at beside the one it holds, and who set it; nothing where they are one.
export function SettingChanged({ row, children }: { row: NodeConfigParam; children?: ReactNode }) {
  if (JSON.stringify(row.value) === JSON.stringify(row.declared)) return null;
  const by = LAYER_SET_BY[row.source];
  return (
    <p className="mech-row-default">
      <ChangedValue was={shown(row.declared)} now={shown(row.value)} />
      {by && <AuthorMark by={by} />}
      {children}
    </p>
  );
}

// A place's own look: its element, and the class of each part. The css stays the place's.
export interface SettingLook {
  as: "div" | "label" | "li";
  row?: string;
  // The one line of label and box, where the row's notes stand under it.
  head?: string;
  label?: string;
  box?: string;
  input?: string;
}

export function SettingRow({
  look,
  label,
  unit,
  instead,
  children,
  ...box
}: Omit<Box, "className"> & {
  look: SettingLook;
  label: ReactNode;
  unit?: string;
  // What stands in the box's place: a value its reader may not set, or an axis's own list.
  instead?: ReactNode;
  children?: ReactNode;
}) {
  const value = instead ?? <SettingBox className={look.input} {...box} />;
  const line = (
    <>
      <span className={look.label}>{label}</span>
      {look.box ? (
        // A div: a `ValueList` opens a `Popover`, which is flow content.
        <div className={look.box}>
          {value}
          {unit ? <span className="text-dim-xs">{unit}</span> : null}
        </div>
      ) : (
        value
      )}
    </>
  );
  return (
    <look.as className={look.row}>
      {look.head ? <div className={look.head}>{line}</div> : line}
      {children}
    </look.as>
  );
}
