import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { ProposeFromRows } from "../IngestConversation";

const NO_KEY = "No openrouter key is held by this account or this box.";

describe("ProposeFromRows — a paid turn reads the draft's served refusal, as Start does", () => {
  afterEach(cleanup);

  it("a keyless upload's Propose is disabled beside its refusal", () => {
    const refusal = {
      code: "no_api_key" as const,
      message: NO_KEY,
      details: {},
      next_acts: [],
      notes: [],
    };
    render(<ProposeFromRows refusal={refusal} onPropose={() => {}} />);
    expect(
      screen.getByRole("button", { name: "Propose it from the rows" }),
    ).toHaveProperty("disabled", true);
    expect(screen.getByText(NO_KEY)).toBeTruthy();
  });
});
