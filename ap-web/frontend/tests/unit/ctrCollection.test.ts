import assert from "node:assert/strict";
import test from "node:test";
import { readCollection, shareCollection } from "../../src/lib/ctrCollection.ts";

const pair = "0".repeat(64) + ":" + "f".repeat(64);
const track = { title: 'Track "A": \\:1, 🏁', revision: "1.3.0", files: pair };
const merged = { ...track, files: pair + ":" + pair };
const raw = shareCollection("Test", [track]);

test("round-trips both exact pin shapes and preserves order", () => {
  const name = "🏁".repeat(6);
  assert.deepEqual(readCollection(shareCollection(name, [merged, track])),
    { version: 1, name, tracks: [merged, track] });
  assert.deepEqual(readCollection(JSON.stringify({ tracks: [track], name, version: 1 }, null, 2)).tracks, [track]);
});

test("rejects duplicate keys, including escaped keys, and non-integer versions", () => {
  for (const bad of [raw.replace('"name":', '"na\\u006de":"a","name":'),
    raw.replace('"title":', '"title":"hidden","title":'),
    ...["1.0", "1e0", "true", '"1"'].map(v => raw.replace(":1,", ":" + v + ",")),
    raw + "junk", "null", "{}"]) assert.throws(() => readCollection(bad));
});

test("rejects extra fields, duplicate editions, bad pins and invalid text", () => {
  assert.throws(() => readCollection(raw.replace("{", '{"guaranteed":true,')));
  assert.throws(() => shareCollection("Test", [track, { ...track, revision: "2" }]));
  for (const change of [{ url: "x" }, { files: pair.toUpperCase() }, { files: pair + "\n" },
    { files: pair.slice(1) }, { title: "\u007f" }, { title: "é".repeat(321) },
    { revision: "x".repeat(65) }]) assert.throws(() => shareCollection("Test", [{ ...track, ...change }]));
  for (const name of ["", "  ", "\n", "🏁".repeat(7), "\uD800"]) assert.throws(() => shareCollection(name, [track]));
});

test("enforces UTF-8 byte limit and track count", () => {
  const limit = raw + " ".repeat(256 * 1024 - new TextEncoder().encode(raw).length);
  assert.equal(readCollection(limit).name, "Test");
  assert.throws(() => readCollection(limit + " "));
  const rows = Array.from({ length: 133 }, (_, i) => ({ ...track, files: i.toString(16).padStart(64, "0") + pair.slice(64) }));
  assert.equal(readCollection(shareCollection("Test", rows.slice(0, 132))).tracks.length, 132);
  assert.throws(() => shareCollection("Test", rows));
  assert.throws(() => shareCollection("Test", []));
});
