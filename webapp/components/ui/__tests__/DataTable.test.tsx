import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { DataTable, tableItems, type Column } from "../DataTable";

interface Row {
  id: string;
  v: number;
}
const COLS: readonly Column<Row>[] = [
  { id: "id", label: "Id", width: "80px", cell: (r) => r.id },
  { id: "v", label: "V", width: "80px", cell: (r) => String(r.v) },
];
const rowId = (r: Row) => r.id;

describe("DataTable", () => {
  it("renders rows in the order given — it has no sort of its own — and counts the served records", () => {
    render(
      <DataTable
        ariaLabel="t"
        columns={[...COLS, { id: "w", label: "W", width: "80px", wrap: true, cell: () => "" }]}
        rows={[
          { id: "b", v: 2 },
          { id: "a", v: 1 },
        ]}
        rowCount={40}
        getRowId={rowId}
      />,
    );
    const rows = screen.getAllByRole("row").slice(1);
    expect(rows.map((r) => r.textContent)).toEqual(["b2", "a1"]);
    expect(screen.getByRole("table").getAttribute("aria-rowcount")).toBe("40");
    expect(rows.map((r) => r.getAttribute("aria-rowindex"))).toEqual(["1", "2"]);
    // A wrapping column grows its row instead of truncating: no row height is fixed.
    expect(rows[0]!.style.height).toBe("");
    const cells = screen.getAllByRole("cell");
    expect(cells[2]!.className).not.toBe(cells[0]!.className);
    // Nothing to press and nothing to fold, and still one tab stop: the keys reach a scroller.
    expect(rows.map((r) => r.tabIndex)).toEqual([0, -1]);
  });

  it("folds a group on its press, whatever default it started from, and keeps the flip under its subject or offers none", () => {
    // No subject would keep a flip, so none is offered.
    const unkept = render(
      <DataTable
        ariaLabel="t"
        columns={COLS}
        subject={null}
        groups={[{ key: "g", header: "Group g", open: true, rows: [{ id: "x", v: 9 }] }]}
        getRowId={rowId}
      />,
    );
    expect(screen.getByRole<HTMLButtonElement>("button", { name: /Group g/ }).disabled).toBe(true);
    expect(screen.getByText("x")).toBeTruthy();
    unkept.unmount();
    const table = (
      <DataTable
        ariaLabel="t"
        columns={COLS}
        subject="c::folds"
        groups={[
          { key: "a", header: "Group a", open: true, rows: [{ id: "x", v: 1 }] },
          { key: "b", header: "Group b", rows: [{ id: "y", v: 2 }] },
        ]}
        getRowId={rowId}
      />
    );
    const first = render(table);
    expect(screen.getByText("x")).toBeTruthy();
    expect(screen.queryByText("y")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: /Group a/ }));
    fireEvent.click(screen.getByRole("button", { name: /Group b/ }));
    expect(screen.queryByText("x")).toBeNull();
    expect(screen.getByText("y")).toBeTruthy();
    // Unmounted and mounted again, the table draws what was left.
    first.unmount();
    render(table);
    expect(screen.queryByText("x")).toBeNull();
    expect(screen.getByText("y")).toBeTruthy();
    // The second record keeps its place in the count while the first is folded.
    expect(screen.getByText("y").closest("[role=row]")!.getAttribute("aria-rowindex")).toBe("2");
    // The one flat list a host steps over: a folded group's records are not in it.
    const groups = [{ key: "a", header: "a", rows: [{ id: "x", v: 1 }] }, { key: "b", header: "b", rows: [{ id: "y", v: 2 }] }];
    expect(tableItems({ groups }, rowId, ["g:b"], false).map((it) => it.key)).toEqual(["g:a", "g:b", "r:y"]);
  });

  it("marks the active row, reports a press, and moves one tab stop by the arrows", () => {
    const onRowClick = vi.fn();
    render(
      <DataTable
        ariaLabel="t"
        columns={COLS}
        rows={[
          { id: "a", v: 1 },
          { id: "b", v: 2 },
          { id: "c", v: 3 },
        ]}
        getRowId={rowId}
        activeRowId="b"
        onRowClick={onRowClick}
      />,
    );
    const rows = screen.getAllByRole("row").slice(1);
    expect(rows.map((r) => r.getAttribute("aria-current"))).toEqual([null, "true", null]);
    fireEvent.click(rows[0]!);
    expect(onRowClick).toHaveBeenCalledWith({ id: "a", v: 1 });
    // Tab enters on the active row and leaves in one stop; the arrows walk inside.
    expect(rows.map((r) => r.tabIndex)).toEqual([-1, 0, -1]);
    rows[1]!.focus();
    fireEvent.keyDown(rows[1]!, { key: "ArrowDown" });
    expect(document.activeElement).toBe(rows[2]);
    expect(rows.map((r) => r.tabIndex)).toEqual([-1, -1, 0]);
    fireEvent.keyDown(rows[2]!, { key: "Home" });
    expect(document.activeElement).toBe(rows[0]);
    fireEvent.keyDown(rows[0]!, { key: "Enter" });
    expect(onRowClick).toHaveBeenCalledTimes(2);
  });

  it("leaves a press on a control in a row to that control", () => {
    const onRowClick = vi.fn();
    const onCopy = vi.fn();
    const cols: readonly Column<Row>[] = [
      ...COLS,
      { id: "c", label: "", width: "40px", cell: () => <button type="button" onClick={onCopy}>copy</button> },
    ];
    render(
      <DataTable ariaLabel="t" columns={cols} rows={[{ id: "a", v: 1 }]} getRowId={rowId} onRowClick={onRowClick} />,
    );
    fireEvent.click(screen.getByText("copy"));
    fireEvent.keyDown(screen.getByText("copy"), { key: "Enter" });
    expect(onCopy).toHaveBeenCalledOnce();
    expect(onRowClick).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText("1"));
    expect(onRowClick).toHaveBeenCalledWith({ id: "a", v: 1 });
  });
});
