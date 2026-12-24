import type { ButtonHTMLAttributes } from "react";
import { cx } from "@/lib/cx";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  // One primary a place; `plain` is text that acts; `icon` a bare mark, named by its `aria-label`.
  variant?: "default" | "primary" | "danger" | "plain" | "icon";
}

export function Button({ variant = "default", className, type = "button", ...rest }: Props) {
  return <button type={type} className={cx("btn", variant !== "default" && `is-${variant}`, className)} {...rest} />;
}

// A command and why it cannot be pressed: the reason stands beside it, never behind a pointer.
export function Act({ why, note, ...rest }: Props & { why?: string | null | undefined; note?: string | null | undefined }) {
  return (
    <span className="act">
      <Button {...rest} disabled={rest.disabled === true || !!why} />
      {(why ?? note) && <small>{why ?? note}</small>}
    </span>
  );
}
