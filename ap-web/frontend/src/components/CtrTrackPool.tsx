import { useState } from "react";
import type { Dispatch, SetStateAction } from "react";
import { editions, identify } from "../lib/ctrEditions";
import { addCollection, selectedEditions, updatedGuarantees } from "../lib/ctrSelection";
import type { Mode, Picks } from "../lib/ctrSelection";
import { readCollection, shareCollection } from "../lib/ctrCollection";
import { ctrPadPreview } from "../lib/ctrPadPreview";
import "./CtrTrackPool.css";

type Settings = Record<string, unknown>;
type Props = { values: Settings; setValues: Dispatch<SetStateAction<Settings>> };

function readDraft(values: Settings) {
  const tracks = values.custom_tracks ?? [];
  const pads = values.required_entries ?? [];
  if (!Array.isArray(tracks) || !Array.isArray(pads) || pads.some(x => typeof x !== "string")) return;
  const picks: Picks = {};
  const existing = new Map<string, unknown>();
  const extra: unknown[] = [];
  const locked = new Set<string>();
  for (const raw of tracks) {
    const t = identify(raw);
    if (!t) {
      extra.push(raw);
      locked.add(typeof raw === "string" ? raw.split("@")[0] : raw?.track_key ?? raw?.content_id);
      continue;
    }
    if (existing.has(t.key)) return;
    existing.set(t.key, raw);
    picks[t.alias] = pads.includes(t.key) || pads.includes(t.title) ? "pad" : "pool";
  }
  if ([...existing.keys()].some(k => locked.has(k))) return;
  return { picks, existing, extra, locked, tracks, pads };
}

