"""Project section navigation, breadcrumbs and redirects (CTR, Timberborn, Poképelago).

Renders every page in api/sections.py through the real blueprints and checks
that the section navigation, the visible breadcrumbs and the BreadcrumbList
structured data agree, that moved URLs answer with one permanent redirect,
and that no section page links to a URL that redirects or does not exist.
"""
from __future__ import annotations

import json
import os
import re
import sys
import unittest
from unittest import mock

repo_app = os.path.join(os.path.dirname(__file__), "..", "ap-web")
sys.path.insert(0, repo_app if os.path.isdir(repo_app) else "/app")

from flask import Flask

import analytics
import config
from api import ctr, guides, sections, site_info, timberborn

HREF = re.compile(r'href="(/[^"#?]*)')
LD_JSON = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
# Links that leave these blueprints on purpose: the SPA, sign-in, and the
# download aliases that redirect to GitHub release assets.
OUTSIDE = ("/yaml-builder", "/apworlds", "/api/", "/ctr/download/", "/timberborn/download/", "/my/", "/rooms", "/img/", "/privacy", "/favicon")


def _app() -> Flask:
    app = Flask(__name__, template_folder=os.path.join(repo_app, "templates"))
    app.secret_key = "test-only"
    app.jinja_env.globals["discord_invite"] = config.DISCORD_INVITE
    for blueprint in (ctr.bp, site_info.bp, guides.bp, timberborn.bp):
        app.register_blueprint(blueprint)
    return app


class ProjectSectionsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.patches = [
            mock.patch("api.apworlds.get_public_catalog", return_value=[]),
            mock.patch.object(analytics, "record_event", lambda *a, **k: None),
            mock.patch.object(analytics, "record_guide_entry", lambda *a, **k: None),
            mock.patch.object(analytics, "entry_path", lambda *a, **k: None),
            mock.patch.object(ctr.registry_cache, "get", return_value={"tracks": [], "unmatched_patches": []}),
            # The Timberborn section is beta-only until its v0.1.0 release;
            # these checks cover it switched on. TimberbornSwitchedOffTest
            # covers the production state.
            mock.patch.dict(config.FEATURES, {"timberborn_section": True}),
        ]
        for patch in cls.patches:
            patch.start()
        cls.client = _app().test_client()

    @classmethod
    def tearDownClass(cls) -> None:
        for patch in cls.patches:
            patch.stop()

    def get(self, path: str):
        return self.client.get(path)

    def breadcrumb_names(self, html: str) -> list[str]:
        for block in LD_JSON.findall(html):
            for node in json.loads(block).get("@graph", []):
                if node.get("@type") == "BreadcrumbList":
                    return [item["name"] for item in node["itemListElement"]]
        return []

    def test_every_section_page_has_navigation_and_matching_breadcrumbs(self) -> None:
        for key in sections.SECTIONS:
            for path in sections.section_paths(key):
                with self.subTest(path=path):
                    response = self.get(path)
                    self.assertEqual(response.status_code, 200)
                    html = response.get_data(as_text=True)
                    self.assertEqual(html.count('class="section-nav"'), 1)
                    self.assertIn(f'<a href="{path}" class="current" aria-current="page">', html)
                    crumbs = sections.trail(key, path, "")
                    visible = re.search(r'<nav class="crumbs".*?</nav>', html, re.S).group(0)
                    for crumb in crumbs[:-1]:
                        self.assertIn(f'<a href="{crumb["path"]}">{crumb["name"]}</a>', visible)
                    names = self.breadcrumb_names(html)
                    self.assertEqual(names, ["Archipelago Pie"] + [c["name"] for c in crumbs[1:]])

    def test_ap_box_track_pages_sit_under_ap_box_locations(self) -> None:
        html = self.get("/ctr/reference/ap-boxes/mystery-caves").get_data(as_text=True)
        self.assertEqual(
            self.breadcrumb_names(html),
            ["Archipelago Pie", "CTR Archipelago", "How it works", "AP box locations", "Mystery Caves"],
        )
        self.assertIn('<a href="/ctr/reference/ap-boxes" class="active">AP box locations</a>', html)

    def test_release_notes_moved_and_listed_in_the_overview(self) -> None:
        for old in ("/ctr/reference/0-2-0-release-notes", "/ctr/reference/0-2-0-release-notes/"):
            with self.subTest(old=old):
                response = self.get(old)
                self.assertEqual(response.status_code, 301)
                target = response.headers["Location"]
                self.assertTrue(target.endswith("/ctr/releases/0-2-0"), target)
                self.assertEqual(self.get("/ctr/releases/0-2-0").status_code, 200)
        overview = self.get("/ctr/releases").get_data(as_text=True)
        self.assertIn('href="/ctr/releases/0-2-0"', overview)
        self.assertIn('href="/ctr/releases/0-2-1"', overview)
        self.assertEqual(self.get("/ctr/releases/0-2-1").status_code, 200)
        self.assertIn('href="/ctr/releases/0-2-2"', overview)
        self.assertEqual(self.get("/ctr/releases/0-2-2").status_code, 200)
        self.assertIn('href="/ctr/releases/0-2-3"', overview)
        self.assertEqual(self.get("/ctr/releases/0-2-3").status_code, 200)
        self.assertIn('href="/ctr/releases/0-2-4"', overview)
        self.assertEqual(self.get("/ctr/releases/0-2-4").status_code, 200)
        self.assertIn('href="https://github.com/dowlle/ctr-native-ap/releases/tag/v0.1.0"', overview)

    def test_ctr_release_pages_open_with_the_discord_section(self) -> None:
        invite = f'href="{config.DISCORD_INVITE}"'
        for path in ("/ctr/releases", *(f"/ctr/releases/{slug}" for slug in ("0-3-0", "0-2-4", "0-2-3", "0-2-2", "0-2-1", "0-2-0"))):
            with self.subTest(path=path):
                html = self.get(path).get_data(as_text=True)
                self.assertIn(invite, html)
                self.assertIn("test builds, bug reports, YAML sharing and the roadmap all live there.", html)
                self.assertLess(html.index(">Discord</h2>"), html.index("<h2", html.index(">Discord</h2>") + 1) if path != "/ctr/releases" else len(html))
                main = html.split("<main>", 1)[1].split("</main>", 1)[0]
                self.assertEqual(main.count(invite), 1)
                self.assertNotIn("Stuck or found a bug?", html)

    def test_discord_footer_and_contextual_links(self) -> None:
        footer_link = f'<a href="{config.DISCORD_INVITE}" rel="noreferrer">Discord</a>'
        for path in ("/guides", "/ctr", "/ctr/setup", "/ctr/reference", "/ctr/reference/progression",
                     "/ctr/reference/ap-boxes", "/report-issue", "/timberborn"):
            with self.subTest(path=path):
                response = self.get(path)
                self.assertEqual(response.status_code, 200)
                body = response.get_data(as_text=True)
                self.assertEqual(body.count(footer_link), 1)
                self.assertEqual("Stuck or found a bug?" in body, path.startswith("/ctr"))
                self.assertEqual("#ap-pie-website-feedback" in body, path == "/report-issue")

    def test_community_link_in_server_rendered_header(self) -> None:
        app = _app()
        member = None

        @app.context_processor
        def nav_user():
            return {"current_nav_user": member}

        for member in (None, {"discord_username": "Fixture Member"}):
            with self.subTest(signed_in=member is not None):
                body = app.test_client().get("/guides").get_data(as_text=True)
                header = body.split('<nav class="site-nav"', 1)[1].split("</nav>", 1)[0]
                community = f'<a href="{config.DISCORD_INVITE}" target="_blank" rel="noreferrer">Community</a>'
                auth_label = "Fixture Member" if member else "Sign in with Discord"
                self.assertIn(community, header)
                self.assertLess(header.index(">YAML Builder</a>"), header.index(community))
                self.assertLess(header.index(community), header.index(f">{auth_label}</a>"))

    def test_beta_notes_cover_changes_since_stable_release(self) -> None:
        beta_path = "/ctr/releases/0-3-0"
        prerelease = "https://github.com/dowlle/ctr-native-ap/releases/tag/v0.3.0-beta1"
        overview = self.get("/ctr/releases").get_data(as_text=True)
        # The test build is the first row of the list; 0.2.4 stays the current stable release below it.
        main = overview[overview.index('<h1>'):]
        self.assertLess(main.index('href="' + beta_path + '"'), main.index('href="/ctr/releases/0-2-4"'))
        self.assertLess(main.index('class="release-list"'), main.index('href="' + beta_path + '"'))
        self.assertNotIn("<h2>Test build</h2>", overview)
        self.assertIn("0.3.0 beta 1", overview)
        self.assertIn("test build", overview)
        self.assertIn('href="' + prerelease + '"', overview)
        self.assertIn("The current stable release is 0.2.4", overview)
        self.assertEqual(ctr.RELEASE_HISTORY[0]["version"], "0.2.4")
        self.assertEqual(ctr.STABLE["version"], "0.2.4")
        self.assertEqual(ctr.KEPT_VERSIONS[0], "0.2.4")
        self.assertNotIn("0.3.0", ctr.KEPT_VERSIONS)
        self.assertTrue(self.get("/ctr/download/windows").headers["Location"].endswith(
            "/v0.2.4/ctr-archipelago-v0.2.4-windows-x86.zip"))
        download_page = self.get("/ctr/download").get_data(as_text=True)
        self.assertIn('href="/yaml-builder/ctr?version=0.2.4"', download_page)
        self.assertNotIn('href="/yaml-builder/ctr?version=0.3.0"', download_page)

        response = self.get(beta_path)
        self.assertEqual(response.status_code, 200)
        notes = response.get_data(as_text=True)
        self.assertIn("This is beta 1 of 0.3.0, a test build", notes)
        self.assertIn("v0.2.4 is still the stable version", notes)
        self.assertIn('href="' + prerelease + '"', notes)
        self.assertIn('href="/yaml-builder/ctr?version=0.3.0-beta1"', notes)
        self.assertIn('href="/ctr/setup"', notes)
        self.assertIn("<h1>What changed from 0.2.4 to 0.3.0 beta 1?</h1>", notes)
        self.assertIn("Beta 1 test build notes", notes)
        self.assertNotIn("<!--", notes)
        self.assertNotIn("[Check", notes)
        self.assertNotIn("[Rewrite", notes)
        self.assertNotIn("Moving from a 0.2.4 YAML", notes)
        self.assertNotIn("What I tested", notes)
        headings = re.findall(r'<h2 id="([^"]+)"', notes)
        self.assertEqual(headings, [
            "discord", "before-you-update", "one-generator-and-the-new-yaml",
            "custom-tracks", "adventure-saves-and-play-solo", "new-checks-and-options",
            "bosses-and-the-final-race", "wumpa-shop-items-and-traps", "deathlink",
            "tracker-pads-and-menus", "fixes", "updates-and-verifying-your-download",
            "known-limitations", "thanks", "found-a-problem",
        ])
        for fragment in ("030-beta1", "alpha-7", "new-in-alpha-3", "verifying-your-download"):
            self.assertEqual(notes.count(f'id="{fragment}"'), 1)
            self.assertNotIn(f'href="#{fragment}"', notes)
        self.assertIn("accepted and ignored", notes)
        self.assertNotIn("Turn on <code>track_fill</code>", notes)
        self.assertIn("seeds with a very large custom track pool", notes)
        self.assertIn("one to four local CTR slots", notes)
        self.assertIn("Quick, Standard, Full Adventure and Trophy Hunt", notes)
        self.assertIn("Finish existing 0.2.x rooms on v0.2.4.", notes)
        self.assertIn("11 unsigned assets", notes)
        self.assertIn("newer stable releases with a valid signed manifest", notes)
        self.assertIn("sha256sum -c", notes)
        self.assertIn("Get-FileHash", notes)
        self.assertIn("787 spots", notes)
        self.assertNotIn("Tizi Madness: with shortcut knowledge on hard", notes)
        self.assertEqual(notes.count("99 options"), 1)
        self.assertIn("Crate / Fruit Numbers", notes)
        self.assertNotIn("North Pole can have broken trees", notes)
        self.assertIn("item_box_count", notes)
        # The shared Discord section renders once; the page file does not repeat it.
        self.assertEqual(notes.count(">Discord</h2>"), 1)
        self.assertIn("trap_display", notes)
        self.assertIn("wumpa_shop_logic_scale", notes)
        self.assertNotIn("\u2014", notes)
        self.assertIn(f"{config.PUBLIC_BASE_URL}{beta_path}", self.get("/sitemap.xml").get_data(as_text=True))

    def test_older_versions_stay_downloadable_after_a_new_stable(self) -> None:
        # 0.2.4 is stable today; 0.2.3, 0.2.2, 0.2.1 and 0.2.0 stay downloadable under "Older versions".
        page = self.get("/ctr/download").get_data(as_text=True)
        self.assertIn('id="older-versions"', page)
        self.assertIn('href="/ctr/download/0.2.3/windows"', page)
        self.assertIn('href="/ctr/download/0.2.2/windows"', page)
        self.assertIn('href="/ctr/download/0.2.1/windows"', page)
        self.assertIn('href="/ctr/download/0.2.0/windows"', page)
        self.assertIn('href="/ctr/releases/0-2-0"', page)
        response = self.get("/ctr/download/0.2.0/windows")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.headers["Location"],
            "https://github.com/dowlle/ctr-native-ap/releases/download/v0.2.0/ctr-archipelago-v0.2.0-windows-x86.zip",
        )
        self.assertTrue(self.get("/ctr/download/windows").headers["Location"].endswith("/v0.2.4/ctr-archipelago-v0.2.4-windows-x86.zip"))
        # A future stable bump keeps the outgoing 0.2.4 downloadable the same way.
        with mock.patch.dict(ctr.STABLE, {"version": "0.3.0", "downloads": ctr.release_assets("0.3.0")}), \
                mock.patch.object(ctr, "KEPT_VERSIONS", ["0.3.0", "0.2.4"]):
            page = self.get("/ctr/download").get_data(as_text=True)
            self.assertIn('href="/ctr/download/0.2.4/windows"', page)
            self.assertTrue(self.get("/ctr/download/windows").headers["Location"].endswith("/v0.3.0/ctr-archipelago-v0.3.0-windows-x86.zip"))
        self.assertEqual(self.get("/ctr/download/0.1.0/windows").status_code, 404)

    def test_moved_guides_redirect_permanently_and_keep_the_query(self) -> None:
        moved = {
            "/guides/ctr": "/ctr/setup",
            "/guides/crash-team-racing-pc": "/ctr/play-on-pc",
            "/guides/pokepelago": "/pokepelago/setup",
            "/guides/pokepelago-twitch": "/pokepelago/twitch",
        }
        for old, new in moved.items():
            for variant in (old, old + "/"):
                with self.subTest(old=variant):
                    response = self.get(variant)
                    self.assertEqual(response.status_code, 301)
                    self.assertTrue(response.headers["Location"].endswith(new))
                    page = self.get(new)
                    self.assertEqual(page.status_code, 200)
                    self.assertIn(f'<link rel="canonical" href="{config.PUBLIC_BASE_URL}{new}"', page.get_data(as_text=True))
        tagged = self.get("/guides/ctr?utm_source=youtube")
        self.assertTrue(tagged.headers["Location"].endswith("/ctr/setup?utm_source=youtube"))
        self.assertEqual(self.get("/guides/getting-started").status_code, 200)

    def test_section_pages_only_link_to_pages_that_answer_directly(self) -> None:
        pages = [p for key in sections.SECTIONS for p in sections.section_paths(key)]
        pages += ["/guides", "/ctr/reference/ap-boxes/mystery-caves"]
        checked: dict[str, int] = {}
        for page in pages:
            html = self.get(page).get_data(as_text=True)
            for href in set(HREF.findall(html)):
                if href == "/" or href.startswith(OUTSIDE):
                    continue
                if href not in checked:
                    checked[href] = self.get(href).status_code
                with self.subTest(page=page, href=href):
                    self.assertEqual(checked[href], 200)

    def test_hubs_reach_every_section_page_in_one_click(self) -> None:
        for key, section in sections.SECTIONS.items():
            hub = self.get(section["path"]).get_data(as_text=True)
            links = set(HREF.findall(hub))
            for path in sections.section_paths(key):
                with self.subTest(path=path):
                    self.assertIn(path, links | {section["path"]})

    def test_guides_index_reaches_the_ctr_reference(self) -> None:
        html = self.get("/guides").get_data(as_text=True)
        self.assertIn('href="/ctr/reference"', html)
        self.assertIn('href="/ctr/reference/ap-boxes"', html)

    def test_guides_index_reaches_the_timberborn_section(self) -> None:
        html = self.get("/guides").get_data(as_text=True)
        for path in ("/timberborn/setup", "/timberborn/reference", "/timberborn/download"):
            self.assertIn(f'href="{path}"', html)
        self.assertNotIn("Coming soon.", html.split('id="timber"')[-1].split("</section>")[0])

    def test_timberborn_downloads_open_the_release_assets(self) -> None:
        # 0.1.0 is published: every alias opens its GitHub asset in one hop.
        self.assertTrue(timberborn.STABLE["available"])
        expected = {"mod": "Archipelago.zip", "apworld": "timberborn.apworld", "yaml": "Timberborn.yaml"}
        for asset, filename in expected.items():
            with self.subTest(asset=asset):
                response = self.get(f"/timberborn/download/{asset}")
                self.assertEqual(response.status_code, 302)
                self.assertEqual(response.headers["Location"],
                                 f"https://github.com/dowlle/timberborn-modding/releases/download/v0.1.0/{filename}")
        self.assertTrue(self.get("/timberborn/download/0.1.0/apworld").headers["Location"].endswith("/v0.1.0/timberborn.apworld"))
        # Before a release exists the aliases open the release list instead.
        with mock.patch.dict(timberborn.STABLE, {"available": False, "released": None}):
            self.assertEqual(self.get("/timberborn/download/mod").headers["Location"],
                             "https://github.com/dowlle/timberborn-modding/releases")
        self.assertEqual(self.get("/timberborn/download/windows").status_code, 404)
        self.assertEqual(self.get("/timberborn/download/0.0.5/mod").status_code, 404)
        page = self.get("/timberborn/download").get_data(as_text=True)
        self.assertIn("Not listed yet", page)
        # No internal placeholder text may reach the public pages.
        for path in ("/timberborn", "/timberborn/download", "/timberborn/setup", "/timberborn/reference",
                     "/timberborn/reference/checks", "/timberborn/reference/items", "/timberborn/reference/goals",
                     "/timberborn/reference/factions", "/timberborn/reference/options", "/timberborn/releases",
                     "/timberborn/releases/0-1-0"):
            with self.subTest(path=path):
                response = self.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertNotIn("placeholder for", response.get_data(as_text=True).lower())
        with mock.patch.dict(timberborn.MOD_LISTINGS, {"modio": "https://mod.io/g/timberborn/m/example", "workshop": "https://steamcommunity.com/sharedfiles/filedetails/?id=1"}):
            self.assertNotIn("Not listed yet", self.get("/timberborn/download").get_data(as_text=True))

    def test_timberborn_release_notes_are_published(self) -> None:
        overview = self.get("/timberborn/releases").get_data(as_text=True)
        self.assertIn('href="/timberborn/releases/0-1-0"', overview)
        self.assertIn('<time datetime="2026-10-11">', overview)
        self.assertIn("current stable", overview)
        self.assertNotIn("upcoming", overview)
        notes = self.get("/timberborn/releases/0-1-0").get_data(as_text=True)
        self.assertNotIn("Draft:", notes)
        self.assertNotIn("upcoming", notes)
        for path in ("/timberborn", "/timberborn/download", "/timberborn/reference/checks"):
            with self.subTest(path=path):
                body = self.get(path).get_data(as_text=True)
                self.assertNotIn("Draft for 0.1.0", body)
                self.assertNotIn("(upcoming)", body)
                self.assertNotIn("not published yet", body)

    def test_sitemap_and_llms_list_only_the_new_urls(self) -> None:
        base = config.PUBLIC_BASE_URL
        for surface in ("/sitemap.xml", "/llms.txt"):
            with self.subTest(surface=surface):
                body = self.get(surface).get_data(as_text=True)
                for path in ("/ctr/releases/0-2-0", "/ctr/setup", "/ctr/play-on-pc", "/pokepelago/setup", "/pokepelago/twitch",
                             "/timberborn", "/timberborn/setup", "/timberborn/reference/options", "/timberborn/releases/0-1-0"):
                    self.assertIn(f"{base}{path}", body)
                for old in ("0-2-0-release-notes", "/guides/ctr", "/guides/crash-team-racing-pc", "/guides/pokepelago"):
                    self.assertNotIn(old, body)



    def test_release_pages_link_their_github_release(self) -> None:
        cases = [(f"/ctr/releases/{page['slug']}", "https://github.com/dowlle/ctr-native-ap/releases/tag/v" + page["verified_against"])
                 for page in ctr.RELEASE_PAGES]
        cases += [(f"/timberborn/releases/{page['slug']}", "https://github.com/dowlle/timberborn-modding/releases/tag/v" + page["version"])
                  for page in timberborn.RELEASE_PAGES]
        self.assertGreaterEqual(len(cases), 5)
        for path, url in cases:
            with self.subTest(path=path):
                html = self.get(path).get_data(as_text=True)
                self.assertIn(f'<a href="{url}" rel="noopener noreferrer">GitHub release', html)
                self.assertIn("(checksums and files)", html)
        # Reference pages are not releases and get no link.
        self.assertNotIn("(checksums and files)", self.get("/timberborn/reference/checks").get_data(as_text=True))
        # Notes marked upcoming have no GitHub release yet, so no link.
        upcoming = [dict(row, upcoming=True) if row["version"] == "0.1.0" else row for row in timberborn.RELEASE_HISTORY]
        with mock.patch.object(timberborn, "RELEASE_HISTORY", upcoming):
            html = self.get("/timberborn/releases/0-1-0").get_data(as_text=True)
            self.assertNotIn("releases/tag/v0.1.0", html)


