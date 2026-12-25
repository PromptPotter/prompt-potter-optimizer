import type { ReactNode } from "react";
import type { Tone } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import s from "./Badge.module.css";

export function Badge({
  tone = "quiet",
  className,
  children,
}: {
  tone?: Tone | undefined;
  className?: string;
  children: ReactNode;
}) {
  return <span className={cx(s.badge, s[tone], className)}>{children}</span>;
}
