import type { ReactNode } from "react";
import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { Pane, PaneColumn, type PaneDetail } from "../Pane";

describe("Pane — the one frame of a view", () => {
  it("heads its column alone, and its one close steps a detail back before the column goes", () => {
    const closeColumn = vi.fn();
    const closeDetail = vi.fn();
    const view = (detail: PaneDetail | null): ReactNode => (
      <PaneColumn value={{ title: "Samples", reading: "rows", onClose: closeColumn }}>
        <Pane toolbar={<span>tools</span>} detail={detail}>
          <Pane toolbar={<span>inner</span>}>body</Pane>
        </Pane>
      </PaneColumn>
    );
    const { rerender } = render(view(null));
    expect(screen.getByRole("region", { name: "Samples" })).toBeTruthy();
    expect(screen.getAllByRole("heading")).toHaveLength(1);
    fireEvent.click(screen.getByRole("button", { name: "Close Samples" }));
    expect(closeColumn).toHaveBeenCalledOnce();

    rerender(view({ label: "Sample 3", onClose: closeDetail, children: <p>cell</p> }));
    // The opened detail holds the focus, so its keys reach it with the row that opened it hidden.
    expect(document.activeElement).toBe(screen.getByRole("region", { name: "Sample 3" }));
    expect(screen.getAllByRole("button", { name: /^Close / })).toHaveLength(1);
    fireEvent.click(screen.getByRole("button", { name: "Close Sample 3" }));
    fireEvent.keyDown(document.activeElement!, { key: "Escape" });
    expect(closeDetail).toHaveBeenCalledTimes(2);
    expect(closeColumn).toHaveBeenCalledOnce();
  });
});
