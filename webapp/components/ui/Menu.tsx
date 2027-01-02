import { createContext, useContext, type ReactNode } from "react";
import { cx } from "@/lib/cx";
import { Button } from "./Button";
import { IconMore } from "./icons";
import { Popover } from "./Popover";
import s from "./Menu.module.css";

// A pick closes the menu it stands in; what is switched in it leaves it open.
const Close = createContext(() => {});

export function Menu({
  renderTrigger,
  align = "right",
  children,
}: {
  renderTrigger: (args: { open: boolean; toggle: () => void }) => ReactNode;
  align?: "left" | "right";
  children: ReactNode;
}) {
  return (
    <Popover align={align} renderTrigger={renderTrigger}>
      {({ close }) => (
        <div className={s.menu} role="menu">
          <Close value={close}>{children}</Close>
        </div>
      )}
    </Popover>
  );
}

// What else can be done with what its head names, behind the one ⋯ there.
export function MoreMenu({ of, children }: { of: string; children: ReactNode }) {
  return (
    <Menu
      renderTrigger={({ open, toggle }) => (
        <Button variant="ghost" aria-label={`More of ${of}`} aria-haspopup="menu" aria-expanded={open} onClick={toggle}>
          <IconMore />
        </Button>
      )}
    >
      {children}
    </Menu>
  );
}

export function MenuItem({
  onClick,
  disabled,
  children,
}: {
  onClick: () => void;
  disabled?: boolean;
  children: ReactNode;
}) {
  const close = useContext(Close);
  return (
    <button
      type="button"
      role="menuitem"
      className={s.item}
      disabled={disabled}
      onClick={() => {
        close();
        onClick();
      }}
    >
      <span className={s.check} aria-hidden="true" />
      <span className={s.label}>{children}</span>
    </button>
  );
}

export function MenuCheck({
  on,
  onClick,
  disabled,
  children,
}: {
  on: boolean;
  onClick: () => void;
  disabled?: boolean;
  children: ReactNode;
}) {
  return (
    <button
      type="button"
      role="menuitemcheckbox"
      aria-checked={on}
      className={cx(s.item, on && s.on)}
      disabled={disabled}
      onClick={onClick}
    >
      <span className={s.check} aria-hidden="true">{on ? "✓" : ""}</span>
      <span className={s.label}>{children}</span>
    </button>
  );
}

export function MenuGroup({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className={s.group} role="group" aria-label={label}>
      <span className={s.groupLabel}>{label}</span>
      {children}
    </div>
  );
}

export function MenuRadioGroup<T extends string>({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: T;
  options: readonly { value: T; label: string; heading?: never }[] | readonly {
    value?: T;
    label?: string;
    heading?: string;
  }[];
  onChange: (v: T) => void;
}) {
  return (
    <MenuGroup label={label}>
      {options.map((o, i) =>
        o.heading ? (
          <span key={`h${i}`} className={s.heading}>{o.heading}</span>
        ) : (
          <button
            key={o.value}
            type="button"
            role="menuitemradio"
            aria-checked={value === o.value}
            className={cx(s.item, s.sub, value === o.value && s.on)}
            onClick={() => onChange(o.value as T)}
          >
            <span className={s.check} aria-hidden="true">{value === o.value ? "✓" : ""}</span>
            <span className={s.label}>{o.label}</span>
          </button>
        ),
      )}
    </MenuGroup>
  );
}

export function MenuSep() {
  return <span className={s.sep} role="separator" />;
}
