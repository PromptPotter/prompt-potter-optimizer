import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  clearReadCache,
  readResult,
  readThrough,
  subscribe,
  type ReadDescriptor,
  type ReadLoad,
} from "@/lib/read-cache";

const live = (): AbortSignal => new AbortController().signal;

function body<T>(data: T, validator: string | null = null): ReadLoad<T> {
  return async () => ({ kind: "ok", data, validator });
}

const at = <T>(id: string, load: ReadLoad<T>, more: Partial<ReadDescriptor<T>> = {}) => ({
  id, kind: "test",
  load,
  ...more,
});

// A load that lands only when the test says so, counting its asks.
function held<T>() {
  const lands: ((data: T) => void)[] = [];
  const load: ReadLoad<T> = () =>
    new Promise((resolve) => lands.push((data) => resolve({ kind: "ok", data, validator: null })));
  return { lands, load };
}

// What the next reader of `id` is shown as answered, through the read interface.
function stored(id: string): unknown {
  const read = readResult(at(id, body(null)));
  return read.status === "ready" ? read.data : null;
}

describe("read cache", () => {
  const mounted: (() => void)[] = [];
  const watch = <T>(read: ReadDescriptor<T>) => {
    const descriptor = read as unknown as ReadDescriptor<unknown>;
    mounted.push(subscribe(() => descriptor, () => {}));
  };
  const settle = () => vi.advanceTimersByTimeAsync(0);

  beforeEach(() => {
    clearReadCache(true);
    vi.useFakeTimers();
  });
  afterEach(() => {
    for (const unwatch of mounted.splice(0)) unwatch();
    clearReadCache(true);
    vi.useRealTimers();
  });

  it("stores nothing from a flight that was in the air when the identity changed", async () => {
    const { lands, load } = held<string>();
    const pending = readThrough(at("k", load), live());
    clearReadCache(true);
    lands[0]!("theirs");
    expect(await pending).toBe("theirs");
    expect(stored("k")).toBeNull();
    // What a subscriber kept is cleared on the flip.
    const kept = at("me\x1fu", body(1), { keep: "me" });
    watch(kept);
    await settle();
    expect(readResult(kept)).toEqual({ status: "ready", data: 1 });
    clearReadCache(true);
    expect(readResult(kept)).toEqual({ status: "loading", kept: null });
    // On a flip to signed out, an auth read is left to the gate: asked nothing more, holding nothing.
    let asks = 0;
    const gated = at("quota\x1fu", async () => ({ kind: "ok" as const, data: ++asks, validator: null }), { auth: true });
    watch(gated);
    await settle();
    clearReadCache(false);
    await settle();
    expect(asks).toBe(1);
    expect(readResult(gated)).toEqual({ status: "loading", kept: null });
  });
});
