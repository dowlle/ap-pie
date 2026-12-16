import { expect, test } from "@playwright/test";
import { readFile } from "node:fs/promises";
import { load } from "js-yaml";
import catalogue from "../../src/lib/ctrTracks.json" with { type: "json" };

const game = "Crash Team Racing";
const version = "0.3.0";
const route = "/yaml-builder/ctr?version=" + version;
const selection = ["country-speedway@1.3.0", "baby-t-park@1.0.2"] as const;
const pins = selection.map(alias => {
  const { content_id, ...track } = catalogue.editions[alias];
  return { track_key: content_id, ...track };
});

test.use({ serviceWorkers: "block" });

test("advanced CTR preset waits for checked pins before export", async ({ page, baseURL }, info) => {
  test.skip(!baseURL || !["127.0.0.1", "localhost"].includes(new URL(baseURL).hostname),
    "Use a local frontend preview with mocked authentication.");
  await page.addInitScript(() => {
    const send = Worker.prototype.postMessage;
    Worker.prototype.postMessage = function (message, options?: StructuredSerializeOptions) {
      if (message?.pinCtr) {
        window.addEventListener("release-check", () => send.call(this, message, options), { once: true });
        document.documentElement.dataset.checkPending = "yes";
      } else send.call(this, message, options);
    };
  });
  const schema = { game, categories: ["Tracks"], options: [{
    name: "custom_tracks", category: "Tracks", type: "list", description: "", default: [],
  }] };
  const preset = {
    name: "Saved shorthand", id: 71, kind: "advanced", bundled: true, version, stale_keys: [],
    yaml_content: JSON.stringify({ name: "Player1", game, [game]: { custom_tracks: selection } }),
  };
  await page.route("**/*", intercept => {
    const url = new URL(intercept.request().url());
    if (url.origin !== new URL(baseURL!).origin) return intercept.abort();
    if (!url.pathname.startsWith("/api/")) return intercept.continue();
    const data: Record<string, unknown> = {
      "/api/auth/me": { id: 1, username: "Player1", is_approved: true },
      "/api/deployment": { label: "" },
      "/api/features": { generation: false },
      "/api/apworlds/ctr/builder-schema": { game, apworld_name: "ctr", display_name: game, version, schema },
      "/api/apworlds/ctr/presets": { presets: [preset] },
      "/api/my/yamls": { yamls: [] },
    };
    return intercept.fulfill({ json: data[url.pathname] ?? [] });
  });
  const release = async () => {
    await expect(page.locator("html")).toHaveAttribute("data-check-pending", "yes");
    await page.evaluate(() => {
      delete document.documentElement.dataset.checkPending;
      window.dispatchEvent(new Event("release-check"));
    });
  };
  await page.goto(route);
  await page.getByRole("button", { name: "Use this" }).click();
  const download = page.getByRole("button", { name: "Download .yaml" });
  await expect(download).toBeDisabled();
  await expect(page.getByRole("button", { name: "Save to my YAMLs" })).toBeDisabled();
  await release();
  const pending = page.waitForEvent("download");
  await download.click();
  const file = info.outputPath("advanced.yaml");
  await (await pending).saveAs(file);
  const text = await readFile(file, "utf8");
  expect(load(text)).toMatchObject({ [game]: { custom_tracks: pins } });

  // An already pinned document still needs validation. An oversized
  // document must never inherit the earlier successful result.
  const editor = page.getByRole("textbox", { name: "Editable live YAML" });
  await editor.fill(text);
  await expect(download).toBeDisabled();
  await release();
  await expect(download).toBeEnabled();
  await editor.fill(JSON.stringify({ name: "Player1", game, [game]: { custom_tracks: Array(133).fill(selection[0]) } }));
  await release();
  await expect(page.getByText(/Reduce the CTR custom track pool/).first()).toBeVisible();
  await expect(download).toBeDisabled();
});

