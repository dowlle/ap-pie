"""FEAT-40: server-rendered CTR Archipelago section.

Same pattern as api/guides.py: these routes are NOT part of the React SPA.
They render full HTML on the server so search engines and AI answer systems
get complete content, a real <title>, meta description, canonical URL, and
Open Graph tags without executing any JavaScript. The blueprint is registered
before the SPA catch-all in app.py, so these paths win over the client-side
router.

The download routes exist so that tutorials, video descriptions, and Discord
pins can link a stable URL (/ctr/download/windows) that never goes stale:
the redirect target moves to the new artifact when a release ships, the
public URL does not.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import markdown
from flask import Blueprint, abort, jsonify, redirect, render_template, request, session

import analytics
import config
import seo
from api import project_pages, sections
from ctr_track_registry import MODE_LABELS, SOURCE_LABELS, registry_cache

_TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
_REFERENCE_DIR = Path(__file__).resolve().parent.parent / "guides" / "ctr-reference"

bp = Blueprint("ctr", __name__, template_folder=str(_TEMPLATES_DIR))


_RELEASE_BASE = "https://github.com/dowlle/ctr-native-ap/releases/download"

# The stable channel. Updating this dict is a manual step on the CTR release
# checklist: bump version/released and point the asset URLs at the new GitHub
# Release. The visible page version and the redirect targets both read from
# here so they cannot drift apart.
def release_assets(version: str) -> dict:
    """GitHub asset URLs of a release. The names have been the same since
    0.1.5: a versioned client archive per platform plus the APWorld and the
    template YAML."""
    tag = f"{_RELEASE_BASE}/v{version}"
    return {
        "windows": f"{tag}/ctr-archipelago-v{version}-windows-x86.zip",
        "linux": f"{tag}/ctr-archipelago-v{version}-linux-x86.tar.gz",
        "apworld": f"{tag}/ctr.apworld",
        "template": f"{tag}/Crash.Team.Racing.yaml",
    }


STABLE: dict = {
    "version": "0.2.4",
    "released": "2026-10-13",
    "downloads": release_assets("0.2.4"),
}

# Stable releases that stay downloadable from /ctr/download after a newer one
# replaces them, newest first. Whatever STABLE is not shows under "Older
# versions", with version-pinned aliases at /ctr/download/<version>/<asset>.
# Add the outgoing version here when STABLE moves on.
KEPT_VERSIONS: list[str] = ["0.2.4", "0.2.3", "0.2.2", "0.2.1", "0.2.0"]


def older_versions() -> list[str]:
    return [version for version in KEPT_VERSIONS if version != STABLE["version"]]

# The testing channel. None hides the testing card on /ctr/download. When a
# pre-release tag exists on GitHub, set this to e.g.
#   {"version": "0.2.0-pre1", "url": "https://github.com/dowlle/ctr-native-ap/releases/tag/v0.2.0-pre1"}
# and the card renders with the client/seed compatibility warning. Testing
# builds deliberately get no stable redirect aliases: stable URLs are for
# tutorials, and tutorials only ever reference the stable channel.
PRERELEASE: dict | None = None

# Bump when page content materially changes; feeds the sitemap lastmod.
PAGES_UPDATED = "2026-12-02"

REFERENCE_PAGES: list[dict] = [
    {
        "slug": "warp-pads",
        "title": "Warp pads and requirements",
        "short_title": "Warp pads",
        "blurb": "How to read a pad, why routes change, and what happens when a requirement is met.",
        "description": "Learn how randomized warp-pad requirements work in CTR Archipelago and how to read the icons shown above each pad.",
        "file": "warp-pads.md",
        "published": "2026-08-20",
        "updated": "2026-09-25",
        "verified_against": "0.2.0",
        "status_label": "Current stable",
    },
    {
        "slug": "progression",
        "title": "Progression and kart upgrades",
        "short_title": "Progression",
        "blurb": "What arrives as an item, what opens the Adventure hubs, and how Progressive Stats work.",
        "description": "Understand item progression, kart upgrades, Progressive Boost and Progressive Stats in CTR Archipelago.",
        "file": "progression.md",
        "published": "2026-08-20",
        "updated": "2026-09-25",
        "verified_against": "0.2.0",
        "status_label": "Current stable",
    },
    {
        "slug": "randomized-content",
        "title": "What can be randomized?",
        "short_title": "Randomized content",
        "blurb": "Choose which rewards, racers, kart upgrades, traps and goals appear in your world.",
        "description": "See which parts of Crash Team Racing can change in a CTR Archipelago world, from warp pads and locations to kart capabilities.",
        "file": "randomized-content.md",
        "published": "2026-08-20",
        "updated": "2026-09-11",
        "verified_against": "0.2.0",
        "status_label": "Current stable",
    },
]

_REFERENCE_BY_SLUG = {page["slug"]: page for page in REFERENCE_PAGES}

# Release notes, newest first. They moved from /ctr/reference/<slug> to
# /ctr/releases/<slug> on 2026-09-25; RELEASE_REDIRECTS keeps the old URLs
# answering with a permanent redirect so links and search results carry over.
RELEASE_PAGES: list[dict] = [
    {
        "slug": "0-3-0",
        "title": "What changed from 0.2.4 to 0.3.0 beta 1?",
        "page_title": "CTR Archipelago 0.3.0 beta 1 test build notes since 0.2.4",
        "short_title": "0.3.0 beta 1 notes",
        "blurb": "Changes since 0.2.4 include one generator, custom tracks, Play Solo and the Wumpa Shop.",
        "description": "Player-facing changes from CTR Archipelago 0.2.4 to the 0.3.0 beta 1 test build. 0.2.4 remains the current stable release.",
        "file": "0-3-0-release-notes.md",
        "published": "2026-11-04",
        "updated": "2026-12-02",
        "verified_against": "0.3.0-beta1",
        "status_label": "Beta 1 test build notes",
        "github_release": "https://github.com/dowlle/ctr-native-ap/releases/tag/v0.3.0-beta1",
    },
    {
        "slug": "0-2-4",
        "title": "What changed in 0.2.4?",
        "page_title": "CTR Archipelago 0.2.4 release notes",
        "short_title": "0.2.4 release notes",
        "blurb": "Faster generation for big rooms, fewer refused YAMLs, race-loss DeathLink only when the race counts, and fixes for the trial pad spin, boss goals after a Collect and itemsanity pads.",
        "description": "Everything new in CTR Archipelago 0.2.4: much faster generation in large rooms, fewer YAMLs refused at generation, race-loss DeathLink that only sends while the race's win is open and in logic, the Slide Coliseum and Turbo Track pad fix after a Collect, boss goals that count only your own wins, itemsanity pads that stay raceable, and the BIN prompt and Demo Camera fixes.",
        "file": "0-2-4-release-notes.md",
        "published": "2026-10-13",
        "updated": "2026-10-13",
        "verified_against": "0.2.4",
        "status_label": "Full release notes",
    },
    {
        "slug": "0-2-3",
        "title": "What changed in 0.2.3?",
        "page_title": "CTR Archipelago 0.2.3 release notes",
        "short_title": "0.2.3 release notes",
        "blurb": "DeathLink rework and crash fix, a DeathLink Send option, relic race pad fix, hub frame rate and warp pad glow for every open location.",
        "description": "Everything new in CTR Archipelago 0.2.3: DeathLink that is never queued, a popup for every death, choose what sends a death, the DeathLink race loss crash fix, the Relic Race Perfect pad fix, better hub frame rate and warp pads that show every open location.",
        "file": "0-2-3-release-notes.md",
        "published": "2026-09-30",
        "updated": "2026-09-30",
        "verified_against": "0.2.3",
        "status_label": "Full release notes",
    },
    {
        "slug": "0-2-2",
        "title": "What changed in 0.2.2?",
        "page_title": "CTR Archipelago 0.2.2 release notes",
        "short_title": "0.2.2 release notes",
        "blurb": "Everything new since 0.2.1: Remove Playable Oxide, Relic Race Perfect checks, DeathLink race loss, Skip Cutscenes, Discord Status and the freeze fix.",
        "description": "Everything new in CTR Archipelago 0.2.2: new YAML options, Held 1st logic, Skip Cutscenes, Discord Status, fewer freezes, the Steam Deck fullscreen fix, trap and cutscene fixes and signed downloads.",
        "file": "0-2-2-release-notes.md",
        "published": "2026-09-28",
        "updated": "2026-09-28",
        "verified_against": "0.2.2",
        "status_label": "Full release notes",
        "og_image": "/img/ctr/ctr-0-2-2-title-og.jpg",
        "og_image_width": 1200,
        "og_image_height": 630,
        "og_image_alt": "The CTR Archipelago 0.2.2 title screen, with the Archipelago colours on the ring behind Crash",
    },
    {
        "slug": "0-2-1",
        "title": "What changed in 0.2.1?",
        "page_title": "CTR Archipelago 0.2.1 release notes",
        "short_title": "0.2.1 release notes",
        "blurb": "Everything new since 0.2.0: Hit Character, Slide Coliseum and Turbo Track races, Cortex Vortex, the Adventure tracker and room links.",
        "description": "Everything new in CTR Archipelago 0.2.1: Hit Character checks, trial track races, Cortex Vortex, the in-game Adventure tracker, room links on Windows, item box colours and logic fixes.",
        "file": "0-2-1-release-notes.md",
        "published": "2026-09-25",
        "updated": "2026-09-25",
        "verified_against": "0.2.1",
        "status_label": "Full release notes",
        "og_image": "/img/ctr/cortex-vortex-hero-og.jpg",
        "og_image_width": 1200,
        "og_image_height": 630,
        "og_image_alt": "Racing on Cortex Vortex in CTR Archipelago 0.2.1",
    },
    {
        "slug": "0-2-0",
        "title": "What changed in 0.2.0?",
        "page_title": "CTR Archipelago 0.2.0 release notes",
        "short_title": "0.2.0 release notes",
        "blurb": "The complete player-facing changelog from 0.1.5 to stable 0.2.0, with setup, videos and known limitations.",
        "description": "Everything new in CTR Archipelago 0.2.0: checks, racers, kart progression, twenty traps, goals, experimental recorded AI and community testing.",
        "file": "0-2-0-release-notes.md",
        "published": "2026-08-25",
        "updated": "2026-09-25",
        "verified_against": "0.2.0",
        "status_label": "Full release notes",
    },
]
_RELEASE_BY_SLUG = {page["slug"]: page for page in RELEASE_PAGES}
RELEASE_REDIRECTS = {"0-2-0-release-notes": "/ctr/releases/0-2-0"}

# Stable releases for /ctr/releases, newest first. `notes` is the page on
# this site when one exists, otherwise the GitHub release. Summaries are the
# release titles from GitHub. Test builds have a separate entry above this list.
# `upcoming` marks a release whose notes are up before the GitHub release is
# published; drop it and bump STABLE when the release goes out.
_GITHUB_RELEASES = "https://github.com/dowlle/ctr-native-ap/releases"
TEST_BUILD: dict = {
    "version": "0.3.0 beta 1",
    "date": "2026-12-02",
    "notes": "/ctr/releases/0-3-0",
    "download": f"{_GITHUB_RELEASES}/tag/v0.3.0-beta1",
    "summary": "One generator and a flat YAML, custom tracks, Play Solo, Wumpa Shop, boss randomization, new checks and traps, in-game updater.",
}
RELEASE_HISTORY: list[dict] = [
    {"version": "0.2.4", "date": "2026-10-13", "notes": "/ctr/releases/0-2-4",
     "summary": "Faster generation, fewer refused YAMLs, race-loss DeathLink only when the race counts, trial pad, boss goal and itemsanity pad fixes."},
    {"version": "0.2.3", "date": "2026-09-30", "notes": "/ctr/releases/0-2-3",
     "summary": "DeathLink rework and crash fix, DeathLink Send option, relic pad fix, hub frame rate and pad glow for every open location."},
    {"version": "0.2.2", "date": "2026-09-28", "notes": "/ctr/releases/0-2-2",
     "summary": "Remove Playable Oxide, Relic Race Perfect checks, DeathLink race loss, Skip Cutscenes, Discord Status and the freeze fix."},
    {"version": "0.2.1", "date": "2026-09-25", "notes": "/ctr/releases/0-2-1",
     "summary": "Hit Character checks, trial track races, Cortex Vortex, the Adventure tracker and room links."},
    {"version": "0.2.0", "date": "2026-09-10", "notes": "/ctr/releases/0-2-0",
     "summary": "Stable release: new checks, racers, kart progression, twenty traps and more goals."},
    {"version": "0.1.5", "date": "2026-08-06", "notes": f"{_GITHUB_RELEASES}/tag/v0.1.5",
     "summary": "Other players' items show as the Archipelago logo on the warp pads."},
    {"version": "0.1.4", "date": "2026-07-23", "notes": f"{_GITHUB_RELEASES}/tag/v0.1.4",
     "summary": "The smoother-ride patch."},
    {"version": "0.1.3", "date": "2026-07-21", "notes": f"{_GITHUB_RELEASES}/tag/v0.1.3",
     "summary": "The correctness patch."},
    {"version": "0.1.2", "date": "2026-07-20", "notes": f"{_GITHUB_RELEASES}/tag/v0.1.2",
     "summary": "Position checks in logic, Universal Tracker, and the Steam Deck."},
    {"version": "0.1.1", "date": "2026-07-17", "notes": f"{_GITHUB_RELEASES}/tag/v0.1.1",
     "summary": "Fixes from the wild, DeathLink, one-lap cups."},
    {"version": "0.1.0", "date": "2026-07-15", "notes": f"{_GITHUB_RELEASES}/tag/v0.1.0",
     "summary": "First public release."},
]

# AP box location pictures. Generated by scripts/import_ctr_ap_boxes.py from
# the CTR editor render manifest; the pictures live under /img/ctr/ap-boxes/.
AP_BOXES_PUBLISHED = "2026-09-24"
AP_BOXES_UPDATED = "2026-09-24"
AP_BOX_TRACKS: list[dict] = json.loads(
    (_REFERENCE_DIR / "ap-boxes.json").read_text(encoding="utf-8")
)["tracks"]
_AP_BOX_TRACK_BY_SLUG = {track["slug"]: track for track in AP_BOX_TRACKS}
AP_BOX_MAP_CAPTION = (
    "Map seen from above. Select a number to jump to that box. Orange arrows show "
    "the driving direction; lighter road is higher up."
)
AP_BOX_TOTAL = sum(len(track["boxes"]) for track in AP_BOX_TRACKS)

TRACKS_PATH = "/ctr/tracks"
TRACKS_TITLE = "CTR custom tracks"
TRACKS_DESCRIPTION = "Find Crash Team Racing custom tracks by author, game mode, and source. See measured modes and where to find each version."

# Consumed by api/guides.py for /sitemap.xml and /llms.txt so the CTR section
# never goes stale in either surface separately.
CTR_PAGES: list[dict] = [
    {
        "path": "/ctr",
        "title": "CTR Archipelago",
        "blurb": "Crash Team Racing as a native Archipelago randomizer, no emulator involved.",
    },
    {
        "path": "/ctr/download",
        "title": "Download CTR Archipelago",
        "blurb": "Current stable CTR Archipelago downloads for Windows and Linux.",
    },
    {"path": TRACKS_PATH, "title": TRACKS_TITLE, "blurb": TRACKS_DESCRIPTION},
    {
        "path": "/ctr/reference",
        "title": "CTR Archipelago reference",
        "blurb": "How randomized warp pads, progression, kart upgrades, and other non-vanilla systems work.",
    },
    *[
        {
            "path": f"/ctr/reference/{page['slug']}",
            "title": page["title"],
            "blurb": page["blurb"],
        }
        for page in REFERENCE_PAGES
    ],
    {
        "path": "/ctr/releases",
        "title": "CTR Archipelago releases",
        "blurb": "CTR Archipelago test build notes and stable releases.",
    },
    *[
        {
            "path": f"/ctr/releases/{page['slug']}",
            "title": page["title"],
            "blurb": page["blurb"],
            "lastmod": page["updated"],
        }
        for page in RELEASE_PAGES
    ],
    {
        "path": "/ctr/reference/ap-boxes",
        "title": "CTR AP box locations",
        "blurb": "A picture of every AP item box on all 18 CTR tracks.",
        "lastmod": AP_BOXES_UPDATED,
    },
    *[
        {
            "path": f"/ctr/reference/ap-boxes/{track['slug']}",
            "title": f"{track['name']} AP box locations",
            "blurb": f"Pictures of all {len(track['boxes'])} AP item boxes on {track['name']}.",
            "lastmod": AP_BOXES_UPDATED,
        }
        for track in AP_BOX_TRACKS
    ],
]


def _canonical(path: str) -> str:
    return f"{config.PUBLIC_BASE_URL}{path}"


def _software_node() -> dict:
    return {
        "@type": "SoftwareApplication",
        "@id": f"{_canonical('/ctr')}#software",
        "name": "CTR Archipelago",
        "description": (
            "A native Crash Team Racing client and randomizer integration for "
            "Archipelago multiworld games."
        ),
        "url": _canonical("/ctr"),
        "applicationCategory": "GameApplication",
        "operatingSystem": ["Windows", "Linux", "SteamOS"],
        "softwareVersion": STABLE["version"],
        "datePublished": STABLE["released"],
        "image": _canonical("/img/ctr/og-ctr-title.jpg"),
        "downloadUrl": [
            _canonical("/ctr/download/windows"),
            _canonical("/ctr/download/linux"),
        ],
        "publisher": {"@id": seo.organization_id(config.PUBLIC_BASE_URL)},
        "isPartOf": {"@id": seo.website_id(config.PUBLIC_BASE_URL)},
    }


# Questions on /ctr. `a_html` is shown on the page; the FAQPage structured
# data uses the same answer with the tags removed, so the two cannot differ.
CTR_FAQ: list[dict] = [
    {"q": "Do I need an emulator?",
     "a_html": "No. CTR Archipelago is a native PC game built on the community decompilation of Crash Team Racing. It connects to your Archipelago room by itself, without an emulator, ROM patching or a separate client."},
    {"q": "Which disc do I need?",
     "a_html": "A disc image of your own North American (NTSC-U) Crash Team Racing disc: a <code>.bin</code>, a <code>.cue</code> with its <code>.bin</code>, or a <code>.chd</code>. The European and Japanese releases are refused, and no game data is included."},
    {"q": "Does it run on Linux and Steam Deck?",
     "a_html": "Yes. There is a Linux build next to the Windows one. On Steam Deck, add the game to Steam and start it from Gaming Mode; the on-screen keyboard opens when you select a connection field."},
    {"q": "Do players need to install the APWorld?",
     "a_html": "No. Only the person who generates the multiworld installs the APWorld. Players need the game client, their disc image and the room details. See the <a href=\"/ctr/setup\">setup guide</a>."},
    {"q": "Is it free?",
     "a_html": "Yes. CTR Archipelago is free and open source under the GPL-3.0 licence, on <a href=\"https://github.com/dowlle/ctr-native-ap\" rel=\"noopener noreferrer\">GitHub</a>. You need your own copy of the game."},
    {"q": "Can I play Crash Team Racing on PC without the randomizer?",
     "a_html": "Yes. <a href=\"/ctr/play-on-pc\">Play Crash Team Racing on PC</a> explains how to run the plain game natively."},
    {"q": "Something went wrong. Where do I get help?",
     "a_html": "Run <code>support-bundle.bat</code> (Windows) or <code>support-bundle.sh</code> (Linux) next to the game, then attach the archive to a <a href=\"https://github.com/dowlle/ctr-native-ap/issues/new/choose\" rel=\"noopener noreferrer\">GitHub issue</a> or bring it to the Crash Team Racing channel on the Archipelago Discord."},
]


def _faq_node(url: str) -> dict:
    return {
        "@type": "FAQPage",
        "@id": f"{url}#faq",
        "isPartOf": {"@id": f"{url}#page"},
        "inLanguage": "en",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", item["a_html"])},
            }
            for item in CTR_FAQ
        ],
    }


def _section(path: str, title: str, extra: list[tuple[str, str]] | None = None) -> dict:
    return sections.context("ctr", path, title, extra)


@bp.route("/ctr", strict_slashes=False)
def ctr_landing() -> str:
    analytics.record_event(
        "ctr_view",
        user_id=session.get("user_id"),
        props={"page": "landing", "from_path": analytics.entry_path(request)},
        req=request,
    )
    canonical_url = _canonical("/ctr")
    description = (
        "Play Crash Team Racing in an Archipelago multiworld. Race for progression, "
        "exchange items with other games, and skip the emulator."
    )
    page_node = seo.page(
        config.PUBLIC_BASE_URL,
        "WebPage",
        canonical_url,
        "Crash Team Racing Archipelago | Archipelago Pie",
        description,
    )
    page_node["mainEntity"] = {"@id": f"{canonical_url}#software"}
    nav = _section("/ctr", "CTR Archipelago")
    return render_template(
        "ctr/landing.html",
        **nav,
        faq=CTR_FAQ,
        latest_release=next(p for p in RELEASE_PAGES if p["verified_against"] == STABLE["version"]),
        test_build=TEST_BUILD,
        stable=STABLE,
        page_title="Crash Team Racing Archipelago | Archipelago Pie",
        meta_description=description,
        canonical_url=canonical_url,
        og_type="website",
        og_image=_canonical("/img/ctr/og-ctr-title.jpg"),
        site_url=_canonical("/"),
        structured_data=seo.graph(
            config.PUBLIC_BASE_URL,
            page_node,
            _software_node(),
            nav["breadcrumb_node"],
            _faq_node(canonical_url),
        ),
    )


@bp.route("/ctr/download", strict_slashes=False)
def ctr_download() -> str:
    analytics.record_event(
        "ctr_view",
        user_id=session.get("user_id"),
        props={"page": "download", "from_path": analytics.entry_path(request)},
        req=request,
    )
    canonical_url = _canonical("/ctr/download")
    description = (
        "Download the latest CTR Archipelago client for Windows, Linux, or Steam Deck, "
        "then follow the setup guide to join a multiworld."
    )
    page_node = seo.page(
        config.PUBLIC_BASE_URL,
        "WebPage",
        canonical_url,
        "Download CTR Archipelago | Archipelago Pie",
        description,
    )
    page_node["mainEntity"] = {"@id": f"{_canonical('/ctr')}#software"}
    nav = _section("/ctr/download", "Download")
    return render_template(
        "ctr/download.html",
        **nav,
        older_versions=[
            {
                "version": version,
                "notes": next(
                    (f"/ctr/releases/{p['slug']}" for p in RELEASE_PAGES if p["verified_against"] == version),
                    f"https://github.com/dowlle/ctr-native-ap/releases/tag/v{version}",
                ),
            }
            for version in older_versions()
        ],
        stable_notes=next(
            (f"/ctr/releases/{p['slug']}" for p in RELEASE_PAGES if p["verified_against"] == STABLE["version"]),
            "/ctr/releases",
        ),
        stable=STABLE,
        prerelease=PRERELEASE,
        page_title="Download CTR Archipelago | Archipelago Pie",
        meta_description=description,
        canonical_url=canonical_url,
        og_type="website",
        og_image=_canonical("/img/ctr/og-ctr-title.jpg"),
        site_url=_canonical("/"),
        structured_data=seo.graph(
            config.PUBLIC_BASE_URL,
            page_node,
            _software_node(),
            nav["breadcrumb_node"],
        ),
    )


@bp.route("/ctr/download/<platform>")
def ctr_download_redirect(platform: str):
    url = STABLE["downloads"].get(platform)
    if url is None:
        abort(404)
    # FEAT-31: the conversion event for the whole CTR section. These are the
    # stable aliases tutorials and video descriptions point at, so this also
    # shows which channel sends people here.
    analytics.record_event(
        "ctr_download",
        user_id=session.get("user_id"),
        props={
            "asset": platform,
            "version": STABLE["version"],
            "from_path": analytics.entry_path(request),
        },
        req=request,
    )
    return redirect(url, code=302)


@bp.route("/ctr/download/<version>/<platform>")
def ctr_download_version_redirect(version: str, platform: str):
    if version not in KEPT_VERSIONS:
        abort(404)
    url = release_assets(version).get(platform)
    if url is None:
        abort(404)
    analytics.record_event(
        "ctr_download",
        user_id=session.get("user_id"),
        props={"asset": platform, "version": version, "from_path": analytics.entry_path(request)},
        req=request,
    )
    return redirect(url, code=302)


@bp.route("/ctr/wiki", strict_slashes=False)
def ctr_wiki_redirect():
    return redirect("/ctr/reference", code=301)


@bp.route("/ctr/reference", strict_slashes=False)
def ctr_reference_index() -> str:
    analytics.record_event(
        "ctr_view",
        user_id=session.get("user_id"),
        props={"page": "reference", "from_path": analytics.entry_path(request)},
        req=request,
    )
    title = "How CTR Archipelago works | Archipelago Pie"
    description = (
        "Learn how CTR Archipelago changes Crash Team Racing, including "
        "randomized warp pads, progression, kart upgrades, and checks."
    )
    canonical_url = _canonical("/ctr/reference")
    nav = _section("/ctr/reference", "How it works")
    return render_template(
        "ctr/reference-index.html",
        **nav,
        pages=REFERENCE_PAGES,
        ap_box_total=AP_BOX_TOTAL,
        stable=STABLE,
        stable_notes=next(
            (f"/ctr/releases/{p['slug']}" for p in RELEASE_PAGES if p["verified_against"] == STABLE["version"]),
            "/ctr/releases",
        ),
        page_title=title,
        meta_description=description,
        canonical_url=canonical_url,
        og_type="website",
        og_image=_canonical("/img/ctr/og-ctr-title.jpg"),
        site_url=_canonical("/"),
        structured_data=seo.graph(
            config.PUBLIC_BASE_URL,
            seo.page(config.PUBLIC_BASE_URL, "CollectionPage", canonical_url, title, description),
            nav["breadcrumb_node"],
        ),
    )


# Shown at the top of the CTR release overview and of every release notes
# page. Lives here once so a new release page gets it without a content edit.
DISCORD_TEXT = (
    f"Come hang out on [Appie's Games Discord]({config.DISCORD_INVITE}): test builds, "
    "bug reports, YAML sharing and the roadmap all live there."
)
DISCORD_SECTION_MD = f"## Discord\n\n{DISCORD_TEXT}\n\n"


@bp.get("/api/ctr/tracks")
def ctr_tracks_api():
    catalog = registry_cache.get()
    if catalog is None:
        return jsonify(error="CTR track registry temporarily unavailable"), 503
    return jsonify(catalog)


def _render_tracks(template, title=TRACKS_TITLE, description=TRACKS_DESCRIPTION, path=TRACKS_PATH,
                   *, catalog=None, **context):
    canonical = _canonical(path)
    nav = _section(path, title, [(title, path)] if path != TRACKS_PATH else None)
    page_type = "CollectionPage" if path == TRACKS_PATH else "WebPage"
    return render_template(
        template, **nav, **context,
        page_title=f"{title} | Archipelago Pie",
        meta_description=description,
        canonical_url=canonical,
        og_type="website",
        og_image=_canonical("/img/ctr/og-ctr-title.jpg"),
        structured_data=seo.graph(
            config.PUBLIC_BASE_URL,
            seo.page(config.PUBLIC_BASE_URL, page_type, canonical, title, description),
            nav["breadcrumb_node"],
        ),
        mode_labels=MODE_LABELS,
        source_labels=SOURCE_LABELS,
        registry_commit=catalog.get("registry_commit") if catalog is not None else None,
        discord_url=config.DISCORD_INVITE,
    )


@bp.get(TRACKS_PATH, strict_slashes=False)
def ctr_tracks():
    catalog = registry_cache.get()
    query = request.args.get("q", "")[:120].strip()
    mode = request.args.get("mode", "")
    source = request.args.get("source", "")
    mode = mode if mode in MODE_LABELS else ""
    source = source if source in SOURCE_LABELS else ""
    custom_ap_boxes = request.args.get("custom_ap_boxes") == "1"
    results = []
    if catalog is not None:
        for track in catalog["tracks"]:
            names = [track["display_title"], *(credit["name"] for credit in track["credits"])]
            if query and not any(query.casefold() in name.casefold() for name in names):
                continue
            revisions = track["revisions"]
            matching = [
                rev for rev in revisions
                if (not mode or mode in rev["modes"])
                and (not source or any(item["kind"] == source for item in rev["sources"]))
                and (not custom_ap_boxes or "custom_ap_boxes" in rev)
            ]
            if (mode or source or custom_ap_boxes) and not matching:
                continue
            results.append({
                **track,
                "newest": revisions[0]["revision"] if revisions else None,
                "modes": [name for name in MODE_LABELS if any(name in rev["modes"] for rev in matching)],
                "box_revisions": [rev for rev in matching if "custom_ap_boxes" in rev],
            })
    unmatched = (
        catalog["unmatched_patches"]
        if catalog is not None and not query and not mode and not custom_ap_boxes and source != "saphi" else []
    )
    return _render_tracks(
        "ctr/tracks-list.html", tracks=results, query=query, mode=mode, source=source,
        catalog=catalog, custom_ap_boxes=custom_ap_boxes, unavailable=catalog is None, unmatched=unmatched,
        unmatched_count=sum(len(patch["slots"]) for patch in unmatched),
    ), 503 if catalog is None else 200


@bp.get(f"{TRACKS_PATH}/<track_key>", strict_slashes=False)
def ctr_track(track_key):
    catalog = registry_cache.get()
    if catalog is None:
        return _render_tracks("ctr/track-detail.html", unavailable=True), 503
    track = next((item for item in catalog["tracks"] if item["track_key"] == track_key), None)
    if track is None:
        abort(404)
    title = track["display_title"]
    return _render_tracks(
        "ctr/track-detail.html", title=title, path=f"{TRACKS_PATH}/{track_key}", catalog=catalog, track=track,
        description=f"See measured game modes, sources, and credits for {title}, a Crash Team Racing custom track.",
    )


def _article_page(page: dict, path: str, title_suffix: str, analytics_page: str,
                  github_release: str | None = None, prepend_markdown: str = "") -> str:
    return project_pages.article_page(
        section_key="ctr",
        content_dir=_REFERENCE_DIR,
        page=page,
        path=path,
        title_suffix=title_suffix,
        event="ctr_view",
        analytics_page=analytics_page,
        default_image="/img/ctr/og-ctr-title.jpg",
        pager_back={"path": "/ctr/reference", "label": "How it works"},
        github_release=github_release,
        prepend_markdown=prepend_markdown,
    )


@bp.route("/ctr/reference/<slug>", strict_slashes=False)
def ctr_reference_page(slug: str):
    if slug in RELEASE_REDIRECTS:
        return redirect(RELEASE_REDIRECTS[slug], code=301)
    page = _REFERENCE_BY_SLUG.get(slug)
    if page is None:
        abort(404)
    return _article_page(page, f"/ctr/reference/{slug}", "CTR Archipelago reference", f"reference/{slug}")


@bp.route("/ctr/releases", strict_slashes=False)
def ctr_releases_index() -> str:
    analytics.record_event(
        "ctr_view",
        user_id=session.get("user_id"),
        props={"page": "releases", "from_path": analytics.entry_path(request)},
        req=request,
    )
    title = "CTR Archipelago releases | Archipelago Pie"
    description = (
        "CTR Archipelago 0.3.0 beta 1 test build notes and every stable release, "
        f"through the current stable {STABLE['version']}."
    )
    canonical_url = _canonical("/ctr/releases")
    nav = _section("/ctr/releases", "Releases")
    return render_template(
        "project/releases-index.html",
        **nav,
        releases_heading="CTR Archipelago releases",
        releases_top_html=markdown.markdown(DISCORD_SECTION_MD, extensions=["toc"], output_format="html"),
        download_path="/ctr/download",
        releases=RELEASE_HISTORY,
        test_build=TEST_BUILD,
        stable=STABLE,
        test_builds_url=_GITHUB_RELEASES,
        page_title=title,
        meta_description=description,
        canonical_url=canonical_url,
        og_type="website",
        og_image=_canonical("/img/ctr/og-ctr-title.jpg"),
        site_url=_canonical("/"),
        structured_data=seo.graph(
            config.PUBLIC_BASE_URL,
            seo.page(config.PUBLIC_BASE_URL, "CollectionPage", canonical_url, title, description),
            nav["breadcrumb_node"],
        ),
    )


@bp.route("/ctr/releases/<slug>", strict_slashes=False)
def ctr_release_page(slug: str):
    page = _RELEASE_BY_SLUG.get(slug)
    if page is None:
        abort(404)
    github_release = page.get("github_release") or project_pages.github_release_url(_GITHUB_RELEASES, page["verified_against"], RELEASE_HISTORY)
    return _article_page(page, f"/ctr/releases/{slug}", "Archipelago Pie", f"releases/{slug}", github_release,
                         prepend_markdown=DISCORD_SECTION_MD)


@bp.route("/ctr/reference/ap-boxes", strict_slashes=False)
def ctr_ap_boxes_index() -> str:
    analytics.record_event(
        "ctr_view",
        user_id=session.get("user_id"),
        props={"page": "reference/ap-boxes", "from_path": analytics.entry_path(request)},
        req=request,
    )
    canonical_url = _canonical("/ctr/reference/ap-boxes")
    title = "CTR AP box locations | CTR Archipelago reference"
    description = (
        f"Find any AP item box in CTR Archipelago: {AP_BOX_TOTAL} labelled pictures "
        "across all 18 tracks, one page per track."
    )
    og_image = _canonical("/img/ctr/ap-boxes/og/index.jpg")
    page_node = seo.page(config.PUBLIC_BASE_URL, "CollectionPage", canonical_url, title, description)
    page_node["primaryImageOfPage"] = og_image
    hubs: list[dict] = []
    for track in AP_BOX_TRACKS:
        if not hubs or hubs[-1]["name"] != track["hub"]:
            hubs.append({"name": track["hub"], "tracks": []})
        hubs[-1]["tracks"].append(track)
    nav = _section("/ctr/reference/ap-boxes", "AP box locations")
    return render_template(
        "ctr/ap-boxes-index.html",
        **nav,
        hubs=hubs,
        tracks=AP_BOX_TRACKS,
        total=AP_BOX_TOTAL,
        published=AP_BOXES_PUBLISHED,
        updated=AP_BOXES_UPDATED,
        page_title=title,
        meta_description=description,
        canonical_url=canonical_url,
        og_type="article",
        og_image=og_image,
        og_image_width=1200,
        og_image_height=630,
        og_image_alt=f"CTR Archipelago AP box locations: {AP_BOX_TOTAL} boxes on 18 tracks, with labelled pictures",
        site_url=_canonical("/"),
        structured_data=seo.graph(
            config.PUBLIC_BASE_URL,
            page_node,
            nav["breadcrumb_node"],
        ),
    )


@bp.route("/ctr/reference/ap-boxes/<track_slug>")
def ctr_ap_boxes_track(track_slug: str) -> str:
    track = _AP_BOX_TRACK_BY_SLUG.get(track_slug)
    if track is None:
        abort(404)
    analytics.record_event(
        "ctr_view",
        user_id=session.get("user_id"),
        props={"page": f"reference/ap-boxes/{track_slug}", "from_path": analytics.entry_path(request)},
        req=request,
    )
    position = AP_BOX_TRACKS.index(track)
    previous_track = AP_BOX_TRACKS[position - 1] if position > 0 else None
    next_track = AP_BOX_TRACKS[position + 1] if position + 1 < len(AP_BOX_TRACKS) else None
    path = f"/ctr/reference/ap-boxes/{track_slug}"
    canonical_url = _canonical(path)
    title = f"{track['name']} AP box locations | CTR Archipelago"
    description = (
        f"Where to find all {len(track['boxes'])} AP item boxes on {track['name']} "
        "in CTR Archipelago, with a labelled picture of each box."
    )
    page_node = seo.page(config.PUBLIC_BASE_URL, "WebPage", canonical_url, title, description)
    og_image = _canonical(f"/img/ctr/ap-boxes/og/{track_slug}.jpg")
    page_node["primaryImageOfPage"] = og_image
    # Every box picture as an ImageObject, so image search can match a
    # query like "Mystery Caves item box 13" to its labelled picture.
    page_node["image"] = [
        {
            "@type": "ImageObject",
            "contentUrl": _canonical(box["full"]),
            "thumbnailUrl": _canonical(box["thumb"]),
            "name": box["name"],
            "caption": f"{box['name']}. {box['hint']}" if box.get("hint") else box["name"],
            "width": 1280,
            "height": 720,
        }
        for box in track["boxes"]
    ]
    nav = _section(path, track["name"], [(track["name"], path)])
    return render_template(
        "ctr/ap-boxes-track.html",
        **nav,
        track=track,
        map_caption=AP_BOX_MAP_CAPTION,
        previous_track=previous_track,
        next_track=next_track,
        published=AP_BOXES_PUBLISHED,
        updated=AP_BOXES_UPDATED,
        page_title=title,
        meta_description=description,
        canonical_url=canonical_url,
        og_type="article",
        og_image=og_image,
        og_image_width=1200,
        og_image_height=630,
        og_image_alt=f"Map of {track['name']} in CTR Archipelago with its {len(track['boxes'])} AP boxes numbered",
        site_url=_canonical("/"),
        structured_data=seo.graph(
            config.PUBLIC_BASE_URL,
            page_node,
            nav["breadcrumb_node"],
        ),
    )
