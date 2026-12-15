/** A room can contain one edition per logical key. A collection cannot change existing guarantees. */
export type Mode = "off" | "pool" | "pad";
export type Picks = Record<string, Mode>;
type Edition = { alias: string; key: string; title: string; files: string };

export function selectedEditions<T extends Edition>(rows: T[], picks: Picks): T[] {
  const byAlias = new Map(rows.map(t => [t.alias, t]));
  const keys = new Set<string>();
  const result: T[] = [];
  for (const [alias, mode] of Object.entries(picks)) {
    if (mode === "off") continue;
    const row = byAlias.get(alias);
    if (!row || keys.has(row.key)) throw Error("Select only one edition of each track.");
    keys.add(row.key);
    result.push(row);
  }
  return result;
}

export function addCollection(rows: Edition[], current: Picks, locked: Set<string>,
  incoming: {title:string; files:string}[], guaranteed: string[]): Picks {
  const next = {...current};
  const chosen = new Map(selectedEditions(rows, current).map(t => [t.key, t.alias]));
  for (const track of incoming) {
    const matches = rows.filter(t => t.files === track.files);
    const t = matches[0];
    if (matches.length !== 1 || locked.has(t.key))
      throw Error("Cannot add the exact edition of " + track.title + ". Draft unchanged.");
    if (chosen.has(t.key) && chosen.get(t.key) !== t.alias)
      throw Error("Another edition of " + t.title + " is selected. Draft unchanged.");
    chosen.set(t.key, t.alias);
    if (!next[t.alias] || next[t.alias] === "off")
      next[t.alias] = guaranteed.includes(t.key) || guaranteed.includes(t.title) ? "pad" : "pool";
  }
  return next;
}

export function updatedGuarantees(original: string[], managed: Edition[], picks: Picks) {
  const remaining = original.filter(p => !managed.some(t =>
    (t.key === p || t.title === p) && picks[t.alias] !== "pad"));
  for (const t of managed) {
    if (picks[t.alias] === "pad" && !remaining.includes(t.key) && !remaining.includes(t.title))
      remaining.push(t.key);
  }
  return remaining;
}
