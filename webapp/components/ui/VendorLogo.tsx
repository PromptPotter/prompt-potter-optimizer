// Never fetch a logo at runtime: OpenRouter's icon path answers a miss with HTTP 200 HTML.
import type { CSSProperties } from "react";
import anthropic from "simple-icons/icons/anthropic.svg?raw";
import deepseek from "simple-icons/icons/deepseek.svg?raw";
import google from "simple-icons/icons/googlegemini.svg?raw";
import meta from "simple-icons/icons/meta.svg?raw";
import mistral from "simple-icons/icons/mistralai.svg?raw";
import moonshot from "simple-icons/icons/moonshotai.svg?raw";
import nvidia from "simple-icons/icons/nvidia.svg?raw";
import qwen from "simple-icons/icons/qwen.svg?raw";
import openai from "@/assets/vendor-marks/openai.svg?raw";
import upstage from "@/assets/vendor-marks/upstage.svg?raw";
import xai from "@/assets/vendor-marks/x-ai.svg?raw";
import zai from "@/assets/vendor-marks/z-ai.svg?raw";
import { seriesVar } from "@/lib/theme";
import s from "./VendorLogo.module.css";

// By served vendor (`VendorModels.vendor`); one with no `svg` wears its initial.
// `tint` is chosen here, never the brand's own hex: black vanishes on dark, and two share a blue.
const VENDORS: Record<string, { label: string; tint: string; svg?: string }> = {
  openai: { label: "OpenAI", tint: "#10a37f", svg: openai },
  anthropic: { label: "Anthropic", tint: "#d97757", svg: anthropic },
  google: { label: "Google", tint: "#4285f4", svg: google },
  deepseek: { label: "DeepSeek", tint: "#4d6bfe", svg: deepseek },
  qwen: { label: "Qwen", tint: "#7c5cff", svg: qwen },
  "meta-llama": { label: "Meta", tint: "#0084ff", svg: meta },
  mistralai: { label: "Mistral", tint: "#fa520f", svg: mistral },
  "x-ai": { label: "xAI", tint: "#9aa4b2", svg: xai },
  moonshotai: { label: "Moonshot", tint: "#5b5bd6", svg: moonshot },
  "z-ai": { label: "Z.ai", tint: "#0ea5e9", svg: zai },
  nvidia: { label: "NVIDIA", tint: "#76b900", svg: nvidia },
  upstage: { label: "Upstage", tint: "#e11d48", svg: upstage },
  // Initials only: `inception` and `inclusionai` share one, so their inks sit far apart.
  microsoft: { label: "Microsoft", tint: "#00a4ef" },
  inception: { label: "Inception", tint: "#00b3a4" },
  inclusionai: { label: "InclusionAI", tint: "#c2410c" },
};

const SYMBOL = (vendor: string) => `pp-vendor-${vendor}`;

export function VendorSprite() {
  return (
    <svg className={s.sprite} aria-hidden="true" focusable="false">
      {Object.entries(VENDORS).map(([vendor, { svg }]) =>
        svg ? (
          <symbol key={vendor} id={SYMBOL(vendor)} viewBox="0 0 24 24">
            {/* Its paths alone: a file's `<title>` would show on hover. */}
            {Array.from(svg.matchAll(/ d="([^"]+)"/g), ([, d]) => (
              <path key={d} d={d} fill="currentColor" />
            ))}
          </symbol>
        ) : null,
      )}
    </svg>
  );
}

export function vendorLabel(vendor: string): string {
  return VENDORS[vendor]?.label ?? vendor;
}

// Not one neutral grey: two unknown vendors sharing an initial would read as one mark.
function fallbackTint(vendor: string): string {
  let hash = 0;
  for (let i = 0; i < vendor.length; i += 1) hash = (hash * 31 + vendor.charCodeAt(i)) | 0;
  return seriesVar(Math.abs(hash));
}

export function VendorLogo({
  vendor,
  models,
}: {
  vendor: string;
  models?: readonly string[];
}) {
  const mark = VENDORS[vendor];
  const label = vendorLabel(vendor);
  const name = models && models.length > 0 ? `${label} — ${models.join(", ")}` : label;
  return (
    <span
      className={s.logo}
      style={{ "--vendor-tint": mark?.tint ?? fallbackTint(vendor) } as CSSProperties}
      role="img"
      aria-label={name}
    >
      {mark?.svg ? (
        <svg className={s.glyph} aria-hidden="true" focusable="false">
          <use href={`#${SYMBOL(vendor)}`} />
        </svg>
      ) : (
        <span aria-hidden="true">{(label[0] ?? "?").toUpperCase()}</span>
      )}
    </span>
  );
}
