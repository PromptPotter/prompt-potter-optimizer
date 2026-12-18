import { test, expect, open, press, ready, showSidebar, hideSidebar } from "../harness";

test.describe("records", () => {
  test("Compare mounts, and a campaign can be ticked into the comparison", async ({
    page,
    rich,
  }) => {
    await open(page, `${rich.addr}/compare`);
    await showSidebar(page);
    const tick = page.getByRole("button", { name: "Add to the comparison" }).first();
    await press(tick);
    await hideSidebar(page);
    await ready(page);
    await expect(page.locator("#view-compare")).toBeVisible();
    // Never that it found numbers: `/evidence` 400s on a campaign whose origin never ran.
    await expect(page.locator("#main-content")).toBeVisible();
  });

  test("Files lists the campaign's on-disk record", async ({ page, rich }) => {
    await open(page, `${rich.addr}/samples/files`);
    const files = page.locator("#view-files");
    await expect(files.locator(".tree-pane").getByRole("button").first()).toBeVisible();
    await files.screenshot({ path: test.info().outputPath("files-390.png") });
    // The trajectory under the samples' matrix says how the rounds' rows ran, in the served word.
    await page.getByRole("button", { name: "More measurement options" }).click();
    await page.getByRole("menuitemradio", { name: "Matrix" }).click();
    const trajectory = page.getByRole("region", { name: "Sample trajectory" });
    await expect(trajectory).toBeVisible();
    // The walk world's rounds ran their rows differently (random, cold, informative): each row says its own.
    await expect(trajectory.locator('[title^="rows "]').first()).toBeAttached();
    await trajectory.screenshot({ path: test.info().outputPath("trajectory-390.png") });
    await page.setViewportSize({ width: 1280, height: 900 });
    await files.screenshot({ path: test.info().outputPath("files-1280.png") });
    await trajectory.screenshot({ path: test.info().outputPath("trajectory-1280.png") });
    // The run card's roster: at rest (the walk world holds no live walk), its rank column.
    await page.setViewportSize({ width: 390, height: 844 });
    await open(page, `${rich.addr}/chat`);
    const roster = page.getByRole("region", { name: "This run" });
    await expect(roster.getByRole("table", { name: "The samples, hardest first" })).toBeVisible();
    await roster.screenshot({ path: test.info().outputPath("roster-390.png") });
    await page.setViewportSize({ width: 1280, height: 900 });
    await roster.screenshot({ path: test.info().outputPath("roster-1280.png") });
  });

  test("Files opens a document without crashing the view", async ({ page, rich }) => {
    await open(page, `${rich.addr}/files`);
    const tree = page.locator("#view-files .tree-pane");
    // A file is a row with nothing to fold; the first is waited for, never counted before it draws.
    const file = tree.locator('[role="treeitem"]:not([aria-expanded])').first();
    await expect(file).toBeVisible();
    await file.click();
    await ready(page);
  });
});
