import {
  test,
  expect,
  open,
  ready,
  noSidewaysScroll,
  everyTapLands,
  press,
  showSidebar,
  DASHBOARD_VIEWS,
} from "../harness";

const WIDTHS = [
  { name: "phone-375", width: 375, height: 812 },
  { name: "phone-393", width: 393, height: 852 },
  { name: "phone-412", width: 412, height: 915 },
  { name: "landscape-844", width: 844, height: 390 },
  { name: "tablet-768", width: 768, height: 1024 },
  { name: "desktop-1440", width: 1440, height: 900 },
];

for (const vp of WIDTHS) {
  test.describe(vp.name, () => {
    test.use({ viewport: { width: vp.width, height: vp.height } });

    test("the zero-campaign shell fits its viewport", async ({ page }) => {
      await open(page);
      await noSidewaysScroll(page);
      await everyTapLands(page);
    });

    test("every view fits its viewport", async ({ page, rich }) => {
      for (const views of ["", DASHBOARD_VIEWS, "/compare", "/samples/files", "/samples/spend"]) {
        await open(page, `${rich.addr}${views}`);
        await noSidewaysScroll(page);
        await everyTapLands(page);
      }
    });

    test("the account view fits its viewport", async ({ page }) => {
      await open(page, "#/account=storage");
      await ready(page);
      await noSidewaysScroll(page);
      await everyTapLands(page);
      // A phone's tabs fold behind ⋯: open, every tap in it lands, and ⋯ again closes it. The pane's
      // head stands over its scrolling body, so the open fold covers the body, as any open panel does.
      const fold = page.getByRole("button", { name: "Account tabs" });
      if (await fold.isVisible()) {
        await press(fold);
        await everyTapLands(page, '[role="group"][aria-label="Account tabs"]');
        await press(fold);
        await expect(fold).toHaveAttribute("aria-expanded", "false");
      }
    });

    test("every tap on the opened campaign list lands on its row", async ({ page, rich }) => {
      void rich; // skips a world with no campaign row to open
      await open(page);
      await showSidebar(page);
      // Pressed once drawn: the list lands after its screen, and a count read first checks it closed.
      await press(page.locator(".sidebar-tree-twist").first());
      await everyTapLands(page);
    });

    // A sidebar row is its card's trigger, and on a phone the row spans the screen: no side of it has room.
    test("a sidebar row's hover card opens inside its viewport", async ({ page, rich }) => {
      void rich; // skips a world with no campaign row to hover
      await open(page);
      await showSidebar(page);
      await page.locator(".sidebar-tree-family").first().hover();
      const card = page.getByRole("note");
      await expect(card).toBeVisible();
      const box = (await card.boundingBox())!;
      expect(box.x, "the card starts left of the viewport").toBeGreaterThanOrEqual(0);
      expect(box.y, "the card starts above the viewport").toBeGreaterThanOrEqual(0);
      expect(box.x + box.width, "the card ends right of the viewport").toBeLessThanOrEqual(vp.width);
      expect(box.y + box.height, "the card ends below the viewport").toBeLessThanOrEqual(vp.height);
    });

    test("the freed lineage tree fits its viewport", async ({ page, rich }) => {
      await open(page, `${rich.addr}/candidates`);
      await page.getByRole("button", { name: /Free the lineage tree/i }).click();
      const cladogram = page.getByRole("img", { name: "Session lineage cladogram" });
      await expect(cladogram).toBeVisible();
      await noSidewaysScroll(page);

      // What `noSidewaysScroll` cannot see: a `viewBox`'d SVG SCALES rather than overflowing.
      const attrWidth = Number(await cladogram.getAttribute("width"));
      expect(attrWidth, "the cladogram <svg> carries no width attribute").toBeGreaterThan(0);
      const box = await cladogram.boundingBox();
      expect(
        box?.width,
        "the lineage cladogram scaled down instead of overflowing its wrapper",
      ).toBeGreaterThanOrEqual(attrWidth - 1);
    });
  });
}

test.describe("below the md breakpoint", () => {
  test.use({ viewport: { width: 375, height: 812 } });

  test("the sidebar is the list screen, and carries no collapse chevron", async ({ page }) => {
    await open(page);
    await expect(page.getByRole("button", { name: "Collapse sidebar" })).toBeHidden();
  });
});
