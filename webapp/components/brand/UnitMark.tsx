import { useEffect, useId, useRef } from "react";
// Inlined: a tab icon loads no file beside it.
import MARK from "/brand/mark-pot.png?inline";

export type UnitState = "idle" | "spending" | "waits";

const LOCAL_HOSTS = ["localhost", "127.0.0.1", "[::1]"];

// Which install this is, on the page and on its tab, one drawing: a disc on this machine, a square deployed.
// Read off the hostname, never baked at build: both serve the same export. An ink's second half is the tab's,
// where no page token reaches. Its corner says what runs: a dot spends, a diamond waits for a person.
export function UnitMark({ state = "idle" }: { state?: UnitState }) {
  const drawn = useRef<SVGSVGElement>(null);
  const mask = useId();
  const local = LOCAL_HOSTS.includes(window.location.hostname);
  useEffect(() => {
    const href = `data:image/svg+xml,${encodeURIComponent(new XMLSerializer().serializeToString(drawn.current!))}`;
    for (const link of document.querySelectorAll<HTMLLinkElement>('link[rel="icon"]')) {
      link.type = "image/svg+xml";
      link.href = href;
    }
  }, [state]);
  return (
    <svg ref={drawn} viewBox="0 0 32 32" width={32} height={32} aria-hidden="true">
      <mask id={mask} style={{ maskType: "alpha" }}>
        <image href={MARK} x={4} y={4} width={24} height={24} />
      </mask>
      <rect
        width={32}
        height={32}
        rx={local ? 16 : 7}
        fill={local ? "var(--color-accent, #f59e0b)" : "var(--color-background-secondary, #0a0a0a)"}
      />
      <rect
        width={32}
        height={32}
        mask={`url(#${mask})`}
        fill={local ? "var(--color-text-on-accent, #0a0a0a)" : "var(--color-accent, #f59e0b)"}
      />
      {state !== "idle" && (
        <path
          d={state === "waits" ? "M23 1l8 8-8 8-8-8z" : "M17 8a7 7 0 1 0 14 0a7 7 0 1 0-14 0"}
          fill={state === "waits" ? "var(--color-accent-strong, #ea580c)" : "var(--color-live, #10b981)"}
          stroke="var(--color-background-primary, #ffffff)"
          strokeWidth={2}
        />
      )}
    </svg>
  );
}
