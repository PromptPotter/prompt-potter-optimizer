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

// A named glyph: its stroke, its shapes, and the size it stands at where its host states none.
const glyph = (strokeWidth: number, shapes: ReactNode, standing?: number) =>
  function Glyph({ size = standing }: { size?: number }) {
    return <Icon size={size} strokeWidth={strokeWidth}>{shapes}</Icon>;
  };

export const IconTree = glyph(1.7, <>
  <circle cx="5" cy="12" r="2" />
  <circle cx="18" cy="6" r="2" />
  <circle cx="18" cy="18" r="2" />
  <path d="M7 12h4M11 12l5-5M11 12l5 5" />
</>, 15);

export const IconMore = glyph(1.7, <>
  <circle cx="5" cy="12" r="1" />
  <circle cx="12" cy="12" r="1" />
  <circle cx="19" cy="12" r="1" />
</>, 15);


export const IconClose = glyph(1.7, <path d="M6 6l12 12M18 6 6 18" />, 16);

export const IconGrip = () => (
  <Icon size={14} viewBox="0 0 14 14">
    {[3, 7, 11].flatMap((y) => [4.5, 9.5].map((x) => <circle key={`${x} ${y}`} cx={x} cy={y} r="1.1" />))}
  </Icon>
);

export const IconTakeOut = glyph(1.7, <path d="M14 4h6v6M20 4l-9 9M9 5H4v15h15v-5" />, 15);

export const IconPutBack = glyph(1.7, <path d="M17 13h-6V7M11 13l9-9M9 5H4v15h15v-5" />, 15);


export const IconPin = glyph(1.7, <path d="M9 4h6M10 4v6l-3 4h10l-3-4V4M12 14v6" />, 12);

export const IconHistory = glyph(1.7, <path d="M4 12a8 8 0 1 0 2.5-5.8M4 4v4h4M12 8v4l3 2" />, 15);

export const IconPlus = glyph(1.7, <path d="M12 5v14M5 12h14" />, 15);

export const IconLock = glyph(1.7, <path d="M5 11h14v9H5zM8 11V8a4 4 0 0 1 8 0v3" />, 12);

export const IconLockOpen = glyph(1.7, <path d="M5 11h14v9H5zM8 11V7a4 4 0 0 1 7.8-1.2" />, 12);

export const IconBroom = glyph(1.7, <path d="M15 4l5 5M13 6l5 5-6.5 6.5a3 3 0 0 1-2 .9L4 19l.6-5.5a3 3 0 0 1 .9-2z" />, 15);

export const IconSliders = glyph(2, <path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6" />, 14);

export const IconTarget = glyph(1.6, <>
  <circle cx="12" cy="12" r="9" />
  <circle cx="12" cy="12" r="5" />
  <circle cx="12" cy="12" r="1.5" fill="currentColor" />
</>);

export const IconBolt = glyph(1.6, <path d="M13 2 4 14h7l-1 8 9-12h-7l1-8z" fill="currentColor" fillOpacity={0.15} />);

export const IconDatabase = glyph(1.6, <>
  <ellipse cx="12" cy="5" rx="8" ry="3" />
  <path d="M4 5v6c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 11v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6" />
</>);

export const IconPerson = glyph(1.6, <path d="M8 8a4 4 0 1 0 8 0 4 4 0 1 0-8 0M4 21c0-4 3.6-6 8-6s8 2 8 6" />);

export const IconChecklist = glyph(1.6, <path d="M3 6l2 2 3-4M3 17l2 2 3-4M12 6h9M12 17h9" />);

export const IconServer = glyph(1.6, <path d="M3 4h18v7H3zM3 13h18v7H3zM7 7.5h.01M7 16.5h.01" />);

export const IconAttach = () => (
  <Icon size={18} viewBox="0 0 18 18" strokeWidth={1.5}>
    <path d="M14.5 7.5 8 14a3.5 3.5 0 0 1-4.95-4.95L9.5 2.6a2.4 2.4 0 0 1 3.4 3.4L6.4 12.5a1.3 1.3 0 0 1-1.83-1.83L11 4.2" />
  </Icon>
);