class TimberbornSwitchedOffTest(unittest.TestCase):
    """Production state until the Timberborn v0.1.0 release: no Timberborn
    page answers, and nothing links or lists one."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.patches = [
            mock.patch.object(analytics, "record_event", lambda *a, **k: None),
            mock.patch.object(analytics, "record_guide_entry", lambda *a, **k: None),
            mock.patch.object(analytics, "entry_path", lambda *a, **k: None),
            mock.patch.dict(config.FEATURES, {"timberborn_section": False}),
        ]
        for patch in cls.patches:
            patch.start()
        cls.client = _app().test_client()

    @classmethod
    def tearDownClass(cls) -> None:
        for patch in cls.patches:
            patch.stop()

    def test_every_timberborn_url_answers_404(self) -> None:
        paths = sections.section_paths("timber") + [
            "/timberborn/download/mod", "/timberborn/download/0.1.0/mod", "/guides/timberborn",
        ]
        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)

    def test_no_surface_links_or_lists_timberborn(self) -> None:
        for surface in ("/guides", "/sitemap.xml", "/llms.txt", "/ctr", "/pokepelago"):
            with self.subTest(surface=surface):
                body = self.client.get(surface).get_data(as_text=True)
                self.assertNotIn("/timberborn", body)
        self.assertIn("Coming soon.", self.client.get("/guides").get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