export function CtrTrackPool({ values, setValues }: Props) {
  const base = readDraft(values);
  const [draft, setDraft] = useState<Picks | null>(null);
  const [filter, setFilter] = useState("");
  const [mode, setMode] = useState("all");
  const [name, setName] = useState("My tracks");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  if (!base) return <p>Review the custom track list and guaranteed pads in the YAML editor first.</p>;
  const picks = draft ?? base.picks;
  const selected = selectedEditions(editions, picks);
  const managed = [...selected, ...editions.filter(t => base.picks[t.alias] && !selected.some(s => s.key === t.key))];
  const pads = selected.filter(t => picks[t.alias] === "pad");
  const required = updatedGuarantees(base.pads, managed, picks);
  const preview = ctrPadPreview({ ...values, required_entries: required }, 0);
  const shown = editions.filter(t => (t.title + " " + t.author + " " + t.key).toLowerCase().includes(filter.trim().toLowerCase())
    && (mode === "all" || (mode === "selected" ? selected.includes(t) : mode === "relic" ? t.modes.relic :
      mode === "ctr" ? t.modes.ctr_tokens && t.modes.arcade : t.modes.arcade)));
  const count = selected.length + base.extra.length;
  const controls = <div className="ctr-budget" aria-live="polite">
    <strong>{count} in pool · {pads.length} guaranteed here</strong>
    {base.extra.length > 0 && <p role="status">{base.extra.length} outside this catalogue. Review these entries in YAML. Sharing is disabled to keep their original pins intact.</p>}
    {"error" in preview ? <p>{preview.error}</p> : <>
      <div className="ctr-meter" aria-hidden="true">{[preview.tracks, preview.cups, preview.crystals, preview.remaining]
        .map((n, i) => <span key={i} style={{flex: n}} />)}</div>
      <small>27 pads · {preview.tracks} reserved · {preview.cups} cups · {preview.crystals} crystals · {preview.remaining} free for tracks</small>
      {preview.weighted && <p>Cups and crystals were scaled to fit.</p>}
    </>}
  </div>;
  if (!draft) return <>{controls}<button type="button" className="btn-secondary" onClick={() => {
    setDraft(base.picks); setMessage(""); setFilter(""); setMode("all");
  }}>Edit track pool</button></>;

  function download() {
    try {
      const text = shareCollection(name, selected.map(({title, revision, files}) => ({title, revision, files})));
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([text], {type:"application/json"}));
      a.download = "ctr-collection.json";
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
      setMessage("Collection saved. Guaranteed pads stay in your YAML.");
    } catch (e) { setMessage(String(e)); }
  }

  return <section className="ctr-pool" aria-label="Custom track pool">
    {controls}
    <p>Pool tracks may be skipped. Choose Guaranteed to reserve an Adventure pad. You still need to unlock it. Cup and boss races are chosen separately.</p>
    <div className="ctr-actions">
      <input type="search" aria-label="Find a track or author" placeholder="Find a track or author" value={filter} onChange={e => setFilter(e.target.value)}/>
      <select aria-label="Filter tracks" value={mode} onChange={e => setMode(e.target.value)}>
        <option value="all">All editions</option><option value="selected">Selected</option>
        <option value="race">Trophy</option><option value="ctr">CTR</option><option value="relic">Relic</option>
      </select>
    </div>
    <div className="ctr-editions">
      {!shown.length && <p>No matching tracks. Try another filter.</p>}
      {shown.map(t => <label key={t.alias}>
        <span><strong>{t.title}</strong><small>{t.author} · {t.revision}{t.partner && " + Relic " + t.partner}</small>
        {base.locked.has(t.key) && <small>Another edition already in YAML</small>}
        {selected.some(s => s.key === t.key && s !== t) && <small>Exclude the selected edition first.</small>}</span>
        <select aria-label={editions.some(s => s.key === t.key && s !== t) ? t.title + " " + t.revision : t.title}
          value={picks[t.alias] ?? "off"} disabled={loading || base.locked.has(t.key) || selected.some(s => s.key === t.key && s !== t)}
          onChange={e => setDraft({...picks, [t.alias]: e.target.value as Mode})}>
          <option value="off">Excluded</option><option value="pool">Pool</option><option value="pad">Guaranteed</option>
        </select>
      </label>)}
    </div>
    <details><summary>Share or load a collection</summary>
      <p>Only editions travel with a collection. Loading adds tracks to this draft.</p>
      <input type="text" aria-label="Collection name" value={name} onChange={e => setName(e.target.value)}/>
      <button type="button" disabled={!selected.length || !!base.extra.length} onClick={download}>Share collection</button>
      <input aria-label="Load collection" type="file" accept=".json" disabled={loading} onChange={async e => {
        const file = e.target.files?.[0]; e.target.value = "";
        if (!file) return;
        setLoading(true);
        try {
          if (file.size > 262144) throw Error("Collection exceeds 256 KiB.");
          const group = readCollection(new TextDecoder("utf-8", {fatal:true,ignoreBOM:true}).decode(await file.arrayBuffer()));
          const next = addCollection(editions, picks, base.locked, group.tracks, base.pads);
          setName(group.name); setDraft(next); setMessage("Loaded. Review the pool before applying.");
        } catch (err) { setMessage(String(err)); }
        finally { setLoading(false); }
      }}/>
      <p role="status">{message}</p>
    </details>
    {count > 132 && <p>Reduce the pool to 132 tracks.</p>}
    <div className="ctr-actions">
      <button type="button" disabled={loading || count > 132} className="btn-primary" onClick={() => {
        const tracks = base.tracks.flatMap(raw => {
          const t = identify(raw);
          if (!t) return [raw];
          const replacement = selected.find(s => s.key === t.key);
          if (!replacement) return [];
          return [typeof raw === "string" || replacement !== t ? replacement.descriptor : raw];
        });
        tracks.push(...selected.filter(t => !base.existing.has(t.key)).map(t => t.descriptor));
        setValues(prev => ({...prev, custom_tracks: tracks, required_entries: required}));
        setDraft(null);
      }}>Apply tracks</button>
      <button type="button" disabled={loading} className="btn-secondary" onClick={() => setDraft(null)}>Cancel</button>
    </div>
  </section>;
}
