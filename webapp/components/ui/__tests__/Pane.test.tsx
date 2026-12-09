import type { ReactNode } from "react";
import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { Pane, PaneColumn, type PaneDetail } from "../Pane";

describe("Pane — the one frame of a view", () => {
  it("heads its column alone; a detail opened inside takes the focus, its keys and closes, and hands the focus back", () => {
    const closeColumn = vi.fn();
    const closeDetail = vi.fn();
    const view = (detail: PaneDetail | null): ReactNode => (
      <>
        <button>elsewhere</button>
        <PaneColumn value={{ title: "Samples", reading: "rows", onClose: closeColumn }}>
          <Pane toolbar={<button>row</button>} detail={detail}>
            <Pane toolbar={<span>inner</span>}>
              <button onKeyDown={(e) => e.key === "Escape" && e.preventDefault()}>menu</button>
            </Pane>
          </Pane>
        </PaneColumn>
      </>
    );
    const cell = { label: "Sample 3", onClose: closeDetail, children: <p>cell</p> };
    const { rerender } = render(view(null));
    expect(screen.getByRole("region", { name: "Samples" })).toBeTruthy();
    expect(screen.getAllByRole("heading")).toHaveLength(1);
    fireEvent.click(screen.getByRole("button", { name: "Close Samples" }));
    expect(closeColumn).toHaveBeenCalledOnce();

    const row = screen.getByRole("button", { name: "row" });
    row.focus();
    rerender(view(cell));
    expect(document.activeElement).toBe(screen.getByRole("region", { name: "Sample 3" }));
    // The detail's close: in its own head beside the body, in the column's head on a phone (CSS picks one).
    for (const close of screen.getAllByRole("button", { name: "Close Sample 3" })) fireEvent.click(close);
    fireEvent.keyDown(document.activeElement!, { key: "Escape" });
    expect(closeDetail).toHaveBeenCalledTimes(3);
    expect(closeColumn).toHaveBeenCalledOnce();
    rerender(view(null));
    expect(document.activeElement).toBe(row);

    // Opened from outside the pane, the detail leaves the focus where it is; an Escape a control
    // inside spent (an open menu's) is not the detail's.
    const elsewhere = screen.getByRole("button", { name: "elsewhere" });
    elsewhere.focus();
    rerender(view(cell));
    expect(document.activeElement).toBe(elsewhere);
    fireEvent.keyDown(screen.getByRole("button", { name: "menu" }), { key: "Escape" });
    expect(closeDetail).toHaveBeenCalledTimes(3);
  });
});
