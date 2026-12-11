import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { Matrix, type MatrixCell } from "../Matrix";

describe("Matrix", () => {
  it("draws each pair's cell in the order given, keeps unscored, errored and unmeasured apart, and walks a row by the arrows", () => {
    const press = vi.fn();
    const cells: Record<string, MatrixCell> = {
      "s1/a": { label: "a · s1 · 100%", mark: "100%", press },
      "s1/b": { label: "a · s1 · errored", mark: "x", press },
      "s2/a": { label: "a · s2 · unscored", mark: "?", press },
    };
    render(
      <Matrix
        ariaLabel="m"
        rows={[
          { key: "s2", label: "s2" },
          { key: "s1", label: "s1" },
        ]}
        columns={[
          { key: "a", label: "A" },
          { key: "b", label: "B" },
        ]}
        cell={(row, column) => cells[`${row}/${column}`] ?? null}
      />,
    );
    expect(screen.getByRole("table").getAttribute("aria-rowcount")).toBe("2");
    const rows = screen.getAllByRole("row").slice(1);
    expect(rows.map((r) => r.textContent)).toEqual(["s2?", "s1100%x"]);
    // The pair nothing measured draws no cell: neither a mark nor a control.
    const drawn = rows.map((r) => [...r.querySelectorAll("[role=cell]")].map((c) => c.querySelector("[aria-label]")?.textContent ?? null));
    expect(drawn).toEqual([["?", null], ["100%", "x"]]);
    // One tab stop for the whole matrix; right enters the row's cells, left steps back out to it.
    expect(rows.map((r) => r.tabIndex)).toEqual([0, -1]);
    rows[0]!.focus();
    fireEvent.keyDown(rows[0]!, { key: "ArrowDown" });
    expect(document.activeElement).toBe(rows[1]);
    fireEvent.keyDown(rows[1]!, { key: "ArrowRight" });
    fireEvent.keyDown(document.activeElement!, { key: "ArrowRight" });
    expect(document.activeElement).toBe(screen.getByRole("button", { name: "a · s1 · errored" }));
    fireEvent.click(document.activeElement!);
    expect(press).toHaveBeenCalledOnce();
    fireEvent.keyDown(document.activeElement!, { key: "ArrowLeft" });
    fireEvent.keyDown(document.activeElement!, { key: "ArrowLeft" });
    expect(document.activeElement).toBe(rows[1]);
  });
});
