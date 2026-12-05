import { useRef, useSyncExternalStore } from "react";

interface ModuleStore<T> {
  get: () => T;
  set: (patch: Partial<T>) => void;
  // A reader re-renders only when its slice moves under *equal*; a selector minting a new object
  // per call needs an *equal* that compares its contents.
  useStore: {
    (): T;
    <S>(select: (state: T) => S, equal?: (a: S, b: S) => boolean): S;
  };
}

interface Selected<T, S> {
  state: T;
  select: (state: T) => S;
  slice: S;
}

export function createModuleStore<T extends object>(initial: T): ModuleStore<T> {
  let state = initial;
  const listeners = new Set<() => void>();
  const subscribe = (l: () => void): (() => void) => {
    listeners.add(l);
    return () => {
      listeners.delete(l);
    };
  };
  const get = (): T => state;
  function useStore<S>(select?: (state: T) => S, equal: (a: S, b: S) => boolean = Object.is): S | T {
    const last = useRef<Selected<T, S> | null>(null);
    const snapshot = (): S | T => {
      if (!select) return state;
      const prev = last.current;
      if (prev && prev.state === state && prev.select === select) return prev.slice;
      const next = select(state);
      const slice = prev && equal(prev.slice, next) ? prev.slice : next;
      last.current = { state, select, slice };
      return slice;
    };
    return useSyncExternalStore(subscribe, snapshot, snapshot);
  }
  return {
    get,
    set(patch) {
      state = { ...state, ...patch };
      for (const l of listeners) l();
    },
    useStore,
  };
}
