import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { clearReadCache } from "@/lib/read-cache";
import { fixture } from "@/lib/test-fixtures";
import { InWorkspace, anonymous } from "@/lib/test-utils/in-workspace";
import { RunLimitsControl, countText } from "../RunLimitsControl";

// A spend read against another book than its cap's, or a clamp left unsaid, misleads a spend.
describe("the finishing criteria read each cap against its own book", () => {
  beforeEach(() => {
    clearReadCache(true);
    vi.stubGlobal("fetch", anonymous);
  });

  it("meters only a capped axis, and says what the allowance clamped", () => {
    const caps = [
      fixture("CapReading", {
        axis: "usd",
        asked: 20,
        armed: 10,
        used: 0.45,
        meter: "bill",
        count: null,
        fill: 0.045,
        clamped_by: "allowance",
      }),
      fixture("CapReading", {
        axis: "tokens",
        asked: null,
        armed: null,
        used: 4500,
        meter: "bill",
        count: null,
        fill: null,
        clamped_by: null,
      }),
    ];
    render(
      <InWorkspace>
        <RunLimitsControl caps={caps} overshoot={false} overshot={null} />
      </InWorkspace>,
    );
    const meters = screen.getAllByRole("meter");
    expect(meters.map((m) => m.getAttribute("aria-label"))).toEqual([
      "Spend used",
    ]);
    expect(meters[0]!.getAttribute("value")).toBe("0.045");
    expect(
      screen.getByText(/asked \$20\.00 → armed \$10\.00: allowance/),
    ).toBeTruthy();
  });

  it("says an unreported send's price is unknown, never a zero, and omits a part never held", () => {
    const count = {
      billed: { usd: 0.4 },
      unreported: { usd: 0.05 },
      set_aside: {},
      out: {},
    };
    const said = countText("usd", count);
    expect(said).toMatch(/\$0\.400 billed/);
    expect(said).toMatch(/\$0\.0500 unreported: price unknown/);
    expect(said).not.toMatch(/set aside/);
    expect(countText("usd", { ...count, unreported: {} })).not.toMatch(/unreported/);
  });
});
