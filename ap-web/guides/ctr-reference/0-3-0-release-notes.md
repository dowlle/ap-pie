**[Download 0.3.0 beta 1](https://github.com/dowlle/ctr-native-ap/releases/tag/v0.3.0-beta1)** · **[Setup guide](/ctr/setup)**

> **This is beta 1 of 0.3.0, a test build.** v0.2.4 is still the stable version.
> The in-game updater only offers stable releases, so grab new test builds by hand. Beta 1 can offer 0.3.0 stable once it is available.
> Use a new folder, and keep your 0.2.4 install as it is.
> This page grows with each test build and turns into the 0.3.0 release notes. Coming from alpha 7? Start with [0.3.0-beta1](#030-beta1).

0.3.0 is the biggest update so far. Every seed now comes from one generator and the YAML is one flat list of options. Custom tracks are part of the game: import them, race them in Arcade, or put up to 132 in a seed. There's also Play Solo, a Wumpa Shop, boss randomization, a bunch of new checks and traps, and an in-game updater for the next release.

## 0.3.0-beta1

This is the first 0.3.0 beta. The changes here are since alpha7. Use the beta1 client and beta1 APWorld together for new seeds. Keep v0.2.4 for rooms generated with 0.2.x. [Setup instructions for this build](https://github.com/dowlle/ctr-native-ap/blob/fe8785259f6258516773fb4e64176f29e3cee3ab/SETUP.md)

Report beta issues in Appie's Games on Discord, linked at the top of this page. Include your platform, room or YAML, and what happened.

### Adventure saves and Play Solo

- Switch rooms by loading a different Adventure save.
- Play Solo supports up to four CTR slots in one local multiworld. Load a player's Adventure save to play their slot.
- The save picker shows the selected room. You can hide its server address when streaming.
- Added Trophy Hunt, a trophy-gated run to 101% with shuffled bosses and more checks.
- Export a player YAML from Play Solo or export Ready tracks from Custom Tracks.
- Play Solo keeps both installs when two builds share a track name and version. The picker shows which source each came from.
- Play Solo tells you what to restore if `ctr.apworld` is missing.

### Custom tracks

- Trophy and Relic Race share a pad on supported split builds. This includes Country Speedway, Cubic Circuit, Nina's Nightmare, Pepsi City, Sunken Sprint, Toasty Terrace and Cortex Vortex.
- Import Lolo Racing GP 2 again to get the 16 courses with reviewed Relic Race times. For an older Saphi install, use **Update Relic data** when the Library offers it. These updates apply when you make a new room.
- Added and adjusted custom AP box placements, including Acropolis, Nina's Nightmare and Toasty Terrace. Some layouts now work across versions of a course. Split builds use positions verified for both the race and Relic files.
- Reviewed extra modes and pickups on supported track versions now apply automatically in new rooms. Arabian Heights Day 1.0.0 gets CTR Challenge, a three-lap Relic Race and four Wumpa crates. Jungle Boogie N-Gage gets two new rows of weapon crates.
- Placed letters also apply automatically in new rooms. They add CTR Challenges to supported N-Gage builds. This includes Assembly Lane, Out Of Time and Jungle Boogie. The `track_fill` and `placed_track_letters` YAML keys are accepted and ignored, so older YAMLs still load. New exports leave them out.
- Added the Mask route to the logic for some Toasty Terrace boxes. Yoshi Circuit 1.1.0 needs one Boost for its finish. Some Hot Air Skyway boxes and crates require USF, as do the plateau boxes in N. Gin Labs.
- Coco Park 2025 uses the Coco Park theme. Updated the credits for Cubic Circuit and Cortex Vortex music.
- Track downloads now honor withdrawals even if the course is still listed on Saphi. When a room needs a withdrawn file, This Seed shows the reason and source.

### Tracker and menus

- Move directly between tracker cards with the D-pad. Check the tracker for shop slots, numbered AP boxes, letters, crystals and cup routes.
- The tracker counts items granted by the server, explains more locked races and can mark partly reachable pads in orange. Closed pads stay off the green map dots.
- The spoiler log lists warp pad and boss garage requirements again, including hub Keys and second-stage locks.
- Garage open notices wait until you can enter the garage.
- Added a DeathLink settings page. Connection shows the live room separately from saved settings.
- Long track names fit on warp pads and race banners. N. Sanity Beach is first in Travel, and the AP speed readout is gone from the race HUD.

### Shop and generation

- Turn on Shop Trap Items to let the Wumpa Shop disguise traps.
- The APWorld honors standard Archipelago starting inventory, including CTR items missing from the seed's pool.
- CTR accepts Archipelago's fill result when only surplus items are left.
- Fixed rare generation failures where a shuffled Key used the last Tiny Tiger check or a start in Rampage Ruins had no way out.
- With the Oxide 1 filler option, checks you can only reach through the first Oxide race hold Wumpa Fruit.

### Client fixes

- Fixed a hub crash during warp pad updates.
- Fixed black wedges from distant kart tyres and incorrect sizing when the game starts maximized.
- Beta1 can offer the 0.3.0 stable update once it is available.

### Known limitations

- Generation can fail on rare seeds with a very large custom track pool (one known case with 132 tracks). Rerolling the seed works.
- A track can have different modes in different revisions. Check the version you installed. If Relic Race is missing, choose an edition with reviewed Relic data and make a new room with it. Existing rooms use the files and modes they were generated with.
- Space Labs 1.2.4's race build fails the client's file validation. Use its separate Time Trial build for Time Trial or choose a different course for an Adventure seed.
- Project Saphi downloads can hit rate limits. Give the service a minute if the client says it is busy.

### What to test

- Save and resume an Adventure connected to a hosted room. If you have a local multiworld, try switching between two players' saves.
- Re-import a patch or update an older Library install, then pick the updated edition in Play Solo and try its Relic Race.
- Queue missing custom tracks for a hosted room, then try the modes on a track with split builds.

## Alpha 7

Alpha 7 is a small release from `main`. It adds many more AP box spots to the retail race tracks, lets a custom track use a separate build for Relic Races, and leaves Tizi Madness out of every seed.

### Before you update

- Use the alpha 7 client with the alpha 7 APWorld. Your alpha 6 YAML still works. Rooms made with alpha 6 should still connect, because they keep the box spots they were made with. Rooms from before alpha 6 may be refused on the changed retail box files: keep the matching older client for those. Rooms made with alpha 7 need the alpha 7 client. Rooms from 0.2.x still need 0.2.4.
- Quick saves (F5) made with alpha 6 may not load. Make a new one if one is refused.

### New

- Retail AP box spots: the 18 retail race tracks now have 787 spots, up from 241 built-in ones, up to 50 per track. The built-in spots keep their numbers, positions and rules, and the new spots are numbered from 16. Item Box Count up to 50 now has real choice on most retail tracks (Hot Air Skyway, Slide Coliseum, Tiny Arena and Turbo Track reach the full 50; most others are in the 40s). New spots need no boost. The one exception is Papu's Pyramid, where one box on the Tiziano wall needs a boost and hard shortcut knowledge. A few spots that may hang in the air are held back until they are checked by driving, so some tracks have fewer than 50 for now.
- Merged mode builds: some custom tracks ship their modes as two builds, for example Toasty Terrace 1.3.0 with the crates, letters and Arcade, and 1.3.1 with the Relic Race lap graph. A track can now name a second build just for Relic Races. Relic Races use that build and every other mode uses the main one. The track keeps its name, crates and music from the main build. Toasty Terrace is the first track to use it. If the Relic build is missing, Current Seed downloads it as part of the same track.
- Box Author Mode holds 2048 placements instead of 512, with separate tables for retail and custom tracks. This only matters for people placing boxes with the authoring tool.

### Fixed

- Tizi Madness is left out of every seed at every shortcut knowledge level, and Play Solo leaves it out of the new-seed picker and the YAML export. Part of Papu's Pyramid is closed off on this track, so the checks beyond the closure could not be reached. Renaming the track does not bring it back.

## Alpha 6

Alpha 6 fixes the Oxide Station softlock and a long list of custom track problems, and adds Kart Setup during a race, named race and cup rewards in the tracker, CNK letters on Inferno Island and author credits on custom tracks. It also reorders the hub pause menu, makes pads and the tracker count shared checks, and fixes Citadel City travel and cup win text. Thanks to Dex, MarioSpore, Em and Bethany for the reports behind it.

### Before you update

- Use the alpha 6 client with the alpha 6 APWorld. Your alpha 5 YAML usually still works. Rooms made with alpha 5 or another earlier 0.3.0 build usually connect, but that is best effort and depends on the room's saved picks and rules still passing the checks. If one is refused, the connection screen shows which versions are involved, and you keep the matching older client for that room. Rooms made with alpha 6 need the alpha 6 client: an alpha 5 client refuses those that use custom tracks or Item Box Locations, and some others too. Rooms from 0.2.x still need 0.2.4.
- There is one new YAML option, Track Origin Letters (on by default). It only changes tracks that ship the origin game's letters, which is Inferno Island for now.
- Quick saves (F5) made with alpha 5 and replay checkpoints won't load. Make a new one.

### Fixed

- Oxide Station: its pickup checks used to depend on the one-time Oxide 1 race, so a missed crate could leave a seed unbeatable. In new rooms each pickup has a repeatable route or, if Oxide 1 is its only route, is left out. A pickup collected during Oxide 1 still counts. Rooms you already have keep the rules they were made with. Thanks Dex for the report.
- Custom track crates that can't be reached are out of the pool in new rooms: Matsuri's Item Box 1 sits on a crate at the origin high above the track, and Lockbox Adventure track 4 has the same kind of crate below the road. Existing rooms keep their seats.
- Crate logic is corrected on several tracks. Sewer Speedway's bridge crates, Cortex Vortex's start and finish pickups, and Country Speedway, Toasty Terrace, Royal Raceway and Green Hill Raceway use rules pinned to the reviewed track revisions. Some of these are cautious (Boost 2) until someone has driven them.
- Relic-only custom tracks start from their pad. A track with relic crates and a lap graph but no AI lines used to refuse to start. Relic Races load as a one-kart event now.
- Missing music on custom tracks: Saphi tracks can have separate track and music versions, and seed downloads now use the current music like the track library does. Opening Custom Tracks downloads music that is missing from an installed track. A song that fails to start is tried again. A track with no music of its own plays the music of a random retail track, the same one every time in the same room, instead of always Roo's Tubes. Music decisions in seed races and boss venues are written to `ctr-ap.log`.
- Quick savestates (F5 and F8) remember their track, mode and route, and custom tracks also their package revision. F8 refuses a save from a different race before it touches the game.
- Pad Approach Hints now include weapon crates, Wumpa crates and loose Wumpa on track pads and every cup leg, and an open boss garage hints its encounter and venue checks. They follow your progression and Warp Pad Preview settings. The delayed "crates checked" count lines in the item feed are gone; item lines and the log lines stay. Thanks Dex and Em for the reports.
- In new rooms, a track that is raced only in N. Oxide's Final Challenge, for example Cortex Vortex as the final with `cortex_vortex_track: off`, gets no lap, Reach 10 Wumpa or crate checks of its own in new rooms. A check with another route keeps its place. Thanks Bethany for the report.
- `oxide_goal: none` with `boss_garages` off no longer stops generation. With no garages there is no Oxide race to keep, so it is read as `disabled`. Thanks MarioSpore for the report.
- Boss beakers, TNT and Nitro break once the boss has driven half a lap past them on a shuffled venue or with a composed kit, and a thrown TNT frees its slot when it explodes. This is the N. Tropy on Turbo Track case where he drove through his own beakers. Retail home races keep their old behaviour. Thanks Em for the report.
- Pad unlock lines wait until you have the Keys to reach them, and a door's line says how many ready pads are behind it. The all-letters message works again and waits until you can enter that track's CTR Challenge. Thanks MarioSpore and Bethany for the feedback.
- Older rooms keep working after the track list is updated. A room keeps the generic slot and title it was made with even if the track later gets its own name, and In Universal Tracker, alpha 6 rooms restore fully and older rooms restore when their track picks and logic still match. A custom track that gets a new revision inherits the reviewed rules of the one before it, and crates added in the new revision stay out of the pool until they are reviewed.
- Hints for custom tracks that aren't registered: in new rooms, both "Custom Track N" and the track's own name work, for items and for locations. Before, only the room's title was known to the server and a hint with the generic name ended in "Too many close matches". Rooms you already have keep the names they were generated with.
- Shared checks: Itemsanity weapon uses and other checks that more than one race of a pad can earn now count on pads and in the tracker. Before, a pad with only those checks left stayed green and its CTR Challenge stayed on Start while the tracker's footer showed zero left, and the pad's tracker rows left the checks out. A pad with only shared checks left now takes its green or red from their logic state, the Checks page names the shared families and counts them, and when everything is done the pad turns grey and its races read Replay. Cups follow the same rule and count a shared check once across their legs.
- The tracker card draws the 10W mark only when that track (or the room) has a Reach 10 Wumpa check, so cards without one no longer show a mark that can't tick.
- Travel from the pause menu to Citadel City lands you on the upper landing beside the save screen, facing into the hub. It used to land on the ramp in front of the screen, and the kart rolled back down. The other four hubs are unchanged.
- Gem Cup wins in AP seeds: the podium says CUP WON and, when the cup has a win check in the seed, shows its item, without the Trophy text or the Trophy voice line. Before, it could show the Trophy text from a lookup meant for tracks. Gem Cups played without a room keep the retail Gem. A lost cup still goes back to the hub without a podium.
- Patched custom tracks get their registered names by road instead of generic titles. Your installed copies and existing rooms keep their file pins. Five left-over levels from Lockbox Adventure and 30th Anniversary Adventure are hidden from import, Arcade, Time Trial and Play Solo.
- The client now identifies itself to Project Saphi as `CTR-AP/<version>` with the repository link, instead of a fixed old name. No player name or host name is sent.

### New

- Author credits for custom tracks: one credit line on a track's pad, on the race intro and on the results, and on each leg of a cup race (the cup pad itself has none). It names the track author, and the music author separately when the names differ (Cortex Vortex shows Lockheart). Credits come from the track registry for the exact track files, and from the track package or room data when the registry has none. If no author is known, the line names the track's source, such as the patch file name or Project Saphi. Retail tracks show no credit.
- Kart Setup in the pause menu of Adventure races and cups (not Arcade, Time Trial, Versus, Battle or 2P). It uses the same stat and Boost rows, ranks and storage as the hub picker, and a change in a race shows up in the hub and the other way round. Time stays paused while the page is open. Character switching stays in the hub.
- The in-game tracker CHECKS page opens with named Trophy, CTR and relic rewards, podium places, perfect runs and lap checks, then cup wins, sweeps and legs, each with its tick and In Logic, Out or Unknown state. N. Oxide's two races have their own win checks. Up and Down page through the rewards and the pickup counts.
- CNK letters on the full-mode Inferno Island. With Track Origin Letters on, its letters are C, N and K in the seed, the tracker and the log. Lettersanity still uses three slots, and rooms without origin letters stay as they were.
- Item Feed in OPTIONS > Archipelago has All, Important and Off. Important skips filler you send or receive and Wumpa Shop stock lines, and keeps everything else. Off hides the whole feed, DeathLink popups included. Your old On and Off settings carry over.
- Random pad requirements can ask for up to the whole pool. The cap grows with the hub: a quarter of the family you picked in N. Sanity Beach, half in The Lost Ruins, three quarters in Glacier Park and the whole family in Citadel City and Gem Stone Valley, up to 99. Keys still stop at 4. Rooms from before keep their old caps.
- Missing custom tracks are easier to find. The hub banner counts the tracks your seed is missing and points to Options > Custom Tracks > This Seed, a pad with a missing track stays grey and tells you where to install it, and Custom Tracks opens with Install missing selected when downloads are possible.
- Hub pause menu order: Resume, Tracker, Travel, Select Character, Options, Quit. AI Difficulty and the Aku Aku or Uka Uka hint viewer (whichever mask you have) moved into Options (Gameplay page). Options in the hub opens the same page list as the main menu, with the retail Sound and controller page among them. Connection, Play Solo, Custom Tracks, Room links and Box Author Mode stay visible and say they belong to the main menu. Sound changes save when you leave by Back or Exit.
- The goal shows one part per line on the pause Relics page and at the bottom of the hub tracker map, above the Wumpa Shop line: Oxide encounter, boss wins, Gem colours, Wumpa banked. A line scrolls only if one part is still too wide. Before, the pause page crammed them into one line that ran off the screen, and the tracker showed only the Wumpa goal.
- Export YAML works for any verified installed custom track with a known public source, not only Baby T Park. The Library says why when it can't. Play Solo > Custom Tracks has Save YAML for a room. YAML entries use `track_key` to name the track. `content_id` still works, and an entry with both must agree.
- AP boxes on Arabian Heights Day (27 spots) and Sunset Vista (24 spots, no boost needed).
- Recorded AI laps: with Save AI Lap Recordings on, clean flying laps are saved from Time Trial on custom tracks and from seed pads, cup legs and custom boss venues, under the track's package identity. Only My Recordings, in OPTIONS under Authoring and with Use Recorded AI Laps on, races only the recorded laps that match your Driver Name (or your slot name if that is empty). Recorded AI laps can drive in Arcade on verified custom tracks that support Arcade; Time Trial only tracks can't be raced there yet.

## Alpha 5

Alpha 5 started as a short follow-up to alpha 4 and grew a bit. It fixes the hub crash BEXUS found, lost checks after a dropped connection and some nasty rendering bugs. It also adds crate and fruit numbers, the first check pages in the in-game tracker and rendering fixes from [CTR Native Expanded](https://github.com/thecodingbob/ctr-native).

### Before you update

- Use the alpha 5 client with the alpha 5 APWorld. Your alpha 4 YAML still works, there are no new YAML options.

### Fixed

- Play Solo stopped with an error before the track list if one of your tracks had been downloaded for a seed and its folder name had a version number in it, like Baby T Park 1.0.2. Play Solo now reads those tracks correctly, and one track it can't use no longer stops the whole list; it skips that track and writes it to the log.
- A pad that asked for 20 or more of something (relics, trophies or tokens) crashed the game in its hub. Pads show counts up to 99 now, and anything above 99 shows 99 but still opens at the full count. In alpha 4 you'd only run into this with your own `warp_pad_rules`; in alpha 5 random pads can go higher too if you make the item pool bigger (see New). Thanks BEXUS for the report.
- If your connection dropped, the client can take up to about 35 seconds to notice. A check you got in that window could get lost: the server never got it, and a crate or fruit stayed done in your game, so you couldn't collect it again until you restarted. The client now keeps every check it sends and, when you reconnect to the same room, sends again whatever the server doesn't have yet. A check already lost on alpha 4 isn't recovered by this, but restarting the game reopens the crate so you can collect it again. Thanks SoraKH13 for the report.
- Wumpasanity and Itemboxsanity checks didn't show the line saying what you sent and to whom, the way letters already did. They do now, one line per pickup. Your own items still show up as received, and the crate count line is unchanged. Thanks BEXUS for the report.
- Pinstripe's garage star used to disappear from the Citadel map after you beat him. It turns red now, like the other three beaten garages. Unbeaten garages still flicker, and locked ones stay grey. Thanks SoraKH13 for the report.
- When a shuffled boss was the same racer as you, the podium mixed the two up: both played the losing animation and then disappeared while the camera panned. Winner and loser stay separate now. Thanks sturg for the report and the video.
- A piece of a stadium wall or stand could drop out at mid distance, and you'd see the sky or grass behind it. Fixed.
- In 16:9 and wider, a flat grass wedge could cut into the road at the edge of the screen. Fixed.
- Increase Draw Distance left thin cracks in towers and stadium roofs, and some rows of stands fell back to a flat low detail wall. It scales every detail distance together now. It's still off by default, so you only saw this if you turned it on.
- In split screen, Increase Draw Distance takes effect straight away when you switch it on in the middle of a race, not only from the next one.
- Really busy scenes could blow up into long spikes across the screen, with the sky, trees and houses stretched everywhere and sometimes the HUD gone. You'd mostly see it on dense custom tracks like North Pole with Increase Draw Distance on. Fixed. Custom tracks also get more room to draw with that option on, so bits of terrain don't drop out for a frame.
- If you backed out of a warp pad, your kart drove on without its engine sound and exhaust. Both come back now. Thanks FruitLion8 for the report.
- The red triangles over the warp pads are gone from the hub behind the name entry. The wooden key doors and boss garages used to miss a piece; they're whole and closed now, and every warp pad has its blue beam, rising wisps and spinning trophy.
- Crystal Challenges with Itemsanity only draw from the weapons that help there: Turbo, Bomb, Missile, Shield and Mask. TNT, Nitro, Beaker, Clock and Warp Ball are left out. Boss races still use everything you've unlocked. Thanks Dex for the report.
- Generating a seed prints one message per slot, listing what the generator adjusted in plain words. A YAML that needs no adjusting prints nothing. Before, you'd get a separate warning for each option.
- If `boss_track_assignment: character_home_track` can't find a different racer for every boss garage, the error now explains why: a racer only fits a garage when their home track is allowed by `boss_track_pool` and `retail_tracks` and supports that garage's attack. It lists the racers that do fit and suggests allowing more tracks or racers, or `independent_track`. Thanks Bethany for the YAML that showed it.

### New

- Crate / Fruit Numbers, in OPTIONS > Archipelago, off by default. Turn it on and every weapon crate, Wumpa crate and piece of loose fruit that's a check shows its number when you're close enough, the same one as in its location name (Wumpa Crate 12 shows 12). It works in single player adventure races. Objects that aren't checks in your seed get no number, so the numbers can have gaps, and a number goes away once you've collected it. It's a client setting, so no YAML can turn it on. Update Check moved to the Gameplay page to make room. Thanks Dex for the idea.
- The in-game tracker has check pages. Press Square on a map node to see Reach 10 Wumpa, weapon crates, Wumpa crates and loose fruit for that track: collected out of total, plus how many are in logic, out of logic or unknown. Cups get a page per leg (L1 and R1 to switch), and boss garages show the checks of the track their boss race is on, including its Reach 10 Wumpa check. Triangle or Start goes back to the map. This is a first step: podium places, lap checks, perfect relic races, cup rewards, AP boxes, crystals and shop slots don't have their own rows yet. Alpha 6 adds named race and cup rewards to these pages.
- Random pad requirements grow with your item pool. With the default pool nothing changes and random pads still stop at 8. Put more Trophies, Tokens or Relics in `item_pool` `base` and the caps go up with it: with four times as many, pads can ask for up to 32. A smaller pool lowers them. Counts stop at 99 and Keys still stop at 4. Extra copies and starting items don't raise the caps.
- When your client can't use a 0.3.0 room's APWorld version, the connection screen now says `CTR APWORLD VERSION MISMATCH` with a hint, for example which alpha client to use, or to ask the host for the matching client. Before you got a technical error. The exact reason is still in `ctr-ap.log`.
- Checked Wumpasanity and Itemboxsanity crates and fruit go back to their normal colour instead of grey, like Mario Kart: Double Dash. Green in logic and red out of logic are the same. Thanks MarioSpore for the idea.
- Several Laps Per Driver, in OPTIONS under Authoring, off by default. Recorded AI laps use one lap per person, so with laps from only one or two people some opponents fall back to the track's own line. Turn this on (with Use Recorded AI Laps) and their other laps fill those lanes. No lap races twice in one race, but one name can show above more than one opponent. Thanks Dex for the idea. Alpha 6 adds Only My Recordings and supports recorded laps on verified Arcade-capable custom tracks.
- Two Coco Team Racing tracks have their names now: track 3 is Tizi Madness and track 6 is Adventure Path, both by FrostedWombat. If you imported them earlier they keep the old name until you import the patch again. The new name doesn't change which files a room uses.
- Tizi Madness is a practice track for a hard shortcut, so your weapon slot refills with a Mask there, in every mode. Seeds only use it with hard shortcut knowledge, and with Itemsanity you need to find the Mask first, which the logic expects too. Since alpha 7, Tizi Madness is left out of every seed.
- There are a lot more camera shots in the hub behind the name entry. It picks a different hub from last time, and never the same shot twice in a row.
- The credits roll is up to date: AlienGenie for the Always Jumping trap, Lockheart for Baby T Park, the track authors who agreed to downloads in the game and the tools we use.

The wall piece, widescreen and draw distance fixes come from CTR Native Expanded, thanks to its authors.

## Alpha 4

Most of alpha 4 is fixes for things you reported in alpha 3, thanks for all of them! There's also some new stuff to try, like Wumpasanity and weapon crate checks. Want to see the new Play Solo options first? [Here's a short video](https://www.youtube.com/watch?v=E75AYB8IeH8).

### Before you update

- Use the alpha 4 client with the alpha 4 APWorld. Alpha 3 rooms still connect to the new client.
- Your alpha 3 YAML still works. The old `box_locations` switch is now Item Boxes per Track (`item_box_count`): `true` becomes 15 and `false` becomes 0.
- AP boxes are on by default now, 15 per track. If your YAML never mentioned boxes, you'll get them now. Add `item_box_count: 0` to keep them off.
- A few traps got lower default weights: Flatten, Icy Road and Nitro Drop are 4, Reverse Steering is 3, Always Jumping and Mud Season are 2. If your YAML sets a weight, yours wins.
- Play Solo runs Archipelago 0.6.8 now, so YAMLs that say `version: 0.6.8` load fine.
- The in-game track downloads only offer tracks whose authors said yes. Tracks you already have keep working. If a seed needs a track you can't get in the game, This Seed links its Project Saphi page so you can grab it yourself.

### Fixed

- The game could crash in the credits right before Cortex's part. Fixed, and so is a crash when you leave the title screen running until the intro plays.
- Motor Sports Land from the St. Patrick's Day patch crashed at the finish line. Fixed.
- Retry in a Time Trial on a custom track without AI could freeze the game. Fixed.
- The hub save box could stay open after TRAVEL and follow you into the next level, where EXIT crashed. It closes properly now.
- On Papu's Pyramid a few CPUs never counted their laps, so your place was way off. That came from an alpha 3 fix for N. Gin Labs. Fixed.
- When a lot of racers were waiting behind boss garages, a race could start with only seven karts. Races and cups now fill the empty seat with one of those waiting racers. You can hit them too, so a Hit check can come a bit earlier than logic expects.
- Checks only count in Adventure now. Time Trial, Arcade, Versus and Battle can't send them anymore.
- Boss races used the echo of the garage's home track. Now you hear the track you're actually on.
- Custom tracks show their own name in the race intro, the pause menu and cup headings instead of something like "Roo's Tubes".
- Tizi Challenge can be finished.
- The Coco Team Racing tracks you can import don't crash anymore. Track 6 has its crates and turbo pads back and gets a clean outline as its minimap. Since alpha 5, track 3 is called Tizi Madness and track 6 Adventure Path.
- With Trap Display on, the Wumpa Shop doesn't give away a disguised trap's name anymore.
- Missiles and bombs a boss gets from its kit actually lock onto you now.
- Asking for more cups and Crystal Challenges than there are pads doesn't fail anymore. The 27 pads get shared out and the spoiler tells you what you got.
- `warp_pad_rules` works in rooms generated in race mode.
- Smaller stuff: Cortex Vortex standings, the Parking Lot sky, the hub feed overlapping pad titles, the Trophy counter stuck at 16, and On and Off instead of true and false in Play Solo.

### New

- Wumpasanity: Wumpa crates, loose fruit or both can be checks. You still get the fruit.
- Weapon crate checks: up to 50 weapon crates per track can be checks. You still get the weapon. Both are off by default.
- Item Boxes per Track: pick 0 to 50 AP boxes per track. For now no track has spots for more than 15, so that's the real limit. Since alpha 7, the 18 retail race tracks have up to 50 spots each.
- New box spots from a tester on Country Speedway and Gossamer's Castle.
- Pads are green when there's something in logic, red when they're locked or only have out-of-logic stuff left, and grey when you're done, same as PopTracker. Crates and fruit that are checks use the same colours. Since alpha 5, checked ones go back to their normal colour instead of grey.
- The Wumpa counter stops at 10 like the original game. With the Wumpa Shop or a Wumpa goal on, the rest goes straight into your bank, shown right under the counter.
- You can replay Crystal Challenges you already finished.
- Weapons you unlocked with Itemsanity show up in boss races and Crystal Challenges too. Since alpha 5, Crystal Challenges only use Turbo, Bomb, Missile, Shield and Mask.
- Change the AI difficulty between races: pause in a hub and pick AI DIFFICULTY.
- Pads with a second stage show what it needs right under the name.
- Boss Music in Options lets you hear the track's own music in boss races.
- Cortex Vortex on its own pad: Trophy Race and CTR Challenge are two laps, the Relic Race stays three.
- The Final Challenge can need 0 relics now.
- If your settings leave no early check for your first boost, you start with it.
- The feed is a lot calmer: repeated traps and filler share one line with a count, and checks come in batches.
- New cup names from Discord, and Boxic, Lolothesamurai and PanchoPew got their own cup. An author's cup races their tracks first, Lockheart's too.
- When the seed picks your racer, a random hub shows up behind the name entry.
- Long names scroll and long menus get a scroll bar.
- Play Solo can set your relic counts, so you can turn on Platinum Time Trials there.
- Always Jumping keeps hopping while you drift.

Thanks to Boxic, Lolothesamurai, PanchoPew and Lockheart for letting me offer their tracks in the game, and to FrostedWombat for the Coco Team Racing import.

## New in alpha 3

- Use the alpha3 client with the alpha3 APWorld. Alpha2 rooms still connect to the alpha3 client.
- Your alpha2 YAML still works and keeps its values. The seven new traps are on at their default weights. `ctr_first` is now called `trophy_ctr_combined`, but the old name still works.
- A YAML's `requires` version can't be newer than the Archipelago you generate with. So a YAML made on 0.6.8 won't load in Play Solo (which runs 0.6.7) until you change that number.

### Fixed since alpha 2

- Big custom track libraries (100 tracks or more) froze the Custom Tracks screens, Play Solo and the start of custom track races for seconds at a time. Fixed, and connecting to a room with lots of custom tracks is way faster too. The game used to check every installed track to find one; now it only looks at the ones that can match.
- Every cup now shows its own name at the start. A Purple Gem Cup could say "Red Gem Cup" before.
- Pads could stay locked on "Key x2" after the Keys arrived, for example when a Key came in while you were in the hub. Only reloading the hub fixed it. Fixed now.
- An Aku Aku hint in a hub door corridor could smear the mask, and moving on to the next hub during or after a hint could crash the game. Both fixed.
- Bosses (and any AI racer) on N. Gin Labs could gain a lap on the low lane of the barrel ramp. That one's a bug from the original game. Fixed.
- Boss cups respect One-Lap Cup Races.
- Seeds with all 27 pads as cups (Crystal Challenges at 0) generate again. With no Trophy Race or CTR Challenge around, Itemsanity and Wumpa Income come from the cup races.
- With `purple_cup_boss_gauntlet` on, Purple is now the first Gem Cup a seed takes, then Red onward, so you don't need all five Gem Cups anymore.
- When Project Saphi is busy, downloads wait (up to two minutes, with a countdown and "Project Saphi is busy, waiting") instead of failing.
- Import a track twice under different names and it still shows up only once in Play Solo.
- Importing an alpha1 patch again replaces the old copy that still has its "slot" name. If you renamed that copy or a Play Solo room uses it, it stays, and the import review tells you which.
- This Seed always shows the seed you're connected to, also when it needs no custom tracks. The Library explains where the Project Saphi catalogue comes from and says when it's loading or failed. The Import help fits on screen now.
- Boss races on a custom track showed the retail track's AP boxes. Not anymore.
- Ancient Lake and North Pole both have a weapon crate at the map origin that you can't reach. New seeds don't put AP boxes on it anymore.

### New

- Seven new traps:
    - Always Jumping: you keep hopping.
    - No Drifting: no hop or power slide.
    - Rival Surge: AI racers get 50% faster (only in races with AI).
    - Mud Season: every surface is dirt. A held Ignore Dirt blocks it.
    - Limp Mode: half top speed.
    - Stuck Steering: one direction stops working for 7 seconds.
    - Wumpa Leak: you lose half your fruit, once.

    The lasting ones follow your Trap Duration, except Stuck Steering, which is always 7 seconds.

- Disguised traps: the new `trap_display` option makes trap locations look like progression (`as_progression`) or a mix of progression and filler (`mixed`) on item boxes, the pad glow and in the Wumpa Shop. Hints, the feed and other games still call them traps.
- Trap notices take one line in the feed now, which changes in place (ARMED, INCOMING, then the trap name) instead of three separate lines.
- Hub fast travel: pick TRAVEL in the hub pause menu, choose one of the five hubs and you land right in front of its save screen. Hubs you don't have the Keys for stay grey.
- When an item opens something, the feed tells you what: `Crash Cove OPEN`, `Papu's Pyramid STAGE 2 OPEN`, `Glacier Park DOOR OPEN`, `The Lost Ruins SHOP STOCK OPEN`, `Ripper Roo GARAGE OPEN`.
- Pads only glow green or blue-violet while at least one open check behind them is in logic. If only out-of-logic checks are left, you get an orange dot on the map and in the tracker and a plain light blue beam. That goes for item boxes, Wumpa, letters and podium rungs too.
- Slide Coliseum and Turbo Track can now be drawn as cup races, in every `cup_tracks` setting that draws races.
- Testers came up with nine more cup names, so the pool is up to 36. Because it's bigger, the same YAML and seed can draw different cup names than on alpha2.
- Missing a custom track? This Seed and the install check tell you where to get it: "Download from Project Saphi", or which xdelta patch to import, with its slot and its page on ctrcustomtracks.com where it's known. If a track is in two patches, both are named. Tracks that aren't in the built-in list keep the old message. If the live Saphi catalogue doesn't list a track but the built-in list does, "Install missing" on This Seed can still download it (shown as "Project Saphi (built-in list)"). The room's own file checks still decide what gets installed.
- The first box spots placed by testers in Box Author Mode are in, for DK Pass 1.0.0 and Ancient Lake 1.1.0. With `box_locations` on, the 15 AP boxes on those tracks sit on these spots instead of on the weapon crates. Other versions of those tracks, and rooms made before this release, keep the boxes on the crates. Ancient Lake spot 2 is up in the air, so for now it counts as needing a Boost when Progressive Boost is on.
- Every AP menu uses the same buttons now: Cross or Circle to confirm, Triangle or Start to go back, Square for the screen's extra action, L1 and R1 to turn pages. In Import, Select renames a track. In text entry, Start cancels and confirm saves. On Trap Weights, press Square twice to reset a row. Button hints show PlayStation symbols on PlayStation pads and A/B/X/Y on Xbox pads and the Steam Deck. You can turn that off in Options, Gameplay, Device-aware Button Labels.
- Play Solo opens imported and saved YAMLs in the full options screen with their own values, and generating doesn't touch the file. There's a new Trap Weights page with a row per trap, and Start Hints and Start Location Hints are checklists now.
- Importer: track names for 30th Anniversary Adventure, Lockbox Adventure and St. Patrick's Day Racing (from tester lists), and three Nightmare Fueled names now use the testers' spelling. You get a text cursor when you rename a track (Left and Right move it). Coco Team Racing gives you three tracks; one is Time Trial only because it has no AI paths. The CTR Glacier Lagoon and DustKeepers patches now give you their track for Time Trial. Tracks that can't be imported show up as not supported, with the reason, instead of just disappearing.
- New defaults: Pad Hints Wait For Spoiler and Pad Hints Progression Only are on (they only do something with Pad Approach Hints on). `crystal_arenas` now lists all seven arenas, so the three arcade arenas can show up too; list the four original ones if you want the old pool. If `required_entries` can't match an entry, the error tells you which one.
- Recorded AI laps, still experimental and off by default (Options, Authoring, Use Recorded AI Laps): put `.navlap` files in your `ap-navpaths` folder and up to three racers drive laps from different people, picked at random each race. The rest drive the track's own lines. No laps come with the release.

## New in alpha 2

Alpha 2 fixes a lot of what you found in alpha 1 and adds a few new things.

- **Use the alpha 2 client and the alpha 2 APWorld together.** Download both from the [alpha 2 release](https://github.com/dowlle/ctr-native-ap/releases/tag/v0.3.0-alpha2). Use a new folder or replace your alpha 1 folder; your 0.2.4 install and rooms stay as they are.
- **An alpha 1 room still connects** to the alpha 2 client, and an alpha 1 YAML still works. There are four new options.

### Fixed since alpha 1

- Opening the tracker while the hub save camera moved could start a race with the save menu still on screen. Pause and the tracker now wait until the camera has stopped.
- Wumpa you get outside a race, bought in the shop or sent by other players, is added right away, single fruit included, instead of waiting for the next race.
- Wumpa Wipeout removes all the fruit of the race, also above 10.
- A seed with Spoiler Items on and coloured boxes off starts again.
- Arcade, Time Trial, Versus and Battle play like the original game again: normal boosts, and no AP items, traps or checks.
- Loading another save profile no longer keeps a racer that's locked in the room.
- AP boxes on custom tracks no longer sink into the ground.
- Cups show the custom track's own name instead of "Roo's Tubes".
- Boss garages show the full rival name and a "<Boss>'s Challenge" heading.
- A boss cup now races the rival its garage names, and its banner reads "<Boss>'s Cup".
- Bosses on custom tracks pick a lane ahead of themselves, so the boss no longer stalls when it runs out of time.
- Shop item names stop before the price.
- Hit Character checks count a boss race as soon as you can enter it.
- Only one Cortex Vortex per seed: a downloaded copy is replaced by the one that comes with the game.
- Custom track downloads retry when Project Saphi rate limits them, and errors show the real reason.
- Play Solo names the track it can't publish and replaces a stale copy, instead of "could not publish the Play Solo descriptor".
- The window title shows the plain version.
- No more looping podium noise in the hub after a Trophy Race win.
- A 0.2.x YAML is refused with one readable message.

### New

- **Custom track music:** custom tracks play their own music, however you installed them. Imported tracks without their own music play the music of the track they replace.
- **Box Author Mode** is in the regular client, under Options, Authoring: place AP boxes on a track and export them yourself.
- **Play Solo options:** every YAML option is on the options screen, in groups. Lists like Crystal Arenas and the boss pools are checklists, and the screen tells you when a value won't generate. There's no password by default; you can set one.
- **Play Solo with big libraries:** track checks run in the background, so a large track library no longer freezes the menu.
- **Leaving a race pays:** Exit to map, Restart and a DeathLink loss bank the fruit you picked up, minus hits. Starting fruit never banks.
- **Wumpa Shop pacing:** expensive shelves come into logic later, by the Keys you've received: 100, 300, 600 and 900 Wumpa at 0 to 3 Keys, more at 4. The new option `wumpa_shop_logic_scale` (25 to 400%) scales those amounts.
- **Wumpa bundles are on by default:** some Wumpa filler becomes Small or Big Wumpa Bundles.
- **Hint filters:** `pad_hints_progression_only` and `shop_hints_progression_only` limit pad and shop hints to progression items, and `pad_hints_wait_for_spoiler` makes pad hints wait for Warp Pad Preview. All three are off by default.
- **Pad colours:** the pad beam, hub map and tracker use the same colours. An open pad has a green beam and a pad whose second stage is open a blue-violet one. A finished pad you can still race again for Wumpa keeps the light blue beam with its X.
- **Custom track boost rules:** Ancient Lake, Drive Thru Danger, Bowser Castle 1 and Neon Paradise no longer need USF to finish, and Lights Out needs the first boost.
- **Clearer YAML descriptions** for almost every option, and three options have new display names: Guaranteed Warp Pads (`required_entries`), Pads With Two Requirements (`two_stage_density`) and Papu's Pyramid Mask Helper (`tizi_helper`).

## What's new

- One generator for every seed, and one flat YAML with 99 options.
- A YAML that sets nothing gets the original game's shape: 18 tracks, 5 Gem Cups, 4 Crystal Challenges and the five boss races, shuffled.
- Custom tracks: import from a patch, Custom Arcade and Time Trial pages, a Track Library, and up to 132 tracks in a seed.
- Cortex Vortex is a full track, with its own music.
- Play Solo: make and play a seed from the title screen, no server needed.
- New checks: Crystalsanity, the arcade arenas, cup sweeps, lap checks, Relic Race Perfect on custom tracks.
- The Wumpa Shop and a Wumpa goal.
- Random boss tracks, racers and weapons, boss cups, the Purple Gem Cup gauntlet and a chaos Final Challenge.
- New traps and filler, Spoiler Items, and traps you can't dodge anymore.
- A `weapon_hit` DeathLink mode.
- An in-game updater, button remapping and starting pads from the tracker.

## Before you update

- **Finish 0.2.x rooms on v0.2.4.** The 0.3.0 client refuses a room made with 0.2.x and says "This room was made with v0.2.x. Play it on the v0.2.4 client." The host keeps the 0.2.4 APWorld for that room, for the server and for Universal Tracker. v0.2.4 stays on the download page.
- **Update by hand this time.** v0.2.4 has no in-game updater. Download 0.3.0 and the matching `ctr.apworld` from the same release, and follow "Updating from 0.2.x" in SETUP.md. Back up your old folder, settings and saves included, and keep it until the new one connects.
- **Make a new YAML.** Build it in the YAML Builder with 0.3.0 selected. An old YAML still loads: removed option names are skipped, but three old values are refused and a lot of defaults changed.
- **Bigger downloads.** Play Solo brings its own Python and Archipelago, so the Windows ZIP is about 14 MB bigger and the Linux tarball about 22 MB.
- **A few things work differently:**
  - Turbo Grant gives you a Turbo at the start of every race now, not once.
  - Editable stats are picked as rank values (VERY LOW to VERY HIGH), so an old setting can land on a nearby rank.
  - With vanilla requirements, the second race on a track pad asks for that hub's Keys, like the original game, and Turbo Track asks for one Gem of each colour.
  - Arcade, Time Trial, Versus and Battle always use the original kart stats, even while you're connected to a room. Your seed's stats are for Adventure.

## One generator and the new YAML

Every seed now comes from one generator. If your YAML doesn't set any content, you get the original game's shape: the 18 race tracks, 5 Gem Cups, 4 Crystal Challenges and the five boss races, on the original 27 warp pads and five garages, shuffled. The first five cups are the original Gem Cups with their Gems. Cup races are drawn, four different tracks per cup. Slide Coliseum and Turbo Track offer all three races now.

The YAML is one flat list of 99 options in twelve groups: Tracks, Cups and Arenas, Bosses, Goal, Pads and Requirements, Checks, Wumpa Shop, Items and Traps, Characters and Stats, Boost, DeathLink and Display. Each thing is set in one place, and the Builder explains every option. Some highlights:

- `pad_placement`: `vanilla`, `shuffle_within_kind` (tracks on track pads, cups on cup pads, arenas on arena pads) or `shuffle`. Vanilla requirements work with all three.
- `retail_tracks`, `cup_count`, `cup_tracks` and `crystal_challenge_count` decide what's in the seed.
- `track_modes` sets which races each track offers, and `race_mode_order` the order they open in.
- With random requirements, the boss garages draw their own requirement too. `garage_requirement_level` sets how big it gets.
- `requirement_weights` is the one table for what pads ask for, and `two_stage_density` decides how many pads get a second requirement. A pad's later races open only after you've won its first race; the pad text says which race to win first.
- `item_pool` is the one place for item counts, relics included.
- `shuffle_keys: off`, `shuffle_gems: off` and `oxide_1_optional: filler` keep those items on their own checks.
- `plando_items` and `item_links` work as you'd expect.

Generation got sturdier too. The generator plans the whole opening and draws again when a plan doesn't fit, and the default YAML starts with more open checks: about 15 instead of 11 in our tests, and 16 instead of 6 with vanilla requirements.

## Custom tracks

Custom tracks are tracks made by the community, like the ones on Project Saphi. In 0.3.0 they're part of the game, in a seed and outside one.

- **Import from a patch.** Many tracks come as a patch for your own disc. Go to Options > Custom Content and press Select > Import track files, put the patch in `assets/tracks/import/`, or just drop the `.xdelta` or `.vcdiff` file on the game window. The game builds the track from your own NTSC-U disc. Race tracks only for now.
- **Current Seed.** Options > Custom Content opens on a Current Seed tab that lists every track your room needs, Ready or Missing. "Install missing content" gets them in one go. It can download any track that's registered and on Project Saphi. The game reads the track registry online, so new tracks don't need a new client, and it keeps a copy for when you're offline. The game only installs files that match what the room expects.
- **Custom Arcade and Time Trial.** In Arcade and Time Trial, Left and Right flip through pages of your custom tracks after the original ones. R2 searches, L2 rescans. It works without a room.
- **Track Library.** A new page in Options shows the tracks you have installed.
- **One track store.** Every track you install shows up in Play Solo, whether it came from the Track Manager's Project Saphi downloads, Current Seed, the patch importer or a package you put in by hand. Tracks that only work in Time Trial are listed, but can't go on Adventure pads. A seed uses one revision of a track.
- **Up to 132 tracks in a seed.** `custom_tracks` is a list of track packages. They go into the same pool as the original tracks: on pads, as cup legs (`cup_custom_legs` sets how many per cup) and as boss tracks. `required_entries` makes sure a track gets its own pad.
- **Everything works on them:** Trophy Race, CTR Challenge with letters, Relic Race with the track's own times, Relic Race Perfect, podium checks, item boxes (one for each weapon crate the track's package states, up to 15), Reach 10 Wumpa, Hit Character, and lap checks. Tracks with measured Wumpa count toward the Wumpa Shop and goal.
- **Proper names.** A registered track's checks use its name, like `Baby T Park: Trophy Race`. Two tracks with the same name get `(Custom)` or the author added.
- **Cortex Vortex** is a full track now. `cortex_vortex_track` is `off`, `in_pool` (it may get a pad or a cup leg) or `own_pad` (it always gets one). It plays its own music by Lockheart instead of Oxide Station's.
- **For track makers:** the Custom Content page writes the complete 0.3.0 descriptor, with checkpoints and AI paths (a track needs both to host a boss race), weapon crates, super turbo pads, and Relic Race times you can set on the page. A track only claims Arcade with 8 spawn points.
- In two-player Adventure, a custom track race runs as one player for player 1.

## Play Solo

Pick PLAY SOLO on the title screen to make and play a one-player seed without setting up a server.

- Start from a preset (**Quick**, **Standard** or **Full Adventure**), import a YAML, or import a one-player room. You can also drop a YAML into the `solo/inbox` folder. The YAML Builder has the same three presets.
- A preset opens a short options screen. If you have custom tracks installed, a Custom Tracks page lets you set each one to not used, in the pool, or its own pad. Imported tracks show up there straight away; a track without a lap count gets a laps picker.
- The game runs a private Archipelago server on your own computer. Nothing goes over the internet, and it works offline.
- To do that, the game starts its own copy of Python in the background (it's in the `solo-runtime` folder, so you don't need Python installed). The server only listens on your own PC (127.0.0.1). If your antivirus asks about it, that's what it is.
- Your seeds are saved in the `solo` folder next to the game, with their progress. Back it up with your memory cards.
- DeathLink is off in solo, imported YAMLs and rooms too.
- You can't paste a YAML from the clipboard, or change an imported YAML's options in game, yet.

## New checks and options

All of these are off by default unless it says otherwise.

- **Crystalsanity** (`crystalsanity`): every crystal in a Crystal Challenge is a check.
- **Arcade arenas:** Parking Lot, The North Bowl and Lab Basement can be Crystal Challenges. List them in `crystal_arenas`. Their timers are 1:05, 1:30 and 0:50.
- **No arenas:** `crystal_challenge_count: 0` takes the arenas out completely, pads and checks. Purple CTR Tokens stay in the item pool.
- **Cup sweeps** (`cup_sweep_checks`): a check for winning all four races of one cup run.
- **Lap checks** (`lap_completion_checks`): a check for finishing the first lap on each track you race, boss races included.
- **Relic Race Perfect** works on Cortex Vortex and custom tracks too.
- **Podium checks from cups:** podium checks now also count in Gem Cup legs on a track. `cup_only_podium_rungs` gives podium checks to tracks you only race in cups.
- **Reach 10 Wumpa** (`per_track`) can be earned in cup legs and boss races, and tracks raced only in cups or boss races get one too.
- **Wumpa Shop** (`wumpa_shop_slots`, on by default with 10 slots per hub): open WUMPA SHOP in a hub's save menu and spend the fruit you've collected on checks. `wumpa_shop_prices` scales the prices, `wumpa_shop_progression: excluded` keeps progression out of the shop, and `wumpa_shop_hints` (on) hints a page's items when you open it. WUMPA SHOP is the first row of the save menu, and the hub and shop show your total as COLLECTED. A slot's price doesn't tell you whether it holds progression.
- **Wumpa goal** (`goal_wumpa`): collect this much fruit as part of your goal.
- **Bosses:**
  - `boss_track_shuffle`: each garage races its boss on a drawn track, custom tracks and Cortex Vortex included. `boss_track_pool` limits the tracks.
  - `boss_opponent_shuffle`: each garage gets a drawn boss racer. `boss_character_pool` limits who; list N. Oxide to let him be a garage boss.
  - `boss_kit_shuffle`: drawn weapon sets for the bosses, with `boss_attack_assignment`, `boss_attack_intensity`, `boss_loss_easing` and `boss_weapon_pool`. `oxide_attack_profile` and `oxide_weapon_pool` do the same for N. Oxide.
  - `boss_cups`: up to four garages hold a four-race boss cup instead of one race.
  - `purple_cup_boss_gauntlet`: the Purple Gem Cup races the four garage bosses' weapons in order. Needs `boss_kit_shuffle`.
  - The garage panel and the tracker show the track, the rival and the kit.
- **Guest racers:** with random bosses, the drawn racer and the garage's original boss swap places in the race field until you beat the garage.
- **Chaos final:** `oxide_final_track: vanilla_chaos` or `vortex_chaos` races the Final Challenge on Oxide Station or Cortex Vortex against five armed rivals.
- **CTR-first adventure** (`adventure_structure: ctr_first`): the CTR Challenge replaces the Trophy Race. First place pays the Trophy Race check; first place with all the letters also pays the CTR Token.
- **Race type menu:** a track pad lets you pick which race to run. `race_type_selector` sets when the menu opens (`always` or `productive`), and the Race Type Menu row in Options can override it.
- **Your own pad rules** (`warp_pad_rules`): set the first requirement of any pad yourself, for example a free Crash Cove. The pad shows the rule and how many you have.
- **Spoiler Items** (`spoiler_items`): pad previews and box colours stay hidden until you receive Warp Pad Preview and AP Box Colours.
- **Pad Approach Hints** (`pad_approach_hints`, off by default): driving up to an open pad hints its unchecked checks that are in logic, each location once. Hints cannot be undone and the whole room sees them.
- **Item and location groups** for hint commands: per-character stats (like `Crash Bandicoot Stats`), every registered track and arena, race modes, relic tiers (like `Relic Race Sapphire`), podium checks, bosses, item boxes and Hit Characters.

## Items and traps

- **Clocked Out** (new trap): the clock power-up hits you for about 8 seconds.
- **Reverse Camera** (new trap): you see the rear view, steering stays normal.
- **Reserve Top-Up** (new filler, on by default): tops up about 25% of your boost reserve during a race.
- **Traps you can't dodge:** Nitro Drop and Red Potion hit your kart directly instead of spawning ahead of you. Item Reroll and Forced Use go through even if you fire during the warning, and if your slot is empty they wait for your next item.
- **Turbo Grant** gives you a Turbo at the start of every race once you have it, and a restart gives you a new one. With Itemsanity on it still waits for the Turbo item.
- **`start_inventory_from_pool`** works for CTR now.

## DeathLink

- New mode **`weapon_hit`**: a death you receive spins you out like a weapon hit. A shield, mask or invincibility still blocks it, and you still get the popup.
- **`any_hit` is gone.** A YAML with it is refused; use `weapon_hit` or `mask_reset`.
- When a newer death replaces one that was waiting, the old one shows a DEATHLINK IGNORED popup instead of vanishing.
- A big pile of deaths at once shows one summary popup.
- Relic Races have stakes while a relic check is open and in logic.
- DeathLink is always off in Play Solo.

## Quality of life

- **In-game updater.** From 0.3.0 on, the game checks for new stable releases (alphas aren't offered) and offers them on the main menu. It checks the signature before it changes anything, keeps your settings, saves, tracks and solo seeds, and keeps the old files until the new version starts. You can turn it off in Options > Archipelago. It won't update from an exFAT SD card on the Steam Deck; update by hand there.
- **Controls page.** Options > Controls lets you pick a device per player, remap every button and stick, set the stick deadzone, and remap the AP shortcut keys. Ported from CTR Native Expanded.
- **Start pads from the tracker.** Pick a pad or garage in the in-game tracker and start it from there (`tracker_pad_launch`, on by default).
- **The tracker names what a locked race needs,** like `2 RED GEMS`.
- **Rank selector.** With Progressive Boost or Progressive Stats, press SQUARE in the hub character picker to drive a lower rank than you've unlocked. It's saved per seed.
- **Item box numbers.** Each AP item box shows its number above it, so you know which one is Item Box 12. Turn it off with the Item Box Numbers row in Options.
- **Finished pads** can be raced again.

## Fixes

- **SlotLock:** generation no longer fails when SlotLock or a similar world wraps a CTR rule. That slot's race-loss DeathLink just sends on every loss. Reported on Discord.
- **Vanilla requirements and Keys:** the second race on a track pad now asks for the hub's Keys. Thanks BEXUS99 for the report (#499).
- **Stat bar:** the character picker shows all five Progressive ranks, so 3 and 4 don't both look full. Thanks DragRedSim for the report (#466).
- **Boss map star:** with a Bosses goal, a boss someone else collected keeps its star on the hub map until you beat it yourself.
- **Busy races:** effects, crates and explosions have four times more room, and if they still run out, the game skips the effect instead of crashing.
- **Warp Orb in Mirror Mode:** it keeps its model now, not just the lightning.
- **Hit Character:** backing out of the Hit chooser no longer warps you again.
- **Universal Tracker:** it no longer drops items found on custom track checks.
- **Item boxes:** every custom track whose package states weapon crates gets AP item boxes now, one per crate, at most 15. Before, only registered tracks got them. If a track's boxes don't match between the seed and the client, that track's boxes switch off instead of sending the wrong checks.
- **Wumpa Shop prices:** a slot's price no longer depends on what's in it, so the cheap slots don't give away progression.
- **Wumpa fruit:** Adventure races count all your fruit past 10 and bank it when you finish. Exit to map, Restart and a DeathLink loss bank the fruit you picked up, minus hits. A first pad race you've won stays open for farming Wumpa while the later races are still locked.
- **Failed seeds:** most of the seeds that used to fail to generate now generate.

## Known issues

- **Rooms from 0.2.x** don't load on 0.3.0. Play them on v0.2.4.
- **Rare failed seed:** with some unusual YAMLs (lots of cups and arenas, Itemsanity, many traps) a seed can still fail to generate. Generating again fixes it. If it happens, send me the YAML.
- **Old YAMLs:** Archipelago prints one warning line per removed option name. The seed still generates.
- **Menus:** some menus are hard to read, especially Options and Custom Tracks, where text runs over the logo.
- **Short freezes** can happen in some races. If you get one, tell me the track.
- The screen froze once during a custom track race when a release sent a ton of items at once. I'm still looking into it.
- Cortex Vortex can still play Oxide Station's music.
- The Project Saphi catalogue might not show up for some people. If the Library says it failed, send me your `ctr-ap.log`.
- Space Labs 1.2.4 and Matsuri 1.1.0 can't be installed yet.
- Lots of Saphi tracks are Time Trial only, so they can't be used in a seed yet.
- The tracker's CHECKS page gives race and cup rewards their own rows. AP boxes, letters, crystals and shop slots still show as counts.
- There's no way yet to rename or remove an imported track from inside the game. Use the custom track manager, or delete its folder.
- **Wumpa Shop prices** are a first guess and will get tuned once there's more play data.
- **Random bosses:** the boss's voice lines may be silent when a different racer takes the garage, and the scene after the race shows the garage's original boss.
- **Custom tracks:** the importer takes race tracks only, no arenas and no LZMA patches. In two-player Adventure a custom track race runs as one player.
- **Play Solo:** no clipboard paste, and an imported YAML's options can't be changed in game.
- **Updater:** fails safe on an exFAT SD card on the Steam Deck, so update by hand there.
- **Room links** from the room page still work on Windows only.
- **Reconnecting:** a big pile of received items can stall the game for a while (#147).
- **Podium:** some characters can be invisible on the podium after a race. It's only cosmetic (#282).

## Verifying your download

`manifest.json` lists the SHA-256 of both client archives, and `manifest.json.minisig` is its signature with the release key (key ID 46F129D8BEF2D633, public key `ctr-release-minisign.pub` in the repository).

To check it with minisign, put `manifest.json` and `manifest.json.minisig` in the same folder and run:

`minisign -Vm manifest.json -P RWQz1vK+2CnxRlzUFiAM8FlyI706TxjELuc+8d4N9uh06nS1zAKGuD6x`

It should say the signature is verified. Then compare the SHA-256 of your client archive with its line in `manifest.json`. With Python 3 and minisign you can also download every asset into one folder and run `python3 tools/verify-release.py <folder> --version v0.3.0` from the source at the v0.3.0 tag. The in-game updater does the same check by itself from now on.

## Thanks

Thanks to MarioSpore for the box number, pad rules, item and location groups, `weapon_hit`, trap and Turbo Grant ideas, Dex for the arena and Spoiler Items ideas, BEXUS99 for the filler and Clocked Out ideas and the vanilla Keys report, and DragRedSim for the stat bar report. Thanks to thecodingbob for the Controls page from CTR Native Expanded, Lockheart for Cortex Vortex and its music, LRG2Pancho and every track maker on Project Saphi, and everyone on Discord who tested, reported the SlotLock crash and sent ideas.

## Found a problem?

Open a GitHub issue with your platform, client version, seed or YAML, what happened, and the support bundle. Run `support-bundle.bat` on Windows or `support-bundle.sh` on Linux, and look through the bundle before you attach it. It doesn't upload anything by itself.

Questions are welcome in the Crash Team Racing channel on the Archipelago Discord. The GitHub release has the downloads, checksums, the signed manifest and debug files.
