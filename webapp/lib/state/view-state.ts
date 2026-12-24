import { useCallback } from "react";
import type {
  HardSampleOrder,
  HardSamplesScope,
  HierarchyCampaign,
  LookaheadAbreastStep,
  LookaheadDepth,
} from "@/lib/api/types";
import { STORAGE_KEYS, type StorageKey } from "@/lib/storage-keys";
import { createModuleStore } from "./module-store";

// What this device remembers about a subject, keyed by the address of the subject a field is
// about: a campaign's own fields sit under its campaign address. Ids, flags and UI keys only —
// never a measurement, a mask or a lens.
export interface SubjectView {
  // The cycle and pick last chosen on the campaign (`address.ts::formatPick`'s spelling).
  viewedCycle: string | null;
  viewedPick: string | null;
  // The top-level cycle it ran under (`HierarchyCycle.owner`): the listing says whether it still stands.
  viewedRoot: string | null;
  // How far back the cycle's steps were paged, on the cursor the head had when first paged.
  paging: { anchor: string | null; pages: number };
  // The cycle's cell roster controls; `rankedBy` null reads the served order.
  cells: { scope: HardSamplesScope; rankedBy: HardSampleOrder | null };
  // How the picture gathers the cycle's rows: as served, by what the picked candidate moved, or by the answer wanted.
  rowOrder: "served" | "moved" | "wanted";
  // The cycle's look-ahead as pressed before Max speed went on: switching it off returns there.
  beforeMaxSpeed: { cells: LookaheadDepth["cells"]; abreast: LookaheadAbreastStep["abreast"] } | null;
  // The candidate an open Steer & fork draft has edited, under its root campaign, naming its panel's cycle
  // (`lineage.tsx::useWithdrawn`).
  steerEdited: { cycle: string; candidate: string } | null;
}

// What this device shows whatever the subject: its display preferences.
export interface DeviceView {
  // The run list's filter: a reload lists every active campaign again.
  listedFilter: { lifecycle: HierarchyCampaign["facts"]["lifecycle"]; dataset: string | null };
}

export type ViewField = keyof SubjectView;
export type DeviceField = keyof DeviceView;

// Each field's default, and the shape a stored one must have to be read; a transient field has
// none and never reaches storage.
type Fields<V> = { readonly [K in keyof V]: { initial: V[K]; stored: ((x: unknown) => boolean) | null } };

const key = (x: unknown) => x === null || typeof x === "string";

const FIELDS: Fields<SubjectView> = {
  viewedCycle: { initial: null, stored: key },
  viewedPick: { initial: null, stored: key },
  viewedRoot: { initial: null, stored: key },
  paging: { initial: { anchor: null, pages: 0 }, stored: null },
  cells: { initial: { scope: "cycle", rankedBy: null }, stored: null },
  rowOrder: { initial: "served", stored: null },
  beforeMaxSpeed: { initial: null, stored: null },
  steerEdited: { initial: null, stored: null },
};

export const UNFILTERED: DeviceView["listedFilter"] = { lifecycle: "active", dataset: null };

const DEVICE_FIELDS: Fields<DeviceView> = {
  listedFilter: { initial: UNFILTERED, stored: null },
};

const storedNames = <V>(fields: Fields<V>) => (Object.keys(fields) as (keyof V)[]).filter((f) => fields[f].stored !== null);

export const STORED_FIELDS = storedNames(FIELDS);
export const STORED_DEVICE_FIELDS = storedNames(DEVICE_FIELDS);

const defaultsOf = <V>(fields: Fields<V>): V =>
  Object.fromEntries((Object.keys(fields) as (keyof V)[]).map((f) => [f, fields[f].initial])) as V;

// A field is read by its shape alone: one reshaped starts at its default, and the others stay.
function storedOf<V>(fields: Fields<V>, raw: object): Partial<V> {
  const kept = Object.entries(raw).filter(([f, x]) => f in fields && fields[f as keyof V].stored?.(x) === true);
  return Object.fromEntries(kept) as Partial<V>;
}

const transientOf = <V>(fields: Fields<V>, state: Partial<V>): Partial<V> =>
  Object.fromEntries(Object.entries(state).filter(([f]) => !(f in fields) || fields[f as keyof V].stored === null)) as Partial<V>;

// Private mode, or a blob this version did not write: nothing is remembered.
function readStored(storageKey: StorageKey): Record<string, unknown> {
  if (typeof window === "undefined") return {};
  try {
    const parsed: unknown = JSON.parse(window.localStorage.getItem(storageKey) ?? "{}");
    return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? (parsed as Record<string, unknown>) : {};
  } catch {
    return {};
  }
}

