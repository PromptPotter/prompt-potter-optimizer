import { describe, expect, it } from "vitest";
import { readWeights, weighables, writeWeights, type Weights } from "../criterion-text";

const TERMS = weighables([]);
const read = (text: string) => readWeights(text, "fitness", TERMS);

describe("a criterion's sliders and its text", () => {
  it("reads back every set of weights it wrote, and bends no other text into sliders", () => {
    const sets: Weights[] = [{}, Object.fromEntries(TERMS.map((t, i) => [t.name, 1 / (i + 1)]))];
    for (const { name } of TERMS) for (const w of [1, 0.29, 0.005, 1e-7]) sets.push({ [name]: w });
    for (const weights of sets) expect(read(writeWeights("fitness", weights, TERMS))).toEqual(weights);
    expect(writeWeights("fitness", { errored: 0 }, TERMS)).toBe("fitness");

    for (const text of [
      "",
      "fitness_2",
      "fitness * 0.5",
      "fitness * (1 - 0.10 * errored)",
      "fitness * (1 - 2 * errored)",
      "fitness * (1 - 0 * errored)",
      "fitness * (1 - 0.1 * errored) + 0.1",
      "fitness * (1 - 0.1 * errored) * (1 - 0.1 * errored)",
      "fitness * ((1 - 0.2) + 0.3 * cached)",
    ])
      expect(read(text), text).toBeNull();
  });
});
