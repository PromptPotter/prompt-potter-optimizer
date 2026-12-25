import type { ReactNode } from "react";
import type { Tone } from "@/lib/api/types";
import { createModuleStore } from "./module-store";

export interface MessageItem {
  id: string;
  kind: "message";
  role: "user" | "assistant";
  tone: Tone;
  text: string;
}

interface FileItem {
  id: string;
  kind: "file";
  name: string;
  detail: string | null;
}

// Captured VALUES of a task that ended, never a pointer to state the task's resume rewrites.
interface RunItem<R> {
  id: string;
  kind: "run";
  key: string;
  run: R;
}

export interface BlockItem {
  id: string;
  kind: "block";
  node: ReactNode;
}

type StoredItem<R> = MessageItem | FileItem | RunItem<R>;
export type ThreadItem<R> = StoredItem<R> | BlockItem;

type Draft = Omit<MessageItem, "id"> | Omit<FileItem, "id">;

// One conversation per SUBJECT — a run's address or a check-in's — so nothing one files reaches another.
export type ThreadKey = string;

export function runThreadKey(address: string): ThreadKey {
  return `run:${address}`;
}

// A fresh check-in (no draft yet) is `null`; its thread moves under the draft id once one is minted.
export function checkinThreadKey(draftId: string | null): ThreadKey {
  return `checkin:${draftId ?? "new"}`;
}

type Thread = readonly StoredItem<unknown>[];
const NONE: Thread = [];
const store = createModuleStore<{ book: Readonly<Record<ThreadKey, Thread>> }>({ book: {} });

export const threadOf = (key: ThreadKey): Thread => store.get().book[key] ?? NONE;

function put(key: ThreadKey, thread: Thread): void {
  store.set({ book: { ...store.get().book, [key]: thread } });
}

export function append(key: ThreadKey, item: Draft): string {
  const id = crypto.randomUUID();
  put(key, [...threadOf(key), { ...item, id }]);
  return id;
}

export function setFileDetail(key: ThreadKey, id: string, detail: string): void {
  put(key, threadOf(key).map((x) => (x.id === id && x.kind === "file" ? { ...x, detail } : x)));
}

/** Idempotent per `runKey`: an ending can be observed twice (a re-mount, a switch back). */
export function appendRun(key: ThreadKey, runKey: string, run: unknown): void {
  if (threadOf(key).some((x) => x.kind === "run" && x.key === runKey)) return;
  put(key, [...threadOf(key), { id: crypto.randomUUID(), kind: "run", key: runKey, run }]);
}

export const clear = (key: ThreadKey): void => put(key, NONE);

/** A fresh check-in's thread becomes its draft's, the moment the draft is minted. */
export function move(from: ThreadKey, to: ThreadKey): void {
  const moved = threadOf(from);
  put(from, NONE);
  put(to, [...threadOf(to), ...moved]);
}

// `R` is the host's run payload; one app names one `R`.
export function useThread<R>(key: ThreadKey): readonly StoredItem<R>[] {
  return store.useStore(({ book }) => book[key] ?? NONE) as readonly StoredItem<R>[];
}