function writeStored(storageKey: StorageKey, value: unknown): void {
  try {
    window.localStorage.setItem(storageKey, JSON.stringify(value));
  } catch {
    /* private mode / quota — nothing persists */
  }
}

// Another tab's write: its stored fields replace this tab's, and this tab's transient ones stay.
function onOtherTab(storageKey: StorageKey, adopt: () => void): void {
  if (typeof window === "undefined") return;
  window.addEventListener("storage", (e) => {
    if (e.key === storageKey) adopt();
  });
}

type Entry = Partial<SubjectView> & { at: number };
type Store = Readonly<Record<string, Entry>>;

const TTL_MS = 14 * 24 * 60 * 60 * 1000;
const MAX_SUBJECTS = 200;

function storedEntry(raw: unknown): Entry | null {
  if (typeof raw !== "object" || raw === null) return null;
  const at = (raw as { at?: unknown }).at;
  if (typeof at !== "number") return null;
  const kept = storedOf(FIELDS, raw);
  return Object.keys(kept).length > 0 ? { ...kept, at } : null;
}

// The stored fields of the `MAX_SUBJECTS` subjects touched last, within the TTL.
export function pruneStore(store: Readonly<Record<string, unknown>>, now: number): Store {
  const fresh = Object.entries(store).flatMap(([address, raw]) => {
    const entry = storedEntry(raw);
    return entry && now - entry.at < TTL_MS ? [[address, entry] as const] : [];
  });
  return Object.fromEntries(fresh.sort((a, b) => b[1].at - a[1].at).slice(0, MAX_SUBJECTS));
}

const loadedSubjects = (): Store => pruneStore(readStored(STORAGE_KEYS.viewState), Date.now());

const store = createModuleStore<{ subjects: Store }>({ subjects: loadedSubjects() });

onOtherTab(STORAGE_KEYS.viewState, () => {
  const subjects: Record<string, Entry> = Object.fromEntries(
    Object.entries(store.get().subjects).map(([address, entry]) => [address, { ...transientOf(FIELDS, entry), at: entry.at }]),
  );
  for (const [address, entry] of Object.entries(loadedSubjects())) subjects[address] = { ...subjects[address], ...entry };
  store.set({ subjects });
});

export function viewStateOf(address: string | null): SubjectView {
  const entry = address === null ? undefined : store.get().subjects[address];
  return { ...defaultsOf(FIELDS), ...entry };
}

// Called from the handler that changed the field, never during render; a null subject keeps nothing.
export function setViewState(address: string | null, patch: Partial<SubjectView>): void {
  if (address === null) return;
  const { subjects } = store.get();
  const next = { ...subjects, [address]: { ...subjects[address], ...patch, at: Date.now() } };
  store.set({ subjects: next });
  if (Object.keys(patch).some((f) => STORED_FIELDS.includes(f as ViewField))) {
    writeStored(STORAGE_KEYS.viewState, pruneStore(next, Date.now()));
  }
}

// A cycle confirmed gone: memory would restore it on the next visit of whichever campaign holds it.
export function forgetViewed(cycle: string): void {
  for (const [address, { viewedCycle }] of Object.entries(store.get().subjects)) {
    if (viewedCycle === cycle) setViewState(address, { viewedCycle: null, viewedPick: null, viewedRoot: null });
  }
}

export function useViewState<K extends ViewField>(address: string | null, field: K): SubjectView[K] {
  const select = useCallback(
    (s: { subjects: Store }): SubjectView[K] => {
      const entry = address === null ? undefined : s.subjects[address];
      return entry !== undefined && field in entry ? (entry[field] as SubjectView[K]) : FIELDS[field].initial;
    },
    [address, field],
  );
  return store.useStore(select);
}

const loadedDevice = (): Partial<DeviceView> => storedOf(DEVICE_FIELDS, readStored(STORAGE_KEYS.device));

const device = createModuleStore<DeviceView>({ ...defaultsOf(DEVICE_FIELDS), ...loadedDevice() });

onOtherTab(STORAGE_KEYS.device, () => device.set({ ...defaultsOf(DEVICE_FIELDS), ...transientOf(DEVICE_FIELDS, device.get()), ...loadedDevice() }));

export function setDevice(patch: Partial<DeviceView>): void {
  device.set(patch);
  if (Object.keys(patch).some((f) => STORED_DEVICE_FIELDS.includes(f as DeviceField))) {
    writeStored(STORAGE_KEYS.device, storedOf(DEVICE_FIELDS, device.get()));
  }
}

export function useDevice<K extends DeviceField>(field: K): DeviceView[K] {
  return device.useStore(useCallback((s: DeviceView) => s[field], [field]));
}
