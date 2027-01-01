import type { ReactNode } from "react";
import { cx } from "@/lib/cx";
import { cssPct } from "@/lib/format";

export function Meter({ share, warn = false }: { share: number; warn?: boolean }) {
  return (
    <span className={cx("account-meter", warn && "warn")} aria-hidden="true">
      <span className="account-meter-fill" style={{ width: cssPct(share) }} />
    </span>
  );
}

export function AccountSection({
  title,
  lede,
  aside,
  children,
}: {
  title: string;
  lede?: ReactNode;
  aside?: ReactNode;
  children?: ReactNode;
}) {
  return (
    <section className="account-section">
      <header className="account-section-head">
        <div className="account-section-titles">
          <h4>{title}</h4>
          {lede ? <p>{lede}</p> : null}
        </div>
        {aside}
      </header>
      {children}
    </section>
  );
}
