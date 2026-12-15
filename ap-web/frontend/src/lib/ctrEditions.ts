import catalogue from "./ctrTracks.json";
export const editions = Object.entries(catalogue.editions).map(([alias, d]) => {
  const { content_id: key, ...rest } = d;
  const relic = "relic_files" in d ? d.relic_files : [];
  return { alias, key, title: d.display_name, author: d.author, revision: d.revision,
    files: [...d.files, ...relic].map(p => p.sha256).join(":"),
    partner: "relic_revision" in d ? d.relic_revision : "",
    descriptor: { track_key: key, ...rest }, modes: d.capabilities };
});

export function identify(value: unknown) {
  if (typeof value === "string")
    return editions.find(t => t.alias === value || (t.key === value &&
      catalogue.defaults[t.key as keyof typeof catalogue.defaults] === t.alias));
  if (!value || typeof value !== "object") return;
  const d = value as Record<string, unknown>;
  const files = [d.files, d.relic_files].flat().filter(Boolean)
    .map(p => p && typeof p === "object" && "sha256" in p ? p.sha256 : "").join(":");
  return editions.find(t => (d.track_key ?? d.content_id) === t.key && d.revision === t.revision && files === t.files);
}

export function pinCtrTracks(values: Record<string,unknown>) {
  if (!Array.isArray(values.custom_tracks)) return values;
  return {...values, custom_tracks:values.custom_tracks.map(raw =>
    typeof raw === "string" ? identify(raw)?.descriptor ?? raw : raw)};
}
