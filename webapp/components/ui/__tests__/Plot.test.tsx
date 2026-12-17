import { beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { AHEAD_LABELS } from "@/lib/api/types";
import { plotAxis } from "@/lib/derivations";
import { Plot, PlotCell, PlotRows, type PlotLane, type PlotSeries } from "../Plot";

// jsdom lays out no box: the plot reads its width once it is observed, and is a phone's until then.
beforeEach(() => {
  vi.stubGlobal("ResizeObserver", class { observe() {} disconnect() {} });
});

const AXIS = plotAxis([
  { key: "a", round: 0, label: "C0", ahead: false },
  { key: "b", round: 1, label: "C1.1", ahead: false },
  { key: "c", round: 1, label: "C1.2", ahead: false },
]);

const series = (over: Partial<PlotSeries>): PlotSeries => ({
  key: "fitness", label: "fitness", ink: "var(--series-elected)", unit: "score", grain: "slot", mark: "bar", values: [0.5, null, 0.7], ...over,
});

const lane = (over: Partial<PlotLane> = {}): PlotLane => ({
  key: "bars", label: "Fitness", sub: "per candidate", series: [series({})], current: null,
  said: (i) => `slot ${i}`, reading: (i) => `C${i} reads here`, ...over,
});

const draw = (lanes: PlotLane[], playhead: number | null = null) =>
  render(<Plot axis={AXIS} lanes={lanes} playhead={playhead} hint="read a lane" />);

const path = (root: HTMLElement, key: string, n = 0) =>
  root.querySelectorAll(`[data-series="${key}"] path`)[n]?.getAttribute("d") ?? "";

describe("Plot", () => {
  it("names each lane, carries its control, and draws no canvas", () => {
    const { container } = draw([lane({ control: <button type="button">earlier</button> }), lane({ key: "t", label: "Timeline", stops: [{ key: "s", x: 0.5 }] })]);
    expect(screen.getByRole("region", { name: "Fitness" }).textContent).toContain("per candidate");
    expect(screen.getByRole("region", { name: "Fitness" }).contains(screen.getByRole("button", { name: "earlier" }))).toBe(true);
    expect(screen.getByRole("slider", { name: "Timeline" })).toBeTruthy();
    expect(container.querySelector("canvas")).toBeNull();
    cleanup();
    // draws one playhead, at its fraction of the plot
    (() => {
    const { container } = draw([lane(), lane({ key: "t", label: "Timeline", stops: [] })], 0.25);
    expect(container.querySelectorAll("[style*='--at']")).toHaveLength(1);
    })();
  });

  it("draws a null blank, never 0: one bar per measured value, a served 0 its own", () => {
    const { container } = draw([lane({ series: [series({}), series({ key: "zero", values: [0, null, null] })] })]);
    expect(path(container, "fitness").match(/M/g)).toHaveLength(2);
    expect(path(container, "zero").match(/M/g)).toHaveLength(1);
    cleanup();
    // draws what is measured but unknown as its own mark, never as a bar
    (() => {
    const { container } = draw([lane({ series: [series({ values: [null, 0.2, null], unknown: [true, false, false] })] })]);
    expect(path(container, "fitness").match(/M/g)).toHaveLength(1);
    expect(container.querySelector("text")?.textContent).toBe("?");
    cleanup();
    // the one legend names each ink by its token, a series a control names left out
    (() => {
    const { container } = draw([
      lane({ series: [series({ named: false }), series({ key: "cached", label: "share from cache", ink: "var(--color-cache)", mark: "line", dashed: true })] }),
    ]);
    const swatches = [...container.querySelectorAll<HTMLElement>("span[style*='--ink']")];
    expect(swatches.map((sw) => [sw.parentElement?.textContent, sw.style.getPropertyValue("--ink")])).toEqual([
      ["share from cache", "var(--color-cache)"],
    ]);
    })();
    })();
  });

  it("a column is the hit, not its mark: a press anywhere on a slot picks it", () => {
    const onPick = vi.fn();
    draw([lane({ onPick })]);
    const track = screen.getByRole("slider", { name: "Fitness" });
    vi.spyOn(track, "getBoundingClientRect").mockReturnValue(DOMRect.fromRect({ x: 0, width: 300, height: 100 }));
    fireEvent.click(track, { clientX: 150 });
    expect(onPick).toHaveBeenCalledWith(1);
    cleanup();
    // is one focus stop per lane: arrows move the cursor, the reading line says it, Enter picks
    (() => {
    const onPick = vi.fn();
    draw([lane({ onPick })]);
    const track = screen.getByRole("slider", { name: "Fitness" });
    expect(screen.getByRole("status").textContent).toBe("read a lane");
    fireEvent.keyDown(track, { key: "End" });
    expect(track.getAttribute("aria-valuenow")).toBe("2");
    expect(track.getAttribute("aria-valuetext")).toBe("slot 2");
    expect(screen.getByRole("status").textContent).toBe("C2 reads here");
    fireEvent.keyDown(track, { key: "ArrowLeft" });
    fireEvent.keyDown(track, { key: "Enter" });
    expect(onPick).toHaveBeenCalledWith(1);
    fireEvent.keyDown(track, { key: "Escape" });
    expect(screen.getByRole("status").textContent).toBe("read a lane");
    })();
    cleanup();
    // reads the address's cursor where no key or pointer holds one
    (() => {
    draw([lane({ current: 0 })]);
    expect(screen.getByRole("status").textContent).toBe("C0 reads here");
    })();
  });

  it("a slot ahead of the moment draws the keyed ahead ink and no bar, says its label and the served word, never the lane's, and a press reads it", () => {
    const axis = plotAxis([...AXIS.slots, { key: "d", round: 2, label: "C2.1", ahead: true }]);
    const [onPick, said, reading] = [vi.fn(), vi.fn((i: number) => `slot ${i}`), vi.fn((i: number) => `C${i} reads here`)];
    const { container } = render(<Plot axis={axis} hint="read a lane" lanes={[lane({ onPick, said, reading, current: 0 })]} />);
    expect([...container.querySelectorAll("[data-ahead]")].map((r) => r.getAttribute("data-ahead"))).toEqual(["3"]);
    // The values stay the three measured slots': the fourth holds no bar.
    expect(path(container, "fitness").match(/M/g)).toHaveLength(2);
    // The legend keys the ink in the served word, its dash the axis's own.
    const key = [...container.querySelectorAll("span")].find((sp) => sp.textContent === AHEAD_LABELS.ahead);
    expect(key?.querySelector("rect")?.getAttribute("stroke-dasharray")).toBe(container.querySelector("[data-ahead]")?.getAttribute("stroke-dasharray"));
    const word = `C2.1 · ${AHEAD_LABELS.ahead}`;
    const track = screen.getByRole("slider", { name: "Fitness" });
    fireEvent.keyDown(track, { key: "End" });
    expect([screen.getByRole("status").textContent, track.getAttribute("aria-valuetext")]).toEqual([word, word]);
    fireEvent.keyDown(track, { key: "Enter" });
    fireEvent.keyDown(track, { key: "Escape" });
    expect(screen.getByRole("status").textContent).toBe("C0 reads here");
    // A tap at a phone's width: the cursor moves to the slot ahead and the reading line says it.
    vi.spyOn(track, "getBoundingClientRect").mockReturnValue(DOMRect.fromRect({ x: 0, width: 390, height: 100 }));
    fireEvent.click(track, { clientX: 350 });
    expect(screen.getByRole("status").textContent).toBe(word);
    expect(onPick).not.toHaveBeenCalled();
    expect([...said.mock.calls, ...reading.mock.calls].some(([i]) => i === 3)).toBe(false);
  });

  it("a slot still measuring pulses in the live tone's ink, which the plot never names", () => {
    const { container } = draw([lane({ pulse: [2] })]);
    const pulse = container.querySelector("rect.tone-live");
    expect(pulse).not.toBeNull();
    expect(pulse?.getAttribute("stroke")).toBeNull();
  });

  it("past twelve slots a bar is a line, its interval a ribbon, a lone value its own dot", () => {
    const slots = Array.from({ length: 13 }, (_, i) => ({ key: `k${i}`, round: i, label: `C${i}`, ahead: false }));
    const values = slots.map((_, i) => (i === 4 ? 0.65 : i < 2 ? 0.4 : null));
    const { container } = render(
      <Plot axis={plotAxis(slots)} hint="" lanes={[lane({ series: [series({ values, lo: values.map((v) => v && v - 0.1), hi: values.map((v) => v && v + 0.1) })] })]} />,
    );
    // The ribbon closes one run; the line starts two; the lone .65 is a dot.
    expect(path(container, "fitness", 0).match(/Z/g)).toHaveLength(1);
    expect(path(container, "fitness", 1).match(/M/g)).toHaveLength(2);
    expect(path(container, "fitness", 2)).toContain("h0");
  });

  it("a second unit takes its own value axis, labelled with its unit", () => {
    const { container } = draw([lane({ series: [series({}), series({ key: "cost", unit: "usd", mark: "stack", grain: "round", values: [1, 2] })] })]);
    expect([...container.querySelectorAll("em")].map((e) => e.textContent)).toEqual(["score", "usd"]);
  });
  it("rotated, each subject is a lane on one domain; a cell lane draws a tile a slot, a blank where it holds none", () => {
    const rows = [
      { key: "a", label: "A", value: "+0.2", said: "A: +0.2", point: 0.2, lo: 0.1, hi: 0.3, className: "side-b" },
      { key: "b", label: "B", value: "unread", said: "B: unread", point: null, lo: null, hi: null },
    ];
    const { container } = render(<PlotRows rows={rows} domain={[0, 0.4]} reference={0} />);
    expect(screen.getAllByRole("img").map((r) => r.getAttribute("aria-label"))).toEqual(["A: +0.2", "B: unread"]);
    // One domain: A's point at half of it, its interval a quarter to three; B, unread, draws its rule alone.
    expect(container.querySelector("circle")?.getAttribute("cx")).toBe("50%");
    expect(container.querySelectorAll("circle")).toHaveLength(1);
    expect(container.querySelectorAll("line")).toHaveLength(3);
    cleanup();
    draw([{ key: "cells", label: "Fitness", current: null, said: () => "", cell: (i) => (i === 1 ? <PlotCell absent>·</PlotCell> : <PlotCell tone="success">{i}</PlotCell>) }]);
    const tiles = [...screen.getByRole("region", { name: "Fitness" }).querySelectorAll("span > span")];
    expect(tiles.map((t) => [t.textContent, t.className.includes("tone-success")])).toEqual([["0", true], ["·", false], ["2", true]]);
    // A lane nothing picks on or reads from is no control: its tiles answer for themselves.
    expect(screen.queryByRole("slider")).toBeNull();
  });
});