for (const flow of ["library", "preset", "library-size-fallback"] as const) {
  test("CTR exact pins survive signed-in " + flow + " and reopening", async ({ page, context, baseURL }, info) => {
    test.skip(!baseURL || !["127.0.0.1", "localhost"].includes(new URL(baseURL).hostname),
      "Use a local frontend preview with mocked authentication.");
    const schema = process.env.CTR_SCHEMA
      ? JSON.parse(await readFile(process.env.CTR_SCHEMA, "utf8"))
      : { game, categories: ["Tracks"], options: ["custom_tracks", "required_entries"].map(name => ({
          name, category: "Tracks", type: "list", description: "", default: [],
        })) };
    const origin = new URL(baseURL!).origin;
    const preset = flow === "preset";
    const fallback = flow === "library-size-fallback";
    const posts: Record<string, unknown>[] = [];
    let saved: Record<string, unknown> | undefined;
    let reopened = false;
    const errors: string[] = [];
    page.on("pageerror", error => errors.push(error.message));
    await context.route("**/*", async intercept => {
      const request = intercept.request();
      const url = new URL(request.url());
      if (url.origin !== origin) return intercept.abort();
      const path = url.pathname;
      if (!path.startsWith("/api/")) return intercept.continue();
      if (path === "/api/auth/me") return intercept.fulfill({ json: {
        id: 8, username: "AppieCTR", is_admin: false, is_owner: false, is_approved: true,
      } });
      if (path === "/api/deployment") return intercept.fulfill({ json: { label: "" } });
      if (path === "/api/features") return intercept.fulfill({ json: { generation: false } });
      if (path === "/api/apworlds/ctr/builder-schema") return intercept.fulfill({ json: {
        game, apworld_name: "ctr", display_name: game, version, schema,
      } });
      if (request.method() === "POST" && path === (preset ? "/api/presets" : "/api/my/yamls")) {
        const body = request.postDataJSON();
        posts.push(body);
        if (fallback && body.kind === "simple") return intercept.fulfill({
          status: 400, json: { code: "option_values_too_large", error: "Option values exceed the storage limit." },
        });
        saved = { ...body, id: 71, status: "private", uses: 0, stale_keys: [] };
        return intercept.fulfill({ status: 201, json: saved });
      }
      if (path === "/api/my/yamls") {
        if (saved && !preset) reopened = true;
        return intercept.fulfill({ json: { yamls: !preset && saved ? [saved] : [] } });
      }
      if (path === "/api/apworlds/ctr/presets") {
        if (saved && preset) reopened = true;
        return intercept.fulfill({ json: { presets: preset && saved ? [{ ...saved, applies: saved.values }] : [] } });
      }
      return intercept.fulfill({ json: [] });
    });

    const click = (name: string) => page.getByRole("button", { name, exact: true }).click({ timeout: 5000 });
    const showPool = async () => {
      await page.getByText(/^Tracks \(\d+\)$/).click({ timeout: 5000 });
      await click("Edit track pool");
    };
    const country = page.getByLabel("Country Speedway", { exact: true });
    const baby = page.getByLabel("Baby T Park", { exact: true });
    const expected = { custom_tracks: pins, required_entries: ["country-speedway"] };
    await page.goto(route);
    await click("Start with the game defaults");
    await page.getByPlaceholder("Your slot name", { exact: false }).fill("AppieCTR");
    await showPool();
    await country.selectOption("pad");
    await baby.selectOption("pool");
    await click("Apply tracks");
    await page.getByRole("button", { name: /Review YAML/ }).click();
    if (preset) {
      await click("Save as preset");
      await page.getByPlaceholder(/Name this preset/).fill("Speedway edition");
      await click("Save");
      await expect(page.getByText(/to your presets/)).toBeVisible();
    } else {
      await click("Save to my YAMLs");
      await expect(page).toHaveURL(/from=71/);
    }
    expect(posts.map(p => p.kind)).toEqual(fallback ? ["simple", "advanced"] : ["simple"]);
    expect(posts[0]).toMatchObject({ apworld_name: "ctr", version });
    expect((posts[0].values as typeof expected).custom_tracks).toEqual(pins);
    expect((posts[0].values as typeof expected).required_entries).toEqual(expected.required_entries);
    if (fallback) expect(load(String(saved!.yaml_content))).toMatchObject({ [game]: expected });

    // Reopen from the API, never a draft retained by this tab.
    await page.evaluate(() => sessionStorage.clear());
    await page.goto(route + (preset ? "" : "&from=71"));
    if (preset) await click("Use this");
    await showPool();
    expect(reopened).toBe(true);
    await expect(country).toHaveValue("pad");
    await expect(baby).toHaveValue("pool");
    if (!preset) await expect(page.getByPlaceholder("Your slot name", { exact: false })).toHaveValue("AppieCTR");
    await click("Apply tracks");
    await page.getByRole("button", { name: /Review YAML/ }).click();
    const download = page.waitForEvent("download");
    await click("Download .yaml");
    const file = info.outputPath(flow + ".yaml");
    await (await download).saveAs(file);
    const doc = load(await readFile(file, "utf8")) as Record<string, typeof expected>;
    expect(doc[game].custom_tracks).toEqual(pins);
    expect(doc[game].required_entries).toEqual(expected.required_entries);
    expect(doc.requires).toMatchObject({ game: { [game]: version } });
    expect(errors).toEqual([]);
  });
}
