import type { StartCheckinOptions } from "@/lib/api";
import type { DraftCampaignWire, ManifestNodeOverlay } from "@/lib/api/types";
import type { FieldSchema } from "./setup-step";

/** One root as declared: what it runs unlike the setup above, and nothing else. */
export interface RootDraft {
  label: string;
  optimizer: string;
  // Sparse: a knob sits here only while this root runs it unlike the setup.
  nodes: Record<string, ManifestNodeOverlay>;
}

export interface RootsDraft {
  // The campaign the roots join, by name.
  into: string;
  roots: RootDraft[];
}

/** What a check-in's Start sends beside its draft: typed on the page, stored nowhere on the server. */
export interface StartForm {
  // The schema's `writeOnly` subtree, already in `StartCheckinOptions` shape.
  launch: StartCheckinOptions;
  compared: RootsDraft;
}

// A stored field shows the draft's value, so only a `writeOnly` one starts from the served `default`.
function writeOnlyDefaults(schema: FieldSchema, writeOnly = false): Record<string, unknown> {
  let out: Record<string, unknown> = {};
  for (const [key, field] of Object.entries(schema.properties ?? {})) {
    const w = writeOnly || field.writeOnly === true;
    if (field.type === "object") {
      const inner = writeOnlyDefaults(field, w);
      if (Object.keys(inner).length > 0) out = { ...out, [key]: inner };
    } else if (w && field.default !== undefined) out = { ...out, [key]: field.default };
  }
  return out;
}

/** The form before anything is typed on it. */
export function seedForm(draft: DraftCampaignWire): StartForm {
  // Per step: a step's key is no patch path, so its fields commit from their own root.
  const steps = Object.values((draft.setup_schema as FieldSchema).properties ?? {});
  return {
    launch: Object.assign({}, ...steps.map((s) => writeOnlyDefaults(s))) as StartCheckinOptions,
    // A slug may hold "/" or ".": the name is a RootName, `[A-Za-z0-9_-]+`.
    compared: { into: draft.held.slug.replace(/[^A-Za-z0-9_-]/g, "-"), roots: [] },
  };
}

const overridesOf = (r: RootDraft) => ({
  optimizer: r.optimizer,
  ...(Object.keys(r.nodes).length > 0 ? { nodes: r.nodes } : {}),
});

// The form as it stands, asked of the draft's start preview, whose `press` is what Start posts.
export function startAsk({ launch, compared: { into, roots } }: StartForm): StartCheckinOptions {
  if (roots.length === 0) return launch;
  const asked = roots.map((r) => ({ label: r.label, patch: { config_overrides: overridesOf(r) } }));
  return { ...launch, into, roots: asked };
}
