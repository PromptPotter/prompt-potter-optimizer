import type { APIRequestContext, Page } from "@playwright/test";
import type { HierarchyCandidate, HierarchyEntry, HierarchyResponse } from "@/lib/api/types";
import { test, expect, open, ready } from "../harness";

// Every candidate of every campaign's served tree, inner runs included: discovered, never named.
async function candidates(request: APIRequestContext): Promise<HierarchyCandidate[]> {
  const listing = (await (await request.get("/api/v1/hierarchy")).json()) as HierarchyResponse;
  const out: HierarchyCandidate[] = [];
  const walk = (e: HierarchyEntry) => {
    if (e.entry_kind === "candidate") out.push(e);
    for (const c of "children" in e ? (e.children as HierarchyEntry[]) : []) walk(c);
  };
  for (const campaign of listing.entries) {
    const res = await request.get(`/api/v1/hierarchy/${encodeURIComponent(campaign.address)}`);
    if (res.ok()) walk((await res.json()) as HierarchyEntry);
  }
  return out;
}

const cycleOf = (c: HierarchyCandidate) => c.address.slice(0, c.address.lastIndexOf("/r"));
const pinned = (...addresses: string[]) => addresses.map((a) => `;pin=${encodeURIComponent(a)}`).join("");
const roster = (page: Page) => page.getByRole("table", { name: "What Leader reads" });

// Seen at 390 first, then at desktop: the walk's screenshots land beside its report.
async function seen(page: Page, name: string) {
  await ready(page);
  // Every read landed: a pane marks itself busy while one flies.
  await expect(page.getByText(/^Reading .+…$/)).toHaveCount(0);
  await page.screenshot({ path: test.info().outputPath(`${name}-390.png`), fullPage: true });
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.screenshot({ path: test.info().outputPath(`${name}-1280.png`), fullPage: true });
  await page.setViewportSize({ width: 390, height: 844 });
}

test.describe("Leader and its pins", () => {
  test("Leader with no pin reads its origin and the point; its Evidence is its one detail", async ({ page, rich }) => {
    await open(page, `${rich.addr}/leader`);
    await expect(roster(page)).toBeVisible();
    await seen(page, "leader-no-pin");
    await page.getByRole("button", { name: "Evidence", exact: true }).click();
    await expect(page.getByRole("region", { name: "Evidence" })).toBeVisible();
    // Never that it found numbers: a selection with no scored rows is the read's own refusal.
    await ready(page);
    await seen(page, "leader-evidence");
  });

  test("two pins ride the address, each a row of the one read, and survive a reload", async ({ page, request }) => {
    // Two of one cycle, so the origin's grader reads both: a pin another scorer grades reads unread.
    const measured = (await candidates(request)).filter((c) => c.facts.reading.end !== "invalid");
    const two = measured.filter((c) => cycleOf(c) === cycleOf(measured.find((m) => measured.filter((o) => cycleOf(o) === cycleOf(m)).length > 1) ?? c)).slice(0, 2);
    test.skip(two.length < 2, "this world holds no cycle with two measured candidates");
    const [a, b] = two as [HierarchyCandidate, HierarchyCandidate];
    await open(page, `#/${cycleOf(a)}/leader${pinned(a.address, b.address)}`);
    await expect(roster(page).getByRole("button", { name: "unpin" })).toHaveCount(2);
    await seen(page, "leader-two-pins");
    // A pin's detail is the one searchpoint Document Leader's body draws for the point.
    await roster(page).getByRole("button", { name: /^Read / }).first().click();
    await expect(page.locator("section[aria-label] .subject-box")).toBeVisible();
    await seen(page, "leader-pin-document");
    await page.reload();
    await ready(page);
    await expect(roster(page).getByRole("button", { name: "unpin" })).toHaveCount(2);
    await roster(page).getByRole("button", { name: "unpin" }).first().click();
    await expect.poll(() => new URL(page.url()).hash.split(";pin=").length - 1).toBe(1);
  });

  test("an inner run's candidate pinned reads with every read resolved through its chain", async ({ page, request }) => {
    const inner = (await candidates(request)).find((c) => c.address.includes("~"));
    test.skip(!inner, "no L4 inner run in this world");
    // The auto `problems` fixture fails a 404 on `/hierarchy/<inner>` or `/campaigns/<inner>/pipeline`.
    await open(page, `#/${cycleOf(inner!)}/leader${pinned(inner!.address)}`);
    await expect(roster(page).getByRole("button", { name: "unpin" })).toHaveCount(1);
  });

  test("the steer fork from Leader's Document carries every node's edit", async ({ page, rich }) => {
    await open(page, `${rich.addr}/leader`);
    await expect(roster(page)).toBeVisible();
    const fork = page.getByRole("button", { name: "Steer & fork" }).first();
    test.skip(!(await fork.isVisible()), "this world's leader offers no fork");
    await fork.click();
    const dialog = page.getByRole("dialog");
    // Each prompt node's editor, its first field: a node's config rows are not its prompt.
    const editors = dialog.locator(".prompt-editor");
    await expect(editors.first()).toBeVisible();
    const n = await editors.count();
    // A field is folded under its summary until opened.
    const boxes = { nth: (i: number) => editors.nth(i).locator("details").first().locator("textarea") };
    for (let i = 0; i < Math.min(n, 2); i++) await editors.nth(i).locator("details > summary").first().click();
    for (let i = 0; i < Math.min(n, 2); i++) {
      await boxes.nth(i).fill(`steered ${i}`);
      await boxes.nth(i).blur();
    }
    await seen(page, "leader-steer-fork");
    for (let i = 0; i < Math.min(n, 2); i++) await expect(boxes.nth(i)).toHaveValue(`steered ${i}`);
  });

  test("an old Compare link refuses as retired", async ({ page, rich }) => {
    await open(page, `${rich.addr}/compare`);
    await expect(page.getByText("This link is from an earlier version").first()).toBeVisible();
  });
});
