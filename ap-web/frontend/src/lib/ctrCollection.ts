/** Portable CTR collection v1. Keep in sync with the world's track_collection.py. */
export type CollectionTrack = { title: string; revision: string; files: string };
export type Collection = { version: 1; name: string; tracks: CollectionTrack[] };

const utf8 = new TextEncoder();
const maxBytes = 256 * 1024;
const pair = "[a-f0-9]{64}:[a-f0-9]{64}";
const pins = new RegExp("^" + pair + "(?::" + pair + ")?$");

function hasFields(value: unknown, fields: string[]): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value)
    && Object.keys(value).length === fields.length && fields.every(key => Object.hasOwn(value, key));
}

function validText(value: unknown, limit: number): value is string {
  return typeof value === "string" && /[^ ]/.test(value) && utf8.encode(value).length <= limit
    && !/[\uD800-\uDFFF]/u.test(value)
    && Array.from(value).every(ch => ch.charCodeAt(0) >= 32 && ch.charCodeAt(0) !== 127);
}

export function readCollection(raw: string): Collection {
  if (typeof raw !== "string" || raw.length > maxBytes || utf8.encode(raw).length > maxBytes) {
    throw new Error("Expected at most 256 KiB of UTF-8 collection data.");
  }
  let doc: unknown;
  try {
    doc = JSON.parse(raw);
  } catch {
    throw new Error("Expected a JSON collection.");
  }
  if (!hasFields(doc, ["version", "name", "tracks"]) || doc.version !== 1 || !validText(doc.name, 24)) {
    throw new Error("Expected a version 1 collection with a name of at most 24 UTF-8 bytes.");
  }
  if (!Array.isArray(doc.tracks) || doc.tracks.length < 1 || doc.tracks.length > 132) {
    throw new Error("Select between 1 and 132 editions.");
  }
  const seen = new Set<string>();
  const tracks = doc.tracks.map((row: unknown, i): CollectionTrack => {
    if (!hasFields(row, ["title", "revision", "files"]) || !validText(row.title, 640)
        || !validText(row.revision, 64) || typeof row.files !== "string" || !pins.test(row.files)) {
      throw new Error("Invalid track at position " + (i + 1) + ".");
    }
    if (seen.has(row.files)) throw new Error("Repeated edition at position " + (i + 1) + ".");
    seen.add(row.files);
    return { title: row.title, revision: row.revision, files: row.files };
  });
  // JSON.parse collapses duplicate keys and accepts 1.0 or 1e0. Once the exact
  // shape is known, each object must have three raw fields and the only number
  // must be the literal 1. Ignore strings, including escaped quotes and colons.
  const structure = raw.replace(/"(?:[^"\\]|\\.)*"/g, "S");
  if (structure.split(":").length - 1 !== 3 * (1 + tracks.length)) {
    throw new Error("Duplicate collection field.");
  }
  if (!/:\s*1\s*[,}]/.test(structure)) throw new Error("Expected integer version 1.");
  return { version: 1, name: doc.name, tracks };
}

export function shareCollection(name: string, tracks: CollectionTrack[]): string {
  const raw = JSON.stringify({ version: 1, name, tracks });
  readCollection(raw);
  return raw;
}
