// Capacity only. The selected world still checks track and cup eligibility.
const arenas = new Set([
  'Skull Rock', 'Rampage Ruins', 'Rocky Road', 'Nitro Court',
  'Parking Lot', 'The North Bowl', 'Lab Basement',
])

function resolved(raw: unknown, fallback: unknown): unknown {
  if (raw === undefined) return fallback
  if (raw && typeof raw === 'object' && !Array.isArray(raw)) {
    const weights = Object.entries(raw)
    if (weights.some(([, n]) => typeof n !== 'number' || !Number.isFinite(n) || n < 0)) return null
    const enabled = weights.filter(([, n]) => n > 0)
    return enabled.length === 1 ? enabled[0][0] : null
  }
  return raw
}

function count(raw: unknown, fallback: number, max: number): number {
  const value = resolved(raw, fallback)
  const n = typeof value === 'string' && /^\d+$/.test(value) ? Number(value) : value
  return typeof n === 'number' && Number.isInteger(n) && n >= 0 && n <= max ? n : NaN
}

function names(value: unknown): string[] | null {
  const list = typeof value === 'string' ? value.split(',').map(s => s.trim()) : value
  return Array.isArray(list) && list.every(s => typeof s === 'string' && s.trim()) ? list : null
}

export function ctrPadPreview(values: Record<string, unknown>, guaranteedCustom: number):
  { cups: number, crystals: number, tracks: number, remaining: number, weighted: boolean } | { error: string } {
  const requested = count(values.cup_count, 5, 27)
  const crystalCount = count(values.crystal_challenge_count, 4, 7)
  const gems = count(values.gems_required_goal, 0, 5)
  const cortex = resolved(values.cortex_vortex_track, 'off')
  const gauntlet = resolved(values.purple_cup_boss_gauntlet, false)
  const on = [true, 1, '1', 'true', 'on', 'yes', 'enabled'].some(x => x === gauntlet)
  if (![requested, crystalCount, gems, guaranteedCustom].every(n => Number.isInteger(n) && n >= 0)
      || ![false, 0, '0', 'false', 'off', 1, '1', 'in_pool', 2, '2', 'own_pad'].some(x => x === cortex)
      || (!on && ![false, 0, '0', 'false', 'off', 'no', 'disabled'].some(x => x === gauntlet))) {
    return { error: 'Resolve weighted or random pad settings to valid single values for a preview.' }
  }
  const required = names(values.required_entries === undefined ? [] : values.required_entries)
  const selected = names(values.crystal_arenas === undefined ? [...arenas] : values.crystal_arenas)
  if (!required || !selected || selected.some(s => !arenas.has(s))) {
    return { error: 'Choose explicit guaranteed tracks and Crystal Arenas for a preview.' }
  }
  if (new Set(required).size !== required.length) return { error: 'Remove duplicate guaranteed entries.' }
  if (required.includes('Cortex Vortex')) return { error: 'Use Cortex Vortex Track set to Own Pad.' }
  const guaranteedArenas = required.filter(s => arenas.has(s))
  const crystalsRequested = Math.min(crystalCount, new Set(selected).size)
  if (guaranteedArenas.length > crystalsRequested || guaranteedArenas.some(s => !selected.includes(s))) {
    return { error: 'Include every guaranteed arena in Crystal Arenas and request enough Crystal Challenges.' }
  }
  const ownPad = cortex === 'own_pad' || cortex === 2 || cortex === '2'
  const tracks = guaranteedCustom + required.length - guaranteedArenas.length + Number(ownPad)
  const available = 27 - tracks
  const cupFloor = Math.min(requested, Math.max(gems, Number(on)))
  if (available < cupFloor + guaranteedArenas.length) {
    return { error: 'Guaranteed tracks, arenas and required cups exceed 27 pads. Reduce your guarantees.' }
  }
  const total = requested + crystalsRequested
  const weighted = total > available
  // Two-way largest remainder in pad_budget.share. Half-pad ties go to cups.
  const cups = weighted
    ? Math.max(cupFloor, Math.min(available - guaranteedArenas.length, Math.round(available * requested / total)))
    : requested
  const crystals = weighted ? available - cups : crystalsRequested
  return { cups, crystals, tracks, remaining: available - cups - crystals, weighted }
}
