import { render } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { Chart as ChartJS, type PointElement } from "chart.js";
import type { ArmReading, LineArm, Said } from "@/lib/api/types";
import type { CandidateBar } from "@/lib/types";
import { candidateBars, indexLineage } from "@/lib/derivations";
import { SERVED, fixture } from "@/lib/test-fixtures";
import { FitnessChart } from "../FitnessChart";
import type { SeriesCtx } from "../series";

// jsdom paints no canvas and lays out no box: chart.js draws on a context that answers every call,
// in a frame as wide as the viewport less the card's gutters, and the chart is read off its points.
const GUTTERS_PX = 48;
const PLOT_H_PX = 240;
const inert = (canvas: HTMLCanvasElement): CanvasRenderingContext2D => {
  const ctx: CanvasRenderingContext2D = new Proxy({} as CanvasRenderingContext2D, {
    get: (_, key) =>
      key === "canvas"
        ? canvas
        : key === "measureText"
          ? () => ({ width: 0 })
          : key === "getLineDash"
            ? () => []
            : () => ctx,
    set: () => true,
  });
  return ctx;
};

beforeEach(() => {
  vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockImplementation(function (
    this: HTMLCanvasElement,
  ) {
    return inert(this);
  });
  // Stubbed, never assigned: files share a worker (`vitest.config.ts`), and the one teardown
  // (`dom-setup.ts`) unstubs what a fact stubbed. A responsive chart watches its frame; jsdom never resizes one.
  vi.stubGlobal(
    "ResizeObserver",
    class {
      observe() {}
      unobserve() {}
      disconnect() {}
    },
  );
  // jsdom has no media queries: the chart asks only `prefers-reduced-motion`.
  vi.stubGlobal("matchMedia", (query: string) => ({
    matches: false,
    media: query,
    addEventListener() {},
    removeEventListener() {},
  }));
  vi.spyOn(HTMLElement.prototype, "getBoundingClientRect").mockImplementation(() =>
    DOMRect.fromRect({ width: window.innerWidth - GUTTERS_PX, height: PLOT_H_PX }),
  );
});

afterEach(() => {
  vi.restoreAllMocks();
});

function bar(i: number, overlap: number | null, reading: Partial<ArmReading> = {}): CandidateBar {
  const node = fixture("HierarchyCandidate", { address: `c/r${i + 1}/k${i}` });
  node.facts.reading = fixture("ArmReading", {
    arm: { round: i + 1, key: `k${i}`, label: `C${i + 1}` },
    samples: { ...SERVED.ArmReading.samples, cached_share: null },
    ...reading,
  });
  return {
    key: node.address,
    idx: i,
    label: node.label,
    node,
    reading: node.facts.reading,
    inFlight: false,
    overlap:
      overlap === null ? null : { arm: node.facts.reading.arm, rate: overlap, unit: "rate", n: 12 },
    verify: null,
    bench: null,
  };
}

const OVERLAP = [0.44, null, 0.59, null, 0.65, null, null, null, null, null, null, null, null];

function drawn(views: CandidateBar[]): ChartJS {
  const ctx: SeriesCtx = {
    metrics: new Set(["fitness"]),
    showMask: false,
    showCache: false,
    showOverlap: true,
    views,
    overlapBasis: 12,
    benchBasis: null,
    displayMetric: "fitness",
  };
  const { container } = render(
    <FitnessChart
      ctx={ctx}
      selectedKey={null}
      onSelect={() => {}}
      divergenceBoundary={null}
      inFlightIndices={[]}
      onGeometry={() => {}}
    />,
  );
  const chart = ChartJS.getChart(container.querySelector("canvas")!)!;
  expect(chart.data.labels).toHaveLength(views.length);
  return chart;
}

// The overlap series' drawn dot radius at each slot.
function overlapDots(views: CandidateBar[]): number[] {
  const chart = drawn(views);
  const di = chart.data.datasets.findIndex((d) => d.label === "overlap");
  return chart.getDatasetMeta(di).data.map((p) => (p as PointElement).options.radius);
}

describe("a bar draws its line row, whatever version the tree was read at", () => {
  it("shows no value from a tree read one version behind the dashboard", () => {
    vi.stubGlobal("innerWidth", 375);
    const arm = { round: 1, key: "a", label: "C1.1" };
    const old = fixture("HierarchyCandidate", { address: "camp__aaaaaa/cycle_root/r1/a" });
    old.facts = {
      ...old.facts,
      reading: fixture("ArmReading", { arm, own: fixture("OwnLevel", { fitness: fixture("Estimate", { value: 0.31 }) }) }),
    };
    const viewedNode = fixture("HierarchyCycle", {
      address: "camp__aaaaaa/cycle_root",
      children: [fixture("HierarchyRound", { address: "camp__aaaaaa/cycle_root/r1", children: [old] })],
    });
    const index = indexLineage(fixture("HierarchyCampaign", { address: "camp__aaaaaa", children: [viewedNode] }));
    const short: Said = { key: "arm_count", tone: "quiet", label: "Partial panel", value: "9/12", sub: null, detail: null };
    const reading = fixture("ArmReading", {
      arm,
      own: fixture("OwnLevel", { fitness: fixture("Estimate", { value: 0.7 }) }),
      samples: { ...SERVED.ArmReading.samples, scored: 9, own: 9, caught: 0, count: short, cached_share: null },
    });
    const line = [
      { address: old.address, reading, in_flight: false, verify: null, bench: null, overlap: { arm, rate: 0.55, unit: "rate", n: 12 } },
    ] satisfies LineArm[];
    const views = candidateBars({ index, viewedNode, line, every: true });
    expect(views.map((v) => v.key)).toEqual([old.address]);
    const values = drawn(views).data.datasets.flatMap((d) => d.data);
    expect(values).toContain(0.55);
    expect(values).toContain(0.7);
    expect(values).not.toContain(0.31);
    expect(views[0]?.reading?.samples.count).toEqual(short);
  });
});

describe("a value between nulls draws its own mark in line mode", () => {
  it("marks the .65 of a 13-bar overlap column at phone width", () => {
    vi.stubGlobal("innerWidth", 375);
    expect(overlapDots(OVERLAP.map((o, i) => bar(i, o)))[4]).toBeGreaterThan(0);
  });

  it("marks it on a slot too narrow for the dots a joined line can spare", () => {
    vi.stubGlobal("innerWidth", GUTTERS_PX + 13 * 3);
    const dots = overlapDots(OVERLAP.map((o, i) => bar(i, o)));
    expect(dots[0]).toBeGreaterThan(0);
    expect(dots[4]).toBeGreaterThan(0);
  });

  it("marks it when its own walk stopped short of its panel", () => {
    vi.stubGlobal("innerWidth", GUTTERS_PX + 13 * 3);
    const views = OVERLAP.map((o, i) => bar(i, o, i === 4 ? { walked_short: true } : {}));
    expect(overlapDots(views)[4]).toBeGreaterThan(0);
  });
});
