import { afterEach, describe, expect, it, vi } from "vitest";
import { FakeStream } from "@/lib/__tests__/fake-stream";
import { openLiveStream } from "@/lib/live-stream";

// The tab's document as the browser drives it: hidden or shown, and the event that says it moved.
function tab(hidden: boolean) {
  const doc = Object.assign(new EventTarget(), { hidden });
  vi.stubGlobal("document", doc);
  return (next: boolean) => {
    doc.hidden = next;
    doc.dispatchEvent(new Event("visibilitychange"));
  };
}

describe("a live stream holds a connection only while its tab is shown", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("closes when hidden and reopens when shown, its frames read again", () => {
    FakeStream.opened = [];
    vi.stubGlobal("EventSource", FakeStream);
    const show = tab(false);
    const frames: unknown[] = [];
    const up: boolean[] = [];
    const close = openLiveStream(
      "/api/v1/feed",
      { surface: "feed" },
      { frame: (f) => frames.push(f), connected: (u) => up.push(u) },
    );
    const [first] = FakeStream.opened;
    show(true);
    expect(first?.readyState).toBe(FakeStream.CLOSED);
    expect(up).toEqual([false]);
    show(true);
    expect(FakeStream.opened).toHaveLength(1);
    show(false);
    const [, second] = FakeStream.opened;
    expect(FakeStream.opened).toHaveLength(2);
    show(false);
    expect(FakeStream.opened).toHaveLength(2);
    second?.frame("account", 2);
    expect(frames).toHaveLength(1);
    close();
    expect(second?.readyState).toBe(FakeStream.CLOSED);
    show(true);
    show(false);
    expect(FakeStream.opened).toHaveLength(2);
  });

  it("opens nothing in a tab loaded hidden until it is shown", () => {
    FakeStream.opened = [];
    vi.stubGlobal("EventSource", FakeStream);
    const show = tab(true);
    const close = openLiveStream("/api/v1/feed", { surface: "feed" }, { frame: () => undefined });
    expect(FakeStream.opened).toHaveLength(0);
    show(false);
    expect(FakeStream.opened).toHaveLength(1);
    close();
  });
});
