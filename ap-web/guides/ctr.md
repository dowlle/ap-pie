## Crash Team Racing, the Archipelago way

[CTR Archipelago](/ctr) turns the 1999 PlayStation classic into a native PC randomizer that connects to Archipelago multiworlds on its own, so you do not need an emulator, ROM patching, or a separate client. Warp pads ask for new requirements every seed, and trophies, keys, gems, and relics become items that can come from any world in your multiworld.

New to Archipelago itself? Read [Getting started with Archipelago](/guides/getting-started) first. A **check** is an action that awards an **item**, such as winning a race; the item may go to any player in the multiworld. This page gets the game itself running. For plain CTR without the randomizer, see [Play Crash Team Racing on PC](/ctr/play-on-pc).

## Choose your next step

Use the CTR version your host specifies.

**0.2.4 (stable).** [Download 0.2.4](/ctr/download) · [0.2.4 YAML Builder](/yaml-builder/ctr?version=0.2.4) · [0.2.4 release notes](/ctr/releases/0-2-4)

**0.3.0 beta 1 (test build for new rooms).** [Download beta 1 on GitHub](https://github.com/dowlle/ctr-native-ap/releases/tag/v0.3.0-beta1) · [Beta 1 YAML Builder](/yaml-builder/ctr?version=0.3.0-beta1) · [Beta 1 release notes](/ctr/releases/0-3-0)

- **Your room is already generated:** you only need the matching client, your disc image and the connection details from the host.
- **Your host is collecting players:** use the matching YAML Builder above to make a file with your player name and settings. Send it to your host before generation.
- **You are generating or hosting:** get the client and `ctr.apworld` from the same release and collect YAMLs made for it. Get the [stable APWorld](/ctr/download/apworld) or find `ctr.apworld` in the [beta 1 release assets](https://github.com/dowlle/ctr-native-ap/releases/tag/v0.3.0-beta1). The [hosting guide](/guides/hosting-a-multiworld) walks through installing the APWorld, generating and running the room.
- **You are already playing:** [How CTR Archipelago works](/ctr/reference) explains [warp-pad requirements](/ctr/reference/warp-pads), [progression and kart upgrades](/ctr/reference/progression) and where to find every [AP box](/ctr/reference/ap-boxes).

**Trying the beta?** Keep your existing install and back up its settings and saves. Extract beta 1 into a separate folder. Keep using the client that matches any room you already play in.

## What you need

Prefer video? [Watch Appie's CTR setup walkthrough](https://youtu.be/9x63P6JP93E). It predates 0.2.0, so use the current downloads and written instructions alongside it. If you are organizing the multiworld, the [hosting video](https://youtu.be/CpRbyRodayM) and [written hosting guide](/guides/hosting-a-multiworld) cover generation and running the server.

Download the client archive for your version and platform. On **Windows**, extract the `.zip`. On **Linux and Steam Deck**, extract the `.tar.gz`. Keep the extracted files together in their own folder.

> **Bring your own disc.** No game data is included. You need a disc image of your own North American (NTSC-U) Crash Team Racing disc, usually a `.bin` file. A `.cue` plus `.bin`, a single `.bin`, or a `.chd` all work. The European and Japanese releases are detected and refused, so it really has to be the North American disc.
>
> If you only have the physical disc, dump it with any standard PlayStation disc-dumping tool first. The game wants a raw image (MODE2/2352, which is what most dumping tools produce by default), not a renamed `.iso`.

## Step 1: first launch

Run `ctr_native_ap.exe` (Windows) or `ctr_native_ap` (Linux) once. On a fresh start it creates an `assets` folder next to the executable and tells you what it is waiting for. <!-- VERIFY: confirm on-screen wording on the shipped build -->

## Step 2: drop in your disc image

Copy your raw `.bin` disc image into that `assets` folder. The filename does not matter: the game scans the `.bin` files and recognizes a valid North American disc automatically. Launch again and the game boots to the main menu.

The raw `.bin` setup needs no Python. For a `.chd`, use the bundled `extract_assets.py` with Python and `chdman`. Follow the extraction instructions for [0.2.4](https://github.com/dowlle/ctr-native-ap/blob/v0.2.4/SETUP.md#appendix-extracting-the-assets-most-people-should-skip-this) or [beta 1](https://github.com/dowlle/ctr-native-ap/blob/v0.3.0-beta1/SETUP.md#appendix-extracting-the-assets-most-people-should-skip-this).

## Step 3: connect to your room

### 0.3.0 beta 1

1. Open **Options > Connection**, choose an Adventure save on memory card 1, and select **Hosted room**.
2. Enter the room address in **Server** (for example `archipelago.gg:38281`) and your exact, case-sensitive player name in **AP player**. Enter the **Password** if your room has one.
3. Return to the title screen, open **Adventure**, and select that save to connect.

See the [beta 1 connection instructions](https://github.com/dowlle/ctr-native-ap/blob/v0.3.0-beta1/SETUP.md#step-3-connect-to-your-room) for more about saved connections. To test locally, choose **Play Solo** on the title screen and follow the [beta 1 solo instructions](https://github.com/dowlle/ctr-native-ap/blob/v0.3.0-beta1/SETUP.md#playing-solo-without-a-server).

### 0.2.4 stable

Open **Options > Connection** and enter the room address in **Server**, your exact player name in **Slot**, and the **Password** if there is one. Select **Connect**. Once the status line says **Connected**, return to the title screen and start Adventure. The client saves those settings for later launches.

## Playing on Linux and Steam Deck

On Steam Deck, add the game to Steam and launch it from Gaming Mode. Selecting a connection field opens the on-screen keyboard. See the Steam Input instructions for [0.2.4](https://github.com/dowlle/ctr-native-ap/blob/v0.2.4/SETUP.md#optional-controllers-and-steam-input) or [beta 1](https://github.com/dowlle/ctr-native-ap/blob/v0.3.0-beta1/SETUP.md#optional-controllers-and-steam-input).

**Steam Deck fullscreen:** if turning on Fullscreen causes heavy lag, leave it off and use the default windowed setting. This is a known issue tracked in [#260](https://github.com/dowlle/ctr-native-ap/issues/260).

## Your YAML

Skip this section if your room is already generated. A YAML is how you pick your own settings while the host is still collecting players for a new game.

Open the **[0.2.4 YAML Builder](/yaml-builder/ctr?version=0.2.4)** or the **[beta 1 YAML Builder](/yaml-builder/ctr?version=0.3.0-beta1)** to match the host's version. Set your name, pick your goal, and adjust any other options you want to change. Review the result, download it, and send it to your host.

If you prefer editing by hand, get the [0.2.4 YAML template](/ctr/download/template) or the YAML template from the [beta 1 release assets](https://github.com/dowlle/ctr-native-ap/releases/tag/v0.3.0-beta1). [Setting up your YAML](/guides/setting-up-your-yaml) explains the file format. Use the option help in your version's Builder for the available settings.

## When something goes wrong

The game tells you what is missing and why. See troubleshooting for [0.2.4](https://github.com/dowlle/ctr-native-ap/blob/v0.2.4/SETUP.md#troubleshooting) or [beta 1](https://github.com/dowlle/ctr-native-ap/blob/v0.3.0-beta1/SETUP.md#troubleshooting). For crashes or a seed that looks impossible, run `support-bundle.bat` (Windows) or `support-bundle.sh` (Linux) next to the executable and attach the archive it makes to a [GitHub issue](https://github.com/dowlle/ctr-native-ap/issues/new/choose), or bring it to the [Crash Team Racing channel](https://discord.com/channels/731205301247803413/1222304293751750777) on the Archipelago Discord. It contains your logs with the password stripped out, and no game data.

## Come say hi

For questions, feedback, or showing off a seed, join the [Archipelago Discord](https://discord.gg/8Z65BR2) and find the [Crash Team Racing channel](https://discord.com/channels/731205301247803413/1222304293751750777).
