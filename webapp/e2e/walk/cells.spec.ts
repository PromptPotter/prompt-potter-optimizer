import type { APIRequestContext } from "@playwright/test";
import { CYCLE_PATH_HOP_SEP, type HierarchyCycle, type HierarchyEntry } from "@/lib/api/types";
import { encodeCyclePath, pathOfAddress, type CyclePath } from "@/lib/ids";
import { test, expect, open, campaigns, DASHBOARD_VIEWS } from "../harness";
import { DESKTOP } from "../world";

const API = "/api/v1";

// A cell and the name the tree row draws for it (`ForestRows`), so the walk clicks what the operator
// reads: an inner campaign's one cycle folds into its campaign's row, which draws its outline's label.
type Cell = { cycle: HierarchyCycle; row: string };
type Found = { outer: CyclePath; named: HierarchyCycle[]; row: string };

const hashOf = (path: CyclePath) => `#/${encodeCyclePath(path)}`;
const escape = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

// The campaigns an outer's read outlines one hop down: each serves its own entry at its own address.
function innerOf(n: HierarchyEntry, out: string[] = []): string[] {
  for (const c of n.children) {
    if (c.entry_kind === "inner_campaign" && c.address.split(CYCLE_PATH_HOP_SEP).length === 2) out.push(c.address);
    innerOf(c, out);
  }
  return out;
}

async function read(request: APIRequestContext, address: string): Promise<HierarchyEntry | null> {
  const res = await request.get(`${API}/hierarchy/${encodeURIComponent(address)}`);
  return res.ok() ? ((await res.json()) as HierarchyEntry) : null;
}

// Each cell an inner campaign measures, off its own read.
async function cellsOf(request: APIRequestContext, outer: HierarchyEntry): Promise<Cell[]> {
  const out: Cell[] = [];
  for (const address of innerOf(outer)) {
    const inner = await read(request, address);
    if (inner?.entry_kind !== "campaign") continue;
    for (const c of inner.children) {
      if (c.facts.task &&pathOfAddress(c.address).length === 2) {
        out.push({ cycle: c, row: inner.label });
      }
    }
  }
  return out;
}

// Discover, never name: the first outer campaign serving a cell.
async function outerServing(request: APIRequestContext): Promise<Found | null> {
  for (const c of await campaigns(request)) {
    const outer = await read(request, c.id);
    if (outer === null) continue;
    const cells = await cellsOf(request, outer);
    // Two arms measure one task, so a name may draw several rows: any of them is a correct landing.
    const first = cells[0];
    if (first) {
      const named = cells.filter((y) => y.row === first.row).map((y) => y.cycle);
      return { outer: [{ campaignId: c.id, cycleId: c.cycleId }], named, row: first.row };
    }
  }
  return null;
}

// A phone's sidebar is the list screen, never beside the view it drills from (responsive.spec).
test("a seat cell drills into the inner run that measured it", DESKTOP, async ({ page, request }) => {
  const found = await outerServing(request);
  // The walk world nests an L4 campaign (`offline_run.py::Plan.walk`), so a world without one is a failure.
  expect(found, "no campaign in this workspace serves a seat cell").not.toBeNull();
  const { outer, named, row: name } = found!;
  await open(page, `${hashOf(outer)}${DASHBOARD_VIEWS}`);

  // The row's name opens on its model's vendor mark, then the label.
  const row = page.getByRole("button", { name: new RegExp(`(^|\\s)${escape(name)}(\\s|$)`) }).first();
  // No row opens itself (`view-state.ts::useOpenRow`): the viewed campaign is opened down to its cells.
  const viewed = page.locator(".sidebar-tree-family.selected");
  await expect(viewed).toBeVisible({ timeout: 60_000 });
  const own = viewed.getByRole("button", { name: "Expand" });
  if (await own.count()) await own.click();
  // An opened campaign reads its subtree before it draws a row (`ForestRows.tsx::RunSubtree`): open one
  // level more only once no read is in flight, never on a glance taken while one is.
  const reading = page.getByText(/^Reading its candidates/);
  await expect(async () => {
    if (await row.isVisible()) return;
    await expect(reading).toHaveCount(0);
    if (await row.isVisible()) return;
    await viewed.locator("xpath=following::button[@aria-label='Expand'][1]").click();
    throw new Error(`opened one level more toward seat cell ${name}`);
  }, `the tree lists no row for seat cell ${name}`).toPass({ timeout: 60_000, intervals: [1_000] });
  await row.click();

  // The row is its inner campaign's line: the hash names that campaign (`[<chain>~]<campaign>`), no cycle.
  const landedOn = () => {
    const hash = new URL(page.url()).hash;
    return named.find((c) => new RegExp(`^#/${escape(c.parent ?? "")}(/|;|$)`).test(hash)) ?? null;
  };
  await expect
    .poll(() => landedOn() !== null, { message: `${name} did not drill to a hop it names` })
    .toBe(true);
});
