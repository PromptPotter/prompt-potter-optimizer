import { test, expect, open, ready, DASHBOARD_VIEWS } from "../harness";

test.beforeEach(async ({ page, rich }) => {
  await open(page, `${rich.addr}${DASHBOARD_VIEWS}`);
});

test.describe("dashboard", () => {
  test("draws the pipeline graph", async ({ page }) => {
    await page.locator("#view-optimizer").scrollIntoViewIfNeeded();
    const graph = page.getByRole("img", { name: "Pipeline graph" });
    await expect(graph).toBeVisible();
    await expect(graph.getByRole("button").first()).toBeVisible();
  });

  test("offers the candidates card and its bar channels", async ({ page }) => {
    await expect(page.getByRole("group", { name: "Bars" })).toBeVisible();
    for (const name of ["fitness", "composite"]) {
      await expect(page.getByRole("button", { name }).first()).toBeVisible();
    }
  });

  test("the chronology is the candidates' third lane, and a step picked reads below it", async ({ page }) => {
    // The steps wait on three reads, which lag well past 15s after the account spec.
    const steps = page.getByRole("region", { name: "Timeline" }).getByRole("slider");
    await expect(steps).toBeVisible({ timeout: 60_000 });
    const card = page.locator("#view-candidates");
    await card.screenshot({ path: test.info().outputPath("candidates-head-390.png") });
    await steps.focus();
    await page.keyboard.press("Home");
    await expect(steps).toHaveAttribute("aria-valuenow", "0");
    await page.keyboard.press("Enter");
    // The moment's read lands with the head's later candidates as ahead slots, unvalued.
    await expect(card.locator("[data-ahead]").first()).toBeAttached();
    await card.screenshot({ path: test.info().outputPath("candidates-moment-390.png") });
    await page.locator("#view-spend").screenshot({ path: test.info().outputPath("spend-moment-390.png") });
    await page.setViewportSize({ width: 1280, height: 900 });
    await expect(card.locator("[data-ahead]").first()).toBeAttached();
    await card.screenshot({ path: test.info().outputPath("candidates-moment-1280.png") });
    await page.locator("#view-spend").screenshot({ path: test.info().outputPath("spend-moment-1280.png") });
  });

  test("a served object in scope can be copied", async ({ page }) => {
    // A narrow column folds the card's trailing actions behind its ⋯ (`ToolbarFold`, at `--bp-sm`),
    // drawn in the same row as them: once the ⋯ is up, an unfolded copy is up too.
    const more = page.getByRole("button", { name: "More candidate options" });
    await expect(more).toBeVisible();
    const copy = page.getByRole("button", { name: /Copy this run's candidates/ });
    if ((await copy.filter({ visible: true }).count()) === 0) await more.click();
    await expect(copy.filter({ visible: true })).toBeVisible();
  });

  test("the round charts draw, and survive a poll", async ({ page }) => {
    await page.locator("#view-spend").scrollIntoViewIfNeeded();
    // Sit through a poll: the spend map arrives on the wire, not at mount.
    const lane = page.locator("#view-spend").getByRole("slider", { name: "Spend" });
    await expect(lane).toBeVisible();
    await expect(lane.locator("[data-series] path").first()).toBeAttached();
    await page.waitForTimeout(6000);
    await ready(page);
  });

  test("the remote control opens on the served run's limits", async ({ page }) => {
    // `RemotePanel` mounts only when open, so its read of the cycle's caps renders nowhere else.
    const remote = page.getByRole("group", { name: "Campaign remote control" });
    await remote.getByRole("button", { name: "Job status and configuration" }).click();
    const panel = page.getByRole("region", { name: "Job status and configuration" });
    await expect(panel.getByText("Finishing criteria")).toBeVisible();
    // The world's run ended on its round budget: the cap stands armed at a whole count.
    await expect(panel.getByRole("spinbutton", { name: "Round cap in rounds" })).toHaveValue(/^[1-9]\d*$/);
  });

  test("every chart is named for a screen reader", async ({ page }) => {
    // A chart is a Plot's lanes: each a named region, and each one read at a cursor a named slider.
    await expect(page.locator("#view-candidates").getByRole("slider").first()).toBeVisible();
    const unnamed = await page.locator("[role='slider']:not([aria-label]), canvas").count();
    expect(unnamed, "a lane is on screen with no accessible name, or a <canvas> drew one").toBe(0);
  });
});
