import { describe, expect, it } from "vitest";
import { NO_DIALS, dialsOf, dialsText, lensOf, maskOf, servedMask } from "../scoring-mask";

describe("dials — the one spelling the draft, the scoring block and the lens share", () => {
  it("drops a dial at 0 and orders by the served vocabulary, so one set is one string", () => {
    expect(dialsText({ tokens: 0.08, latency: 0.1, cost: 0 }, [])).toBe("latency=0.1,tokens=0.08");
    expect(dialsText({}, [])).toBe("");
  });

  it("drops a name that is not a dialable term rather than sending it", () => {
    expect(dialsText({ fitness: 0.5, nonsense: 0.2, cached: 0.1 }, [])).toBe("cached=0.1");
  });

  it("reads back what the server canonicalized, skipping a malformed pair", () => {
    expect(dialsOf("tokens=0.08, latency=0.1")).toEqual({ tokens: 0.08, latency: 0.1 });
    expect(dialsOf("tokens=,=0.2,cost=x")).toEqual({});
    expect(dialsOf("")).toEqual({});
  });
});

describe("lensOf", () => {
  it("mints a `dials:` lens and never a formula — the server owns the anchors", () => {
    expect(lensOf({ kind: "dials", weights: { tokens: 0.08 } }, [], null)).toBe("dials:tokens=0.08");
  });

  it("is null when nothing is asked: every dial off, a blank expression", () => {
    expect(lensOf(NO_DIALS, [], null)).toBeNull();
    expect(lensOf({ kind: "dials", weights: { tokens: 0 } }, [], null)).toBeNull();
    expect(lensOf({ kind: "expression", lens: "  " }, [], null)).toBeNull();
  });

  it("passes an expression through verbatim", () => {
    expect(lensOf({ kind: "expression", lens: " abort:floor " }, [], null)).toBe("abort:floor");
  });

  it("never sends the served criterion as a lens, as its formula or its dials", () => {
    const formula = { formula: "fitness", mask: servedMask("fitness", null) };
    expect(lensOf({ kind: "expression", lens: "score:fitness" }, [], formula)).toBeNull();
    expect(lensOf({ kind: "expression", lens: "score:fitness - cost" }, [], formula)).toBe("score:fitness - cost");
    const noDials = { formula: "fitness", mask: servedMask("fitness", {}) };
    expect(lensOf({ kind: "expression", lens: "score:fitness" }, [], noDials)).toBeNull();
    const dials = { formula: "fitness * 0.9", mask: servedMask("fitness * 0.9", { tokens: 0.08 }) };
    expect(lensOf({ kind: "dials", weights: { tokens: 0.08, latency: 0 } }, [], dials)).toBeNull();
  });
});

describe("maskOf", () => {
  it("re-opens a `dials:` lens as its dials, which mint that lens again", () => {
    const lens = "dials:latency=0.1,tokens=0.08";
    expect(maskOf(lens)).toEqual({ kind: "dials", weights: { latency: 0.1, tokens: 0.08 } });
    expect(lensOf(maskOf(lens), [], null)).toBe(lens);
  });

  it("re-opens any other lens as an expression, never decomposed into weights", () => {
    expect(maskOf("score:fitness - cost")).toEqual({ kind: "expression", lens: "score:fitness - cost" });
  });
});

describe("servedMask", () => {
  it("is the served dials where the formula is the anchored shape", () => {
    expect(servedMask("fitness * (0.92 + 0.08 * 692.0 / max(692.0, tokens))", { tokens: 0.08 })).toEqual({
      kind: "dials",
      weights: { tokens: 0.08 },
    });
  });

  it("is the formula verbatim where no dials were served, and no dials before run init", () => {
    expect(servedMask("fitness - 0.1 * degraded", null)).toEqual({
      kind: "expression",
      lens: "score:fitness - 0.1 * degraded",
    });
    expect(servedMask(null, null)).toBe(NO_DIALS);
  });
});
