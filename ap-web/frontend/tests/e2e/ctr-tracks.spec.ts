import { expect, test } from "@playwright/test";

test.describe("CTR custom tracks without JavaScript", () => {
  test.use({ javaScriptEnabled: false });

  test("searches by author and applies mode and source to the same version", async ({ page }) => {
    await page.goto("/ctr");
    await page.getByRole("link", { name: "Custom tracks", exact: true }).click();
    await expect(page).toHaveTitle("CTR custom tracks | Archipelago Pie");
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute("href", "https://ap-pie.com/ctr/tracks");

    const copper = page.getByRole("link", { name: "Copper Cove", exact: true });
    await expect(copper).toBeVisible();
    const copperCard = page.locator(".track-card", { has: copper });
    await expect(copperCard.locator("dt", { hasText: "Newest version" })).toBeVisible();
    await expect(copperCard.getByText("1.10.0", { exact: true })).toBeVisible();
    await expect(copperCard.getByRole("link", { name: "View details for Copper Cove" })).toHaveAttribute("href", "/ctr/tracks/copper-cove");
    await page.getByText("1 patch slot without a matching track version").click();
    await expect(page.getByText("Slot 8", { exact: true })).toBeVisible();

    await page.getByRole("searchbox", { name: "Title or author" }).fill("TRACKSMITH");
    await page.getByLabel("Game mode").selectOption("arcade");
    await page.getByLabel("Source").selectOption("saphi");
    await page.getByRole("button", { name: "Apply filters" }).click();
    await expect(page.getByText("No tracks match these filters.")).toBeVisible();

    await page.getByLabel("Source").selectOption("xdelta");
    await page.getByRole("button", { name: "Apply filters" }).click();
    await expect(copper).toBeVisible();
    await expect(page.getByRole("link", { name: "Quartz Quarry" })).toHaveCount(0);
    await expect(page.getByText("1 track found")).toBeVisible();
    await page.getByRole("link", { name: /Source: xdelta patch/ }).click();
    await expect(page).toHaveURL(/q=TRACKSMITH/);
    await expect(page.getByLabel("Source")).toHaveValue("");
  });

  test("keeps the catalogue wide on desktop and inside the viewport on phones", async ({ page }) => {
    for (const width of [2520, 1280, 390]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto("/ctr/tracks?q=tracksmith&mode=arcade&source=xdelta");
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width);
      const box = await page.locator(".track-grid").boundingBox();
      expect(box!.width).toBeGreaterThan(Math.min(width, 1504) - 80);
    }
  });

  test("shows credits, modes and publication pages per version at 390 px", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/ctr/tracks");
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("CTR custom tracks");
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
    await page.getByRole("link", { name: "Copper Cove", exact: true }).click();

    await expect(page.getByRole("heading", { level: 1 })).toHaveText("Copper Cove");
    await expect(page.getByText("Tracksmith (track)")).toBeVisible();
    await expect(page.getByText("Not measured yet")).toBeVisible();
    await expect(page.getByText("Race against AI", { exact: true })).toBeVisible();
    await expect(page.getByRole("link", { name: "Project Saphi", exact: true })).toHaveAttribute("href", "https://www.projectsaphi.com/tracks/121");
    await expect(page.getByText("CopperPack.xdelta · Slot 7")).toBeVisible();
    await expect(page.getByText("CopperPack.xdelta · Slot 9")).toBeVisible();
    await expect(page.getByRole("link", { name: "Patch release page" }).first()).toHaveAttribute("href", "https://example.org/copper-pack/");
    const version = (name: string) => page.locator("section.track-card").filter({
      has: page.getByRole("heading", { name, exact: true }),
    });
    await expect(version("CopperPack")).toContainText("Partial AP box placements (1 authored position)");
    await expect(version("1.2.0")).toContainText("No custom AP box placements documented.");
    await expect(version("1.10.0")).toContainText("No custom AP box placements documented.");
    await expect(page.getByRole("link", { name: "registry snapshot" })).toHaveAttribute(
      "href", "https://github.com/dowlle/ctr-track-registry/tree/1111111111111111111111111111111111111111",
    );
    await expect(page.getByText(/APWorld development builds/)).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  });

  test("filters documented AP boxes on the same version as mode and source", async ({ page }) => {
    await page.goto("/ctr/tracks");
    const apply = page.getByRole("button", { name: "Apply filters" });
    const coverage = page.getByRole("combobox", { name: /^Custom AP boxes/ });
    const quartz = page.getByRole("link", { name: "Quartz Quarry", exact: true });
    await expect(quartz).toBeVisible();

    await coverage.selectOption("1");
    await apply.click();
    await expect(coverage).toHaveValue("1");
    await expect(quartz).toHaveCount(0);
    await expect(page.getByText("CopperPack · Partial AP box placements (1 authored position)")).toBeVisible();
    await expect(page.getByText("1.0.0 · Custom AP box layout (14 authored positions)")).toBeVisible();
    await expect(page.getByText(/patch slot without a matching track version/)).toHaveCount(0);

    await page.getByRole("searchbox", { name: "Title or author" }).fill("TRACKSMITH");
    await page.getByLabel("Game mode").selectOption("time_trial");
    await page.getByLabel("Source").selectOption("saphi");
    await apply.click();
    await expect(page.getByText("No tracks match these filters.")).toBeVisible();

    await coverage.selectOption("");
    await apply.click();
    await expect(page.getByRole("link", { name: "Copper Cove", exact: true })).toBeVisible();
    await expect(page.getByRole("list", { name: "Versions with custom AP boxes" })).toHaveCount(0);

    await coverage.selectOption("1");
    await page.getByLabel("Game mode").selectOption("arcade");
    await page.getByLabel("Source").selectOption("xdelta");
    await apply.click();
    await expect(page.getByText("CopperPack · Partial AP box placements (1 authored position)")).toBeVisible();
    await expect(page.getByText("1.0.0 · Custom AP box layout (14 authored positions)")).toHaveCount(0);

    await page.getByRole("link", { name: "Clear filters" }).click();
    await expect(coverage).toHaveValue("");
    await expect(quartz).toBeVisible();
    await quartz.click();
    await expect(page.getByText("No custom AP box placements documented.")).toBeVisible();
    await page.getByRole("link", { name: "All custom tracks" }).click();
    await page.getByRole("link", { name: "Slate Speedway", exact: true }).click();
    await expect(page.getByText("Custom AP box layout (14 authored positions)")).toBeVisible();
  });
});

test("links the CTR Builder to the track list", async ({ page }) => {
  await page.goto("/yaml-builder/ctr?version=0.1.5");
  const tracks = page.getByRole("link", { name: "Custom tracks", exact: true });
  await expect(tracks).toHaveAttribute("href", "/ctr/tracks");
  await tracks.click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("CTR custom tracks");
});
