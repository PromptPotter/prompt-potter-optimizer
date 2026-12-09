import { LEAF_INFO } from "@/lib/api/types";
import { test, expect, open, ready, showSidebar } from "../harness";

const TABS = [
  ["profile", "Profile"],
  ["usage", "Usage & limits"],
  ["keys", "API keys"],
  ["activity", "Activity"],
  ["storage", "Storage"],
  ["preferences", "Preferences"],
  ["about", "About this unit"],
] as const;

const account = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Account" });

// The nav's own: a tab body may link another tab by its label. A narrow column folds the tabs behind
// ⋯ (`ToolbarFold`, at `--bp-sm`; drawn only then), which a pick shuts in its own event: read at
// once, never waited.
async function navButton(page: import("@playwright/test").Page, label: string) {
  // The ⋯ draws with the nav, so once the nav is up its visibility is the fold's; the pane is up
  // before its lazy body, the nav with it.
  await expect(account(page).getByRole("navigation", { name: "Account tabs" })).toBeVisible();
  const fold = account(page).getByRole("button", { name: "Account tabs" });
  if (await fold.isVisible()) {
    const folded = page.getByRole("group", { name: "Account tabs" });
    expect(await folded.isVisible(), "the tab fold stood open past a pick").toBe(false);
    await fold.click();
  }
  return page
    .locator('nav[aria-label="Account tabs"], [role="group"][aria-label="Account tabs"]')
    .getByRole("button", { name: label, exact: true })
    .filter({ visible: true });
}

test.describe("account", () => {
  test("opens from the sidebar", async ({ page }) => {
    await open(page);
    await showSidebar(page);
    await page.getByRole("button", { name: "Open account" }).click();
    await expect(account(page)).toBeVisible();
  });

  for (const [tab, label] of TABS) {
    test(`deep-links to the ${tab} tab`, async ({ page }) => {
      await open(page, `#/account=${tab}`);
      await expect(await navButton(page, label)).toBeVisible();
    });
  }

  test("walks every tab in one session", async ({ page }) => {
    await open(page, "#/account=profile");
    for (const [tab, label] of TABS) {
      await (await navButton(page, label)).click();
      await expect.poll(() => new URL(page.url()).hash).toContain(`/account=${tab}`);
    }
  });

  test("closing the view returns to what was open beside it", async ({ page }) => {
    await open(page, "#/chat/account=storage");
    await page.getByRole("button", { name: "Close Account" }).click();
    await expect(account(page)).toBeHidden();
    await ready(page);
  });

  // A finger, not `press`: a phone's `click()` is a mouse (`harness.ts::press`), which never walks the
  // card's tap-to-open (`HoverCard`'s `pointerup`).
  test("a tapped term opens its card on a phone", async ({ page, rich }) => {
    void rich; // skips a world with no campaign on disk to split
    await open(page, "#/account=storage");
    await account(page).locator("summary.wstorage-item").first().tap();
    const term = account(page).locator(".leaf-split dt [tabindex]").first();
    const label = (await term.textContent())!;
    const leaf = Object.values(LEAF_INFO).find((info) => info.label === label)!;
    await term.tap();
    await expect(page.getByRole("note")).toHaveText(leaf.description);
  });

  // The walk is the auth-open box's host, which acts through its browser and mints no bearer.
  test("offers the host no token to mint, and lists none", async ({ page }) => {
    await open(page, "#/account=keys");
    await expect(account(page).getByText("No token yet.")).toBeVisible();
    await expect(account(page).getByRole("textbox", { name: "New token name" })).toHaveCount(0);
    await page.screenshot({ path: test.info().outputPath("account-tokens.png") });
  });

  test("never claims a verification the brand does not declare", async ({ page, request }) => {
    await open(page, "#/account=about");
    // The PILL is the claim (`AccountAboutTab::ProvenancePill`); the tab's prose says "verified" too.
    await expect(account(page).getByText("Self-declared").first()).toBeVisible();
    await expect(account(page).getByText("✓ Verified")).toHaveCount(0);

    const health = await (await request.get("/api/v1/health")).json();
    await expect(account(page).getByText(health.version, { exact: false }).first()).toBeVisible();
  });
});
