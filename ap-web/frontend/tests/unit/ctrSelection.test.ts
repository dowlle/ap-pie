import assert from "node:assert/strict";
import test from "node:test";
import { addCollection, selectedEditions, updatedGuarantees } from "../../src/lib/ctrSelection.ts";

const first = {alias:"park@1",key:"park",title:"Park",files:"a"};
const later = {...first,alias:"park@2",files:"b"};
const third = {alias:"lake@1",key:"lake",title:"Lake",files:"c"};
const rows = [later, first, third];
const empty = new Set<string>();

test("one exact edition per logical key in selection order", () => {
  const picks = addCollection(rows, {}, empty, [third,first], []);
  assert.deepEqual(selectedEditions(rows, picks), [third,first]);
  assert.throws(() => selectedEditions(rows, {...picks, "park@2":"pool"}));
  assert.deepEqual(selectedEditions(rows, {...picks, "park@1":"off", "park@2":"pad"}), [third,later]);
});

test("collection conflicts never partially add or silently replace a chosen edition", () => {
  const current = {"park@1":"pad"} as const;
  assert.throws(() => addCollection(rows,current,empty,[third,later],[]));
  assert.deepEqual(current,{"park@1":"pad"});
  assert.throws(() => addCollection(rows,{},empty,[first,later],[]));
  assert.throws(() => addCollection(rows,{},new Set(["park"]),[first],[]));
  assert.throws(() => addCollection([first,first],{},empty,[first],[]));
});

test("guarantees remain local and removing or changing one preserves other entries", () => {
  const original = ["Crash Cove","Park","Nitro Court"];
  const picks = addCollection(rows,{},empty,[third,first],original);
  assert.deepEqual(picks,{"lake@1":"pool","park@1":"pad"});
  assert.deepEqual(updatedGuarantees(original,[third,first],picks),original);
  assert.deepEqual(updatedGuarantees(original,[third,first],{"lake@1":"pad","park@1":"off"}),
    ["Crash Cove","Nitro Court","lake"]);
  assert.deepEqual(addCollection(rows,{},empty,[third,first],[]),{"lake@1":"pool","park@1":"pool"});
});
