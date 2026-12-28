import { useCallback, useMemo } from "react";
import type {
  CellStatus,
  FileEntry,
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
  // Rows flipped from their list's default, under the subject the list reads: a sidebar row
  // starts closed, under its campaign; a Files folder starts open, under its cycle.
  flipped: readonly string[];
  // The cycle and pick last chosen on the campaign (its address).
  viewedCycle: string | null;
  viewedCandidate: string | null;
  // The top-level cycle it ran under (`HierarchyCycle.owner`): the listing says whether it still stands.
  viewedRoot: string | null;
  // Lane keys (cycle addresses), the same space `lineage-tree.ts::freed` matches.
  expandedLanes: readonly string[];
  // The viewed lane last opened for its visit: a manual collapse is not undone.
  expandedForLane: string | null;
  // The candidates card's criterion panel, on its campaign.
  maskOpen: boolean;
  // How far back the cycle's steps were paged, on the cursor the head had when first paged.
  paging: { anchor: string | null; pages: number };
  // The cycle's cell roster controls; `rankedBy` null reads the served order.
  cells: { scope: HardSamplesScope; rankedBy: HardSampleOrder | null };
  // How the Samples pane arranges the cycle's cells, and which it draws: flat, grouped, or the
  // sample × candidate matrix; a null status draws every one.
  samples: { by: "none" | "sample" | "candidate" | "matrix"; status: CellStatus | null; hideUnmeasured: boolean };
  // The cycle's look-ahead as pressed before Max speed went on: switching it off returns there.
  beforeMaxSpeed: { cells: LookaheadDepth["cells"]; abreast: LookaheadAbreastStep["abreast"] } | null;
  // The file the Files pane shows, under the viewed cycle it lists.
  filePick: Pick<FileEntry, "scope" | "path"> | null;
  // The candidate an open Steer & fork draft has edited, under its root campaign, naming its panel's cycle
  // (`lineage.tsx::useWithdrawn`).
  steerEdited: { cycle: string; candidate: string } | null;
}

// What this device shows whatever the subject: its display preferences.
export interface DeviceView {
  sidebarCollapsed: boolean;
  sidebarWidth: number;
  panelWidth: number;
  // Off, so the `/hierarchy/{address}` read behind the sidebar's candidate rows never fires.
  innermostExpands: boolean;
  // On, every arm a round raced keeps its bar; off, a held round reads as its leading arm
  // (`candidateBars`), for a run of hundreds of rounds.
  everyCandidate: boolean;
  // The candidates card's replayed-answer bars.
  showCache: boolean;
  // The sidebar's filter: a reload lists every active campaign again.
  listedFilter: { lifecycle: HierarchyCampaign["facts"]["lifecycle"]; dataset: string | null };
}

export type ViewField = keyof SubjectView;
export type DeviceField = keyof DeviceView;

// Each field's default, and the shape a stored one must have to be read; a transient field has
// none and never reaches storage.
type Fields<V> = { readonly [K in keyof V]: { initial: V[K]; stored: ((x: unknown) => boolean) | null } };

const strings = (x: unknown) => Array.isArray(x) && x.every((s) => typeof s === "string");
const key = (x: unknown) => x === null || typeof x === "string";
const flag = (x: unknown) => typeof x === "boolean";
const count = (x: unknown) => typeof x === "number" && Number.isFinite(x);

const FIELDS: Fields<SubjectView> = {
  flipped: { initial: [], stored: strings },
  viewedCycle: { initial: null, stored: key },
  viewedCandidate: { initial: null, stored: key },
  viewedRoot: { initial: null, stored: key },
  expandedLanes: { initial: [], stored: strings },
  expandedForLane: { initial: null, stored: key },
  maskOpen: { initial: false, stored: flag },
  paging: { initial: { anchor: null, pages: 0 }, stored: null },
  cells: { initial: { scope: "cycle", rankedBy: null }, stored: null },
  samples: { initial: { by: "sample", status: null, hideUnmeasured: false }, stored: null },
  beforeMaxSpeed: { initial: null, stored: null },
  filePick: { initial: null, stored: null },
  steerEdited: { initial: null, stored: null },
};

export const SIDEBAR_WIDTH = { initial: 200, min: 160, max: 480 } as const;
export const PANEL_WIDTH = { initial: 560, min: 360, max: 1200 } as const;
export const UNFILTERED: DeviceView["listedFilter"] = { lifecycle: "active", dataset: null };

const DEVICE_FIELDS: Fields<DeviceView> = {
  sidebarCollapsed: { initial: false, stored: flag },
  sidebarWidth: { initial: SIDEBAR_WIDTH.initial, stored: count },
  panelWidth: { initial: PANEL_WIDTH.initial, stored: count },
  innermostExpands: { initial: false, stored: flag },
  everyCandidate: { initial: true, stored: flag },
  showCache: { initial: false, stored: null },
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
    if (viewedCycle === cycle) setViewState(address, { viewedCycle: null, viewedCandidate: null, viewedRoot: null });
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

// The one writer of a flip; a null subject keeps nothing.
export function flipRow(subject: string | null, key: string): void {
  const now = viewStateOf(subject).flipped;
  setViewState(subject, { flipped: now.includes(key) ? now.filter((k) => k !== key) : [...now, key] });
}

// A list's flipped rows and its flip; a null subject keeps nothing, so its `flip` is null.
export function useFlipped(subject: string | null): {
  flipped: readonly string[];
  flip: ((key: string) => void) | null;
} {
  const flipped = useViewState(subject, "flipped");
  const flip = useCallback((key: string) => flipRow(subject, key), [subject]);
  return { flipped, flip: subject === null ? null : flip };
}

// The flipped rows of a list whose rows sit under several subjects: a sidebar row under its campaign.
export function useFlippedUnder(rows: readonly { key: string; subject: string | null }[]): ReadonlySet<string> {
  const select = useCallback(
    (s: { subjects: Store }) =>
      rows
        .filter((r) => r.subject !== null && s.subjects[r.subject]?.flipped?.includes(r.key) === true)
        .map((r) => r.key)
        .join("\n"),
    [rows],
  );
  const joined = store.useStore(select);
  return useMemo(() => new Set(joined === "" ? [] : joined.split("\n")), [joined]);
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
