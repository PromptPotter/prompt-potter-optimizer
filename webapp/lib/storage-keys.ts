// Every key the browser stores under, one table. A viewer's stored conveniences are not survivors:
// a renamed key starts fresh, never read under its old name.
export const STORAGE_KEYS = {
  theme: "promptpotter.theme",
  diagnostics: "promptpotter.diagnostics.incidents",
  threads: "promptpotter.threads",
  chunkReloadAt: "promptpotter.chunk-reload-at",
} as const;

export type StorageKey = (typeof STORAGE_KEYS)[keyof typeof STORAGE_KEYS];
