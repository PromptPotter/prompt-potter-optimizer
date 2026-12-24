import {
  createContext,
  createElement,
  useCallback,
  useContext,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import type { Tone } from "@/lib/api/types";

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

export interface BlockItem {
  id: string;
  kind: "block";
  node: ReactNode;
}

type StoredItem = MessageItem | FileItem;
export type ThreadItem = StoredItem | BlockItem;

type Draft = Omit<MessageItem, "id"> | Omit<FileItem, "id">;

// One conversation per check-in, so nothing one files reaches another.
export type ThreadKey = string;

// A fresh check-in (no draft yet) is `null`; its thread moves under the draft id once one is minted.
export function checkinThreadKey(draftId: string | null): ThreadKey {
  return `checkin:${draftId ?? "new"}`;
}

interface Threads {
  of: (key: ThreadKey) => readonly StoredItem[];
  append: (key: ThreadKey, item: Draft) => string;
  setFileDetail: (key: ThreadKey, id: string, detail: string) => void;
  clear: (key: ThreadKey) => void;
  /** A fresh check-in's thread becomes its draft's, the moment the draft is minted. */
  move: (from: ThreadKey, to: ThreadKey) => void;
}

const ThreadContext = createContext<Threads | null>(null);

type Book = Readonly<Record<ThreadKey, readonly StoredItem[]>>;
const NONE: readonly StoredItem[] = [];

export function ThreadProvider({ children }: { children: ReactNode }) {
  const [book, setBook] = useState<Book>({});
  const edit = useCallback(
    (key: ThreadKey, f: (m: readonly StoredItem[]) => readonly StoredItem[]) =>
      setBook((b) => ({ ...b, [key]: f(b[key] ?? NONE) })),
    [],
  );

  const of = useCallback((key: ThreadKey) => book[key] ?? NONE, [book]);
  const append = useCallback(
    (key: ThreadKey, item: Draft): string => {
      const id = crypto.randomUUID();
      edit(key, (m) => [...m, { ...item, id }]);
      return id;
    },
    [edit],
  );
  const setFileDetail = useCallback(
    (key: ThreadKey, id: string, detail: string) =>
      edit(key, (m) => m.map((x) => (x.id === id && x.kind === "file" ? { ...x, detail } : x))),
    [edit],
  );
  const clear = useCallback((key: ThreadKey) => edit(key, () => NONE), [edit]);
  const move = useCallback(
    (from: ThreadKey, to: ThreadKey) =>
      setBook((b) => {
        const { [from]: moved = NONE, ...rest } = b;
        return { ...rest, [to]: [...(rest[to] ?? NONE), ...moved] };
      }),
    [],
  );

  const value = useMemo(
    () => ({ of, append, setFileDetail, clear, move }),
    [of, append, setFileDetail, clear, move],
  );
  return createElement(ThreadContext.Provider, { value }, children);
}

export function useThreads(): Threads {
  const v = useContext(ThreadContext);
  if (!v) throw new Error("useThreads must be used inside ThreadProvider");
  return v;
}
