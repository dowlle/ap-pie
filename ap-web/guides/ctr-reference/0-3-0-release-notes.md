<div id="030-beta1"><span id="alpha-7"></span><span id="alpha-6"></span><span id="alpha-5"></span><span id="alpha-4"></span><span id="new-in-alpha-3"></span><span id="new-in-alpha-2"></span><span id="whats-new"></span><span id="new"></span><span id="new_1"></span><span id="new_2"></span><span id="new_3"></span><span id="new_4"></span><span id="new_5"></span></div>

**[Download 0.3.0 beta 1](https://github.com/dowlle/ctr-native-ap/releases/tag/v0.3.0-beta1)** · **[Setup guide](/ctr/setup)** · **[Beta 1 YAML Builder](/yaml-builder/ctr?version=0.3.0-beta1)**

> **This is beta 1 of 0.3.0, a test build.** v0.2.4 is still the stable version. Everything below covers what's changed since 0.2.4.

## Before you update

<span id="before-you-update_1"></span><span id="before-you-update_2"></span><span id="before-you-update_3"></span><span id="before-you-update_4"></span>

- **Finish existing 0.2.x rooms on v0.2.4.** Keep the matching APWorld for hosting and Universal Tracker. You can still get it on the [stable download page](/ctr/download).
- **Download beta 1 by hand.** Unpack it into a new folder and keep your old install, settings and saves. The Windows ZIP and Linux x86 tarball both include the matching APWorld and Play Solo runtime. Bring your own clean NTSC-U CTR disc image and follow the [setup instructions for beta 1](https://github.com/dowlle/ctr-native-ap/blob/v0.3.0-beta1/SETUP.md). For new rooms, use the beta 1 client and beta 1 APWorld together.
- **Make a fresh player YAML.** Pick beta 1 in the [YAML Builder](/yaml-builder/ctr?version=0.3.0-beta1) to see the new defaults. If you edit an old YAML, replace the Purple Gem Cup `custom_tracks` mapping with a list of track packages, switch `death_link: any_hit` to `weapon_hit` or `mask_reset`, and replace `cortex_vortex_track: true` with `in_pool` or `own_pad`. Generation reports other old options that need replacing, such as the Gem Cup switches or individual relic counts.
- If an earlier 0.3.0 test room is refused, use its matching client and APWorld. Start a new F5 quick save if the beta refuses an old one.

## One generator and the new YAML

- Every seed uses one generator and a flat list of 99 options. The default has the original Adventure shape: 18 race tracks, five Gem Cups, four Crystal Challenges and five boss garages. Slide Coliseum and Turbo Track can offer all three races and appear in cups.
- Pick which tracks, cups, arenas and bosses appear, which modes each track offers, and the order those modes open. `pad_placement` can keep the original layout, shuffle within each kind of pad, or shuffle across kinds. Vanilla requirements work with all three. Cup slots and arena slots share the 27-pad limit, so the generator tells you what fit.
- Set pad requirements with `requirement_weights`, choose how often a second lock appears with `two_stage_density`, or write a pad's first requirement yourself with `warp_pad_rules`. A pad's later races open after you win its first race and meet the next lock. With vanilla requirements, the second race needs that hub's Keys, and Turbo Track needs one Gem of each colour.
- Random pad requirements scale to the pool. N. Sanity Beach can ask for up to a quarter of the applicable item pool, The Lost Ruins half, Glacier Park three quarters, and Citadel City and Gem Stone Valley the whole pool, up to 99. Keys cap at four. Boss garages have their own requirement level. The spoiler log lists pad and garage requirements, including hub Keys and second-stage locks.
- `item_pool` sets item counts, including relics. You can leave Keys and Gems on their own checks. Plando, item links, `start_inventory` and `start_inventory_from_pool` work, including starting CTR items that would otherwise be absent from the pool.
- The generator plans a playable opening and gives you your first Boost if the settings leave no early way to reach it. It reports adjustments once per slot and accepts Archipelago's fill when only surplus items remain. Rare dead starts in Rampage Ruins and Key placement failures at Tiny Tiger were fixed. A boss home-track setup with too few eligible racers now explains what to change.

## Custom tracks

<span id="custom-tracks_1"></span>

- **Import race tracks from your own disc.** In Options > Custom Content, press Select to import an xdelta patch. You can also drop the file on the game window or put it in `assets/tracks/import/`. Supported packs supply track names, lap counts and Relic times. The import review explains which tracks it kept or skipped. Play Solo asks for a lap count when the patch supplies none.
- **Race your installed tracks offline.** Arcade and Time Trial have custom track pages after the retail tracks. Use Left and Right to turn pages, R2 to search and L2 to rescan. The Track Library shows installed versions and verifies the files. Large libraries are faster to open and no longer freeze the menus while checking tracks.
- **Put up to 132 custom tracks in a seed.** Add packages to `custom_tracks` to draw from the same pool as retail tracks. They can get pads, cup legs or boss races according to the modes and checkpoints the build supports. Use `required_entries` to guarantee a pad or `cup_custom_legs` to control how many custom tracks are in each cup. Registered tracks use their names in checks, and new rooms also understand generic custom track names in hint commands.
- **Get missing tracks from the room.** In Options > Custom Content > Current Seed, use **Install missing content** to get the registered Saphi packages the room needs. The registry updates without a client release and can be cached. Downloads follow author permissions and withdrawals, even when Saphi still lists the track. The game checks the room's exact files before installing. When it cannot download a file, the room list shows the source or import instructions where known.
- **Multiple modes can share one pad.** Country Speedway, Cubic Circuit, Nina's Nightmare, Pepsi City, Sunken Sprint, Toasty Terrace and Cortex Vortex can use a separate build for Relic Race. Current Seed fetches both sets of files and the AP boxes keep the same numbers across them. Relic-only tracks can start as a one-kart event without AI paths.
- **Reviewed modes, crates, fruit and placed letters apply automatically** on supported track builds in new rooms. Arabian Heights Day 1.0.0 gets CTR Challenge, a three-lap Relic Race and four Wumpa crates. Jungle Boogie N-Gage gets more weapon crates, and placed letters add CTR Challenges on supported N-Gage versions of Assembly Lane, Out Of Time and Jungle Boogie. The old `track_fill` and `placed_track_letters` keys are accepted and ignored. New exports leave them out. With Track Origin Letters on, full-mode Inferno Island uses C, N and K for its three letters.
- **Re-import Lolo Racing GP 2** for the 16 courses with reviewed Relic times, or use **Update Relic data** when the Library offers it for an older Saphi install. Make a new room to use the new modes. Existing rooms keep their pinned files, checks and mode rules.
- **AP box layouts** now cover more builds, including Acropolis, Nina's Nightmare, Toasty Terrace, Arabian Heights Day and Sunset Vista. Without a layout of its own, a custom track can use weapon crate positions. Layout and pickup logic is tied to the reviewed revision. Unreachable crate positions on tracks such as Ancient Lake, North Pole, Matsuri and Lockbox Adventure stay out of new rooms. Some Toasty Terrace boxes have a Mask route, and Yoshi Circuit 1.1.0 needs one Boost to finish.
- **Cortex Vortex** can be off, in the pool or guaranteed its own pad. It runs two laps in Trophy Race and CTR Challenge on its own pad, and three in Relic Race. It plays its own music by Lockheart. Tizi Madness remains a Mask-refill practice track outside seeds because part of the track is closed off.
- **Music and author credits.** The game fetches missing Saphi music separately and retries a song that fails to start. A track with no song of its own uses retail music, consistently picked for that room. Coco Park 2025 uses the Coco Park theme. Track and music credits appear on pads, at race intros and in results, including cup legs.
- **Export and authoring tools.** Export one verified track with a public source, or use **Export Ready YAML** to save a player YAML with your Ready tracks, including both file sets for split builds. Use `track_key` for new entries. Older `content_id` entries still work. Box Author Mode lets you place and export AP boxes, with room for 2,048 placements in the retail and custom authoring tables. Custom Tracks exports room descriptors and lets you enter Relic times for the managed Baby T Park build.

## Adventure saves and Play Solo

<span id="play-solo"></span>

- **Switch rooms by loading a different Adventure save.** The picker shows which room the save is linked to, with an option to hide the server address when streaming. Connection shows the live room separately from saved settings.
- **Play Solo hosts one to four local CTR slots.** Start at the title screen or choose a solo seed in Options > Connection. Add players from the Review screen, or import a `.archipelago` file or `AP_*.zip` with up to four CTR players. Link each player to a different Adventure save on memory card 1. Load a player's save to play that slot. Items and traps for another local player wait for them to load their save.
- **Four presets** ship in the client: Quick, Standard, Full Adventure and Trophy Hunt. Trophy Hunt is a trophy-gated 101% run with shuffled bosses and more checks. Edit options in groups, import your own YAML or put it in `solo/inbox`. Use a YAML for lists such as track or weapon pools.
- **Pick tracks for your next seed.** Set an installed track to In pool or Own pad. Play Solo distinguishes installs from different sources even when they share a name and version. **Save YAML for a room** exports the selected options and tracks, with one YAML document per player for a local multiworld.
- The bundled runtime uses Archipelago 0.6.8 and starts a private server on your PC. You can play offline, with DeathLink switched off for all local slots. Back up the `solo` folder along with your memory cards. Play Solo explains what to restore if `ctr.apworld` is missing.

## New checks and options

- **Item Boxes per Track** (`item_box_count`) lets you choose 0 to 50 AP boxes per track and defaults to 15. The old `box_locations` switch maps to 15 or 0 when no count is supplied. The 18 retail race tracks have 787 spots in total, up from 241, with the original spots keeping their numbers. Some spots need Boost or USF, including plateau boxes in N. Gin Labs and some boxes and crates in Hot Air Skyway. Individual tracks can have fewer than 50 spots.
- **Weapon crate checks and Wumpasanity.** Turn on checks for up to 50 weapon crates per track, and for Wumpa crates, loose fruit or both. You still get the normal pickup. Crates and fruit that are checks show whether they are in logic and return to their normal colour after collection. AP box numbers and optional **Crate / Fruit Numbers** help you find a particular check.
- **More race checks.** Get first-lap checks, podium rungs in cup legs, cup sweeps for winning all four races in one run, Relic Race Perfect on supported custom tracks and Reach 10 Wumpa checks in cup legs or boss races. Cup-only tracks can get podium rungs of their own.
- **More Crystal Challenges.** Turn on Crystalsanity to make every crystal a check. Parking Lot, The North Bowl and Lab Basement join the default arena pool. Set the challenge count to zero to leave arena pads and checks out while keeping Purple CTR Tokens in the pool. Completed challenges can be replayed. With Itemsanity, arenas draw from unlocked Turbos, Bombs, Missiles, Shields and Masks. Boss races can use the full unlocked pool.
- **Choose the race on a pad.** The Race Type Menu can show on every track pad or only where a race can pay a check. With `adventure_structure: trophy_ctr_combined` (formerly `ctr_first`), first place in CTR Challenge pays the Trophy check, and winning with all the letters also pays the CTR Token.
- **Hints and Spoiler Items.** Pad Approach Hints can hint in-logic pickups, rewards and boss checks as you approach, once per location. The whole room sees them. You can make hints wait for Warp Pad Preview or limit them to progression. Spoiler Items can hide pad previews and box colours until you receive their items. Hint commands also understand groups for per-character stats, tracks, arenas, modes, relic tiers, podiums, bosses, item boxes and Hit Character checks.

## Bosses and the final race

- **Shuffle boss tracks, racers and weapon kits.** Limit the eligible tracks, characters and weapons with the respective pools. Garages and the tracker show who you'll race, where, and what they're using. A drawn racer and the garage's original boss trade places in the race field until you beat the garage.
- Turn up to four garages into four-race boss cups, or use the Purple Gem Cup gauntlet to race the four garage weapon kits in order. With the gauntlet on, Purple is the first cup chosen, so you can play it with fewer than five cups. Boss cups respect the one-lap setting.
- Give N. Oxide a custom weapon profile, require zero relics for the Final Challenge, or race five armed rivals on Oxide Station or Cortex Vortex with the Chaos final. A venue used only for the final adds no lap, crate or Reach 10 Wumpa check unless another race offers a route to it. With garages off, `oxide_goal: none` is read as disabled.
- Oxide Station pickups in new rooms can be reached through a repeatable race or left out if the first Oxide race was their only route. Turn on the Oxide 1 filler option to give Wumpa Fruit at checks you can only reach through that first race.
- Bosses on shuffled tracks handle lanes, hazards and targeted weapons better. On shuffled tracks or with a shuffled kit, dropped beakers, TNT and Nitro clear once the boss has driven half a lap past them. Thrown TNT frees its slot when it explodes. Boss Music lets you use the venue's own music.

## Wumpa Shop, items and traps

<span id="shop-and-generation"></span><span id="items-and-traps"></span>

- **Wumpa Shop.** Spend banked fruit on checks at a hub save screen. The shop defaults to 10 slots per hub, can hint its stock, and can keep progression out of the shop if you prefer. A slot's price is independent of its item. Shop Trap Items lets it disguise traps. `wumpa_shop_prices` adjusts prices and stock thresholds. `wumpa_shop_logic_scale` changes when logic expects you to afford them as you find Keys.
- **Bank Wumpa and set a Wumpa goal.** Fruit above 10 and fruit you keep at the end of a race count toward the bank. Exiting, restarting or losing to DeathLink also banks the fruit you picked up, minus hits. Starting fruit doesn't count. You can replay a won race to farm, and Wumpa bundles are on by default.
- **New traps** include Clocked Out, Reverse Camera, Always Jumping, No Drifting, Rival Surge, Mud Season, Limp Mode, Stuck Steering and Wumpa Leak. Lasting traps follow Trap Duration except Stuck Steering, which lasts seven seconds. Ignore Dirt blocks Mud Season while you hold it.
- Nitro Drop and Red Potion hit your kart directly. Item Reroll and Forced Use still go through if you fire during the warning, and wait for your next weapon if your slot is empty. Wumpa Wipeout clears even fruit above 10. Several trap weights are lower by default and the feed rolls each trap warning into one line.
- **Trap Display** (`trap_display`) can disguise traps as progression or mix them with filler on boxes, pad previews and eligible shop stock. Hints and the feed still identify traps.
- **Reserve Top-Up** is on by default and adds about a quarter of your boost reserve when it lands during a race. **Turbo Grant** gives a Turbo at each race start or restart once received. With Itemsanity, it also needs the Turbo item.

## DeathLink

- **Weapon Hit** spins you out like a weapon hit and respects shields, masks and invincibility. Use `weapon_hit` or `mask_reset` in place of the old `any_hit`.
- The new DeathLink settings page gives DeathLink its own place in Options. An incoming death applies to a live race, or on unpause if it arrived during that race. Deaths that can't apply show an ignored notice unless you turned the item feed off. A burst can show one summary.
- Relic Races have stakes while a relic check is open and in logic. Race Loss in a Gem Cup applies to the whole cup, and a loss caused by an incoming death never sends one back.

## Tracker, pads and menus

<span id="tracker-and-menus"></span><span id="quality-of-life"></span>

- **Start a race from the tracker.** Pick a pad or garage on the map to start it. The tracker explains locks, shows individual Trophy, CTR, relic, lap, podium, letter, crystal, numbered AP box and shop checks, and includes separate cup legs and boss routes. Use the D-pad to move between cards. Received starting items count, and shared checks count once across a pad or cup. A cleared race reads Replay.
- Green or blue-violet pad glows require a check in logic. Red marks locked or out-of-logic checks, orange highlights partial or out-of-logic progress on the map, and grey marks finished pads. Closed pads stay off the green map dots. The feed announces pads, doors, garages and shop stock when you can use them, and letter notices wait until you can enter the challenge.
- **Travel between unlocked hubs** from the pause menu. N. Sanity Beach is first and Citadel City drops you safely on the upper landing. The pause menu puts Tracker and Travel near the top. Gameplay Options includes AI Difficulty and the mask hints viewer. Multi-part goals fit across several lines on the pause Relics page and tracker.
- **Controls and Kart Setup.** Pick a device per player, remap buttons, sticks and AP shortcuts, and set a deadzone in Options > Controls. Progressive Boost and Stats let you pick a lower unlocked rank. Kart Setup is also available while paused in Adventure races and cups. Character switching stays in the hub. Arcade, Time Trial, Versus and Battle use original kart stats, boosts and items. Only Adventure can send AP checks.
- AP menus use consistent controls and device-aware button labels. Long names fit or scroll, including pad and race titles. The item feed batches repeats and has All, Important and Off settings. Important hides filler and shop stock lines. Off also hides DeathLink popups.
- **Recorded AI laps** are experimental and off by default. Record clean flying laps or play matching `.navlap` files on up to three shared AI lines, including in Arcade on verified Arcade-capable custom tracks. **Only My Recordings** filters by driver name, and **Several Laps Per Driver** can fill more lines from the same contributor.

## Fixes

<div id="client-fixes"><span id="fixed"></span><span id="fixed_1"></span><span id="fixed_2"></span><span id="fixed_3"></span><span id="fixed-since-alpha-2"></span><span id="fixed-since-alpha-1"></span></div>

- **Connection and saved progress.** The client resends checks to the same room after a disconnect. Universal Tracker keeps items from custom track checks and restores rooms when their pinned picks and logic match. F5/F8 quick saves remember the track, mode, route and custom revision, and refuse a different race before loading.
- **Hub and menu stability.** Fixed crashes during pad updates, the credits and idle title intro, and when moving on from a mask hint. The tracker waits for the save camera to stop, and Travel closes the save menu before leaving. Pads refresh when a Key arrives in the hub, and beaten boss garages keep their red stars.
- **Race and cup results.** Fixed AI lap counting on the N. Gin Labs barrel ramp, short starting grids when rivals are in garages, and mixed-up podium animations when racing the same character as the boss. AP Gem Cups award their own cup check and podium text, and retail cups still award their Gem.
- **Graphics and sound.** Fixed distant kart tyre wedges, widescreen grass cutting across the road, missing wall and stand pieces, draw-distance cracks and spikes in busy scenes, Warp Orb in Mirror Mode and incorrect sizing on maximized startup. Split-screen draw-distance changes now apply during a race. Busy races have more room for effects and skip excess effects instead of crashing. Fixed missing engine sound and exhaust after backing out of a pad and looping podium sound in the hub.
- **Checks and generation.** Crate and fruit pickups show the send line for each item. SlotLock and similar worlds can wrap a CTR rule without breaking generation. Fixed custom boss venues using a retail track's boxes and prevented mismatched box layouts from sending the wrong checks.

## Updates and verifying your download

<span id="verifying-your-download"></span>

- **Beta 1 is a manual download.** The [GitHub release](https://github.com/dowlle/ctr-native-ap/releases/tag/v0.3.0-beta1) has 11 unsigned assets, including Windows and Linux client archives, `ctr.apworld`, YAML, debug symbols and the accompanying SHA-256 files. This beta has no signed manifest.
- **Linux or Steam Deck:** download the archive and its matching `.sha256` file to the same folder. Run `sha256sum -c ctr-archipelago-v0.3.0-beta1-linux-x86.tar.gz.sha256`. Look for `OK`.
- **Windows:** in PowerShell, run `Get-FileHash .\ctr-archipelago-v0.3.0-beta1-windows-x86.zip -Algorithm SHA256`. Compare the Hash with the first value in the matching `.sha256` file. You can check the standalone `ctr.apworld` and debug symbols in the same way. If the hash differs, download the file again before using it.
- **The in-game updater is for newer stable releases with a valid signed manifest.** Beta 1 can offer 0.3.0 stable once it is available and signed. The updater verifies the release, preserves settings, saves and solo seeds, and keeps rollback copies of the files it replaces. The tagged setup guide covers recovery if an update is interrupted.

## Known limitations

<span id="known-issues"></span>

- Rare seeds with a very large custom track pool can fail to generate. One known case used 132 tracks. Try generating again and send the YAML if it keeps happening.
- Modes depend on the exact build. Space Labs 1.2.4's race build fails file validation. Use its separate Time Trial build for Time Trial or choose a different course for the seed. Time Trial-only tracks need additional modes to be usable in Adventure or Arcade.
- The patch importer handles race tracks and skips arenas and LZMA-compressed patches. Custom races in two-player Adventure run for player 1 only. Opening a room directly from a room-page link is Windows only.
- Saphi downloads can hit rate limits. Give the service a minute when the game says it's busy. A room's files must match before the game can install them.

## Thanks

Thanks to MarioSpore for box numbers, pad rules, hint groups, Weapon Hit, trap and Turbo Grant ideas, Dex for arena, Spoiler Items, crate numbers and recorded lap ideas, BEXUS99 for filler, Clocked Out and pad reports, and DragRedSim for the stat bar report. Thanks to SoraKH13, sturg, FruitLion8, Em and Bethany for reports and testing, and to AlienGenie for Always Jumping.

Thanks to thecodingbob and the CTR Native Expanded contributors for the Controls page and rendering fixes, FrostedWombat for the Coco Team Racing import, Lockheart for Cortex Vortex and its music and for Baby T Park, and LRG2Pancho, Boxic, Lolothesamurai, PanchoPew and the track makers on Project Saphi. Thanks to everyone on Discord who tested, shared YAMLs and sent ideas or reports.

## Found a problem?

<span id="what-to-test"></span>

Post in Appie's Games on Discord using the invite above. Include your platform, client version, what happened, and the room or YAML if it matters. For a crash, `support-bundle.bat` on Windows or `./support-bundle.sh` on Linux creates an archive you can review before sharing it.

[See earlier test builds and their individual notes on GitHub](https://github.com/dowlle/ctr-native-ap/releases).
