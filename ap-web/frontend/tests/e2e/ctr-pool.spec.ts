import { expect, test } from "@playwright/test";
import { readFile } from "node:fs/promises";
import { load } from "js-yaml";
import catalogue from "../../src/lib/ctrTracks.json" with {type:"json"};

for (const fixture of ["0.2.4", "0.3.0-beta1", "0.3.0-beta2", "0.3.0-beta3", "0.3.0", "shorthand", "second", "legacy", "manual"]) test("CTR pool " + fixture, async ({page}, info) => {
  const second = fixture === "second";
  const legacy = fixture === "legacy";
  const shorthand = fixture === "shorthand";
  const version = shorthand || second || legacy || fixture === "manual" ? "0.3.0" : fixture;
  const old = {...catalogue.editions["country-speedway@1.3.0"], revision:"1.0.0"};
  const previous = {...old, files:old.files.map(f => ({...f,sha256:"1".repeat(64)}))};
  const game = "Crash Team Racing";
  const pool = version === "0.3.0" || version === "0.3.0-beta3";
  const full = pool && process.env.CTR_SCHEMA
    ? JSON.parse(await readFile(process.env.CTR_SCHEMA,"utf8")) : null;
  const keys = Object.keys(catalogue.defaults).reverse();
  const defaults = (name:string) => shorthand && name === "custom_tracks" ? keys : [];
  if (full && shorthand) full.options.find((o:{name:string}) => o.name === "custom_tracks").default = keys;
  await page.route("**/api/**", route => {
    const path = new URL(route.request().url()).pathname;
    if (path === "/api/auth/me") return route.fulfill({ status: 401, json: {} });
    if (path === "/api/my/yamls") return route.fulfill({json:{yamls:[{
      id:71, apworld_name:"ctr", version:"0.3.0-beta1", player_name:"Legacy", kind:"advanced",
      yaml_content:JSON.stringify({name:"Legacy",game,[game]:{
        custom_tracks:["baby-t-park",previous,"toasty-terrace"],required_entries:["Crash Cove","country-speedway"]
      }})
    }]}});
    if (path === "/api/deployment") return route.fulfill({ json: { label: "" } });
    if (path === "/api/features") return route.fulfill({ json: { generation: false } });
    if (path.includes("builder-schema")) return route.fulfill({json: {
      game, apworld_name:"ctr", display_name:game, version,
      schema:full ?? { _format_version:6, game, ap_version:"", world_version:version, categories:["Tracks"],
        options:["custom_tracks","required_entries"].map(name => ({
          name, display_name:name, description:"Test", type:"list", category:"Tracks", default:defaults(name)
        })) }
    }});
    if (path.includes("/presets")) return route.fulfill({ json: { presets: [] } });
    return route.fulfill({json:[]});
  });
  await page.goto("/yaml-builder/ctr?version=" + version + (legacy ? "&from=71" : ""));
  const click = (name:string) => page.getByRole("button",{name}).click({timeout:4000});
  if (legacy) await click("Review a copy with v0.3.0");
  else await click("Start with the game defaults");
  await page.getByText(/^Tracks \(\d+\)$/).click({timeout:4000});
  const edit = "Edit track pool";
  await expect(page.locator("fieldset").getByText("custom_tracks",{exact:true}).first()).toBeVisible();
  if (!pool) {
    if (version.startsWith("0.3.0-beta")) await expect(page.getByText(/require full track entries/)).toBeVisible();
    return expect(page.getByText(edit)).toHaveCount(0);
  }
  if (shorthand) {
    await click("Review YAML");
    const pending = page.waitForEvent("download");
    await click("Download .yaml");
    await (await pending).saveAs(info.outputPath("all.yaml"));
    const data = load(await readFile(info.outputPath("all.yaml"),"utf8")) as Record<string,{custom_tracks:unknown[]}>;
    const expected = keys.map(key => {
      const alias = catalogue.defaults[key as keyof typeof catalogue.defaults];
      const { content_id, ...row } = catalogue.editions[alias as keyof typeof catalogue.editions];
      return {track_key:content_id,...row};
    });
    expect(data[game].custom_tracks).toEqual(expected);
    return;
  }
  await click(edit);
  const country = page.getByLabel("Country Speedway",{exact:true});
  if (fixture === "manual") {
    await country.selectOption("pool");
    const editor = page.getByRole("textbox",{name:"Editable live YAML"});
    const manual = [
      "name: Player1", "game: Crash Team Racing", "requires:", "  game:", "    Crash Team Racing: 0.3.0",
      "Crash Team Racing:", "  custom_tracks: [baby-t-park, 'country-speedway@1.3.0'] # keep this comment",
      "  required_entries: [baby-t-park]", "  cup_count: 7"
    ].join("\n");
    await editor.fill(manual);
    await expect(page.getByRole("button",{name:edit})).toBeVisible();
    await expect(page.getByRole("button",{name:"Apply tracks"})).toHaveCount(0);
    await click("Review YAML");
    await expect(page.getByText(/editor keeps your shorthand/)).toBeVisible();
    await expect(editor).toHaveValue(manual);
    const pending = page.waitForEvent("download");
    await click("Download .yaml");
    await (await pending).saveAs(info.outputPath("manual.yaml"));
    const content = await readFile(info.outputPath("manual.yaml"), "utf8");
    expect(content).toContain("# keep this comment");
    const doc = load(content) as Record<string,{custom_tracks:{track_key:string}[];required_entries:string[];cup_count:number}>;
    expect(doc[game].custom_tracks.map(t=>t.track_key)).toEqual(["baby-t-park","country-speedway"]);
    expect(doc[game].required_entries).toEqual(["baby-t-park"]);
    expect(doc[game].cup_count).toBe(7);
    return;
  }
  if (legacy) {
    await expect(country).toBeDisabled();
    await expect(page.getByText(/Review these entries in YAML/)).toBeVisible();
    await page.getByLabel("Baby T Park",{exact:true}).selectOption("pad");
    await click("Apply tracks");
    await click("Review YAML");
    const pending = page.waitForEvent("download");
    await click("Download .yaml");
    const file = await (await pending).path();
    const content = load(await readFile(file,"utf8")) as Record<string,{custom_tracks:unknown[],required_entries:string[]}>;
    expect(content[game].custom_tracks[1]).toEqual(previous);
    expect(content[game].required_entries).toEqual(["Crash Cove","country-speedway","baby-t-park"]);
    return;
  }
  await country.selectOption("pad");
  await page.locator(".ctr-pool").getByText("Cancel").click();
  await click(edit);
  await expect(country).toHaveValue("off");
  await page.setViewportSize({width:390,height:844});
  await page.getByText("Share or load a collection").click();
  const tracks = ["Country Speedway","Toasty Terrace","Baby T Park"].map(title => {
    const d = Object.values(catalogue.editions).find(t => t.display_name === title)!;
    const files = [...d.files,...("relic_files" in d ? d.relic_files : [])].map(f => f.sha256).join(":");
    return {title,revision:d.revision,files};
  });
  const group = {version:1,name:"Three favourites",tracks};
  const missing = {...group, tracks:[tracks[0], {...tracks[1], files:"0".repeat(64)+":"+"0".repeat(64)}]};
  await page.getByLabel("Load collection").setInputFiles({name:"missing.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(missing))});
  await expect(page.getByText(/Draft unchanged/)).toBeVisible();
  await expect(country).toHaveValue("off");
  const native = process.env.CTR_NATIVE_COLLECTION;
  await page.getByLabel("Load collection").setInputFiles(native || {name:"three.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(group))});
  await expect(country).toHaveValue("pool");
  const guaranteed = second ? page.getByLabel("Toasty Terrace",{exact:true}) : country;
  await guaranteed.selectOption("pad");
  await expect(page.getByText(/27 pads · 1 reserved/)).toBeVisible();
  expect(await page.locator(".ctr-pool").evaluate(x => x.scrollWidth-x.clientWidth)).toBeLessThanOrEqual(1);
  const download = async (label:string, file:string) => {
    const pending = page.waitForEvent("download");
    await click(label);
    await (await pending).saveAs(info.outputPath(file));
    return readFile(info.outputPath(file),"utf8");
  };
  expect(JSON.parse(await download("Share collection","browser.json"))).toEqual(group);
  await click("Apply tracks");
  await click(edit);
  await expect(guaranteed).toHaveValue("pad");
  await click("Apply tracks");
  await page.setViewportSize({width:1440,height:1000});
  await click("Review YAML");
  type Options = { required_entries:string[]; custom_tracks:{display_name:string}[] };
  const yaml = load(await download("Download .yaml","browser.yaml")) as Record<string,Options>;
  expect(yaml[game].required_entries).toEqual([second ? "toasty-terrace" : "country-speedway"]);
  expect(yaml.requires).toMatchObject({game:{[game]:"0.3.0"}});
  expect(yaml[game].custom_tracks.map(t=>t.display_name)).toEqual(tracks.map(t=>t.title));
});
