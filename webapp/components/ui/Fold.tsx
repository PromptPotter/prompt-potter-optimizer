import { useState, type ReactNode } from "react";

// One press deeper: its line says what is inside and how it stands; the inside mounts on the first press.
export function Fold({
  title,
  glance,
  open: start = false,
  children,
}: {
  title: ReactNode;
  glance?: ReactNode;
  open?: boolean;
  children: ReactNode;
}) {
  const [open, setOpen] = useState(start);
  const [seen, setSeen] = useState(start);
  return (
    <details
      className="fold"
      open={open}
      onToggle={(e) => {
        setOpen(e.currentTarget.open);
        if (e.currentTarget.open) setSeen(true);
      }}
    >
      <summary>
        <span>{title}</span>
        {glance != null && glance !== "" && <small>{glance}</small>}
      </summary>
      {seen && <div className="fold-in">{children}</div>}
    </details>
  );
}
