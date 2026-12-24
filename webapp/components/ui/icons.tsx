import type { ReactNode } from "react";

export function Icon({
  size,
  viewBox = "0 0 24 24",
  strokeWidth,
  className,
  children,
}: {
  size?: number | undefined;
  viewBox?: string;
  // Absent: a filled glyph, painted in the text colour.
  strokeWidth?: number;
  className?: string;
  children: ReactNode;
}) {
  return (
    <svg
      className={className}
      width={size}
      height={size}
      viewBox={viewBox}
      fill={strokeWidth === undefined ? "currentColor" : "none"}
      stroke={strokeWidth === undefined ? "none" : "currentColor"}
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {children}
    </svg>
  );
}

interface GlyphProps {
  size?: number;
}

export const IconMore = ({ size = 15 }: GlyphProps) => (
  <Icon size={size} strokeWidth={1.7}>
    <circle cx="5" cy="12" r="1" />
    <circle cx="12" cy="12" r="1" />
    <circle cx="19" cy="12" r="1" />
  </Icon>
);

export const IconDownload = ({ size = 15 }: GlyphProps) => (
  <Icon size={size} strokeWidth={1.7}>
    <path d="M12 4v11M7 10l5 5 5-5" />
    <path d="M5 20h14" />
  </Icon>
);

export const IconClose =({ size = 16 }: GlyphProps) => (
  <Icon size={size} strokeWidth={1.7}>
    <path d="M6 6l12 12M18 6 6 18" />
  </Icon>
);

export const IconSliders = ({ size = 14 }: GlyphProps) => (
  <Icon size={size} strokeWidth={2}>
    <path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3" />
    <path d="M1 14h6M9 8h6M17 16h6" />
  </Icon>
);

export const IconTarget = ({ size }: GlyphProps) => (
  <Icon size={size} strokeWidth={1.6}>
    <circle cx="12" cy="12" r="9" />
    <circle cx="12" cy="12" r="5" />
    <circle cx="12" cy="12" r="1.5" fill="currentColor" />
  </Icon>
);
