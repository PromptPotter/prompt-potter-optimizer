import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { Lanes } from "../Lanes";

const LANES = [
  { key: "a", label: "Fitness", sub: "per candidate", body: <canvas />, bleed: true },
  { key: "b", label: "Timeline", sub: "every step", control: <button type="button">earlier</button>, body: <svg /> },
];

describe("Lanes", () => {
  it("names each lane and carries its control", () => {
    render(<Lanes lanes={LANES} plot={{ left: 30, rightGutter: 4 }} playhead={null} />);
    expect(screen.getByRole("region", { name: "Fitness" }).textContent).toContain("per candidate");
    const timeline = screen.getByRole("region", { name: "Timeline" });
    expect(timeline.contains(screen.getByRole("button", { name: "earlier" }))).toBe(true);
  });

  it("draws one playhead, at its fraction of the plot, only when there is a plot to cross", () => {
    const { container, rerender } = render(<Lanes lanes={LANES} plot={null} playhead={0.25} />);
    expect(container.querySelector("[style*='--at']")).toBeNull();
    rerender(<Lanes lanes={LANES} plot={{ left: 30, rightGutter: 4 }} playhead={0.25} />);
    expect(container.querySelectorAll("[style*='--at']")).toHaveLength(1);
  });
});
