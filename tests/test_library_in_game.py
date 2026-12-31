"""The Millbrook Library as part of the game (origin.web.library): from the menu and a world's page, on the real save."""
import contextlib
import html
import http.client
import json
import pathlib
import re
import secrets
import sqlite3
import tempfile
import unittest

from origin.engine.commands import Saves
from origin.knowledge import asking
from origin.web import library
from tests import test_library_room as first
from tests.web_case import WebCase

ROOT = pathlib.Path(__file__).resolve().parents[1]
NO_SCRIPTS = "default-src 'none'; style-src 'self'; img-src 'self' data:; form-action 'self'"
LINK = 'href="/w/home/library"'


class LibraryCase(WebCase):
    @classmethod
    def setUpClass(cls):
        """A world of three months, which is long enough for a few arguments."""
        cls.template = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(cls.template.cleanup)
        saves = Saves(cls.template.name)
        saves.new_world("home", seed=5)
        saves.advance("home", secrets.token_hex(16), saves.status("home")["revision"], months=3)

    def data(self, path):
        status, body = self.get(f"/w/home/library/{path}")
        self.assertEqual(status, 200, body)
        return json.loads(body)

    def token(self):
        return re.search(r'data-token="([^"]+)"', self.get("/w/home/library")[1])[1]

    def somebody(self, asks=True):
        """A visitor with something to ask, or without, and what the panel shows."""
        for one in self.data("world")["people"]:
            talk = self.data(f"person/{one['id']}")
            if bool(talk["moments"]) == asks:
                return one["id"], talk
        self.fail("nobody like that")

    def question(self, who, talk, **changes):
        moment = talk["moments"][0]
        return {"token": self.token(), "who": who, "person": moment["person"], "moment": moment["key"],
                "question": moment["questions"][0]["id"], "year": talk["year"]} | changes

    def renamed(self):
        """A world whose towns have other names, as older ones do."""
        conn = sqlite3.connect(self.directory / "home.save")
        with contextlib.closing(conn), conn:
            conn.execute("UPDATE region SET name = 'Elsewhere' WHERE name = 'Millbrook'")
        conn.close()


class TheWay(LibraryCase):
    def test_the_menu_and_the_worlds_page_lead_there_and_it_leads_back(self):
        self.serve()
        self.assertRegex(self.get("/menu")[1], rf"<a {LINK}>Millbrook Library</a>")
        self.assertRegex(self.get("/w/home")[1], rf"<a {LINK}>Millbrook Library</a>")
        status, page = self.get("/w/home/library")
        self.assertEqual(status, 200)
        self.assertIn('href="/w/home"', page)
        self.assertNotIn("EXAMPLE", page)
        self.assertIn("PROTOTYPE", page)

    def test_a_past_date_has_no_library(self):
        self.serve()
        self.assertNotIn(LINK, self.get("/w/home?as_of=2026-01-20")[1])

    def test_a_world_without_the_town_has_no_library(self):
        self.renamed()
        self.serve()
        for path in ("/menu", "/w/home"):
            self.assertNotIn("/library", self.get(path)[1], path)
        for path in ("", "/world", "/person/1"):
            self.assertEqual(self.get(f"/w/home/library{path}")[0], 404, path)

    def test_the_menu_without_a_world_has_no_library(self):
        (self.directory / "home.save").unlink()
        self.serve()
        self.assertNotIn("/library", self.get("/menu")[1])

    def test_only_the_library_may_run_scripts_and_only_its_own(self):
        self.serve()
        for path in ("/", "/menu", "/w/home", "/w/home/people", "/w/home/library/world"):
            self.assertEqual(self.request("GET", path)[2]["Content-Security-Policy"], NO_SCRIPTS, path)
        policy = self.request("GET", "/w/home/library")[2]["Content-Security-Policy"]
        self.assertEqual(policy, "default-src 'none'; script-src 'self'; style-src 'self'; "
                                 "img-src 'self' blob: data:; connect-src 'self'; form-action 'self'")
        self.assertNotRegex(self.get("/w/home/library")[1], r"<script(?! (type=\"module\" )?src=\"/library/)")

    def test_only_its_own_files_are_served(self):
        self.serve()
        for name, (file, kind) in library.FILES.items():
            conn = self.raw(f"/library/{name}")
            self.assertEqual((conn[0], conn[2].split(";")[0]), (200, kind), name)
            self.assertEqual(conn[1], file.read_bytes(), name)
        for path in ("/library", "/library/", "/library/library.toml", "/library/../server.py", "/library/art/..%2fgame.js", "/library/phaser-LICENSE.md"):
            self.assertEqual(self.get(path)[0], 404, path)

    def raw(self, path):
        conn = http.client.HTTPConnection(*self.server.server_address, timeout=60)
        self.addCleanup(conn.close)
        conn.request("GET", path, headers={"Host": self.host})
        reply = conn.getresponse()
        return reply.status, reply.read(), reply.getheader("Content-Type")


class TheWorld(LibraryCase):
    def test_what_they_say_is_kept_with_the_players_own_answers(self):
        self.serve()
        who, talk = self.somebody()
        given = self.question(who, talk)
        status, body, _ = self.request("POST", "/w/home/library/ask", given)
        self.assertEqual(status, 200, body)
        after = json.loads(body)
        said = after["moments"][0]["answers"][0]["said"]
        self.assertEqual(after["left"], asking.rules().questions_a_year - 1)
        self.assertEqual(self.data(f"person/{who}"), after)
        self.assertEqual([one["said"] for one in Saves(self.directory).asked("home").answers], [said])
        self.assertIn(said, self.get(f"/w/home/p/{given['person']}/moment/{given['moment']}")[1].replace("&#x27;", "'"))

    def test_the_panel_has_the_newest_item_of_their_page(self):
        """The first line of "Life so far", with its date and in the page's words, whoever it is."""
        self.serve()
        kinds = set()
        for one in self.data("world")["people"]:
            newest = self.data(f"person/{one['id']}")["newest"]
            page = self.get(f"/w/home/p/{one['id']}")[1]
            line = re.search(r"<li[^>]*><time>([^<]*)</time> <span>(.*?)</span></li>", page, re.S)
            text = re.sub(r'<a href="(#event-|[^"]*/moment/)[^>]*>[^<]*</a>', "", line[2])  # links that only lead on
            self.assertEqual((newest["date"], newest["text"]),
                             (line[1], " ".join(html.unescape(re.sub("<[^>]*>", "", text)).split())))
            kinds.add("small" if "small" in line[0] else "event")
        self.assertEqual(kinds, {"small", "event"})

    def test_a_newest_item_that_can_be_asked_about_is_marked(self):
        self.serve()
        marked = 0
        for one in self.data("world")["people"]:
            talk = self.data(f"person/{one['id']}")
            for moment in talk["moments"]:
                self.assertEqual(moment["newest"], moment["person"] == talk["newest"].get("person")
                                 and moment["key"] == talk["newest"].get("key"))
                marked += moment["newest"]
        self.assertGreater(marked, 0)

    def test_asking_is_refused_as_everywhere_else(self):
        self.serve()
        who, talk = self.somebody()
        good = self.question(who, talk)
        self.assertEqual(self.request("POST", "/w/home/library/ask", good | {"token": "no"})[0], 403)
        self.assertEqual(self.request("POST", "/w/home/library/ask", good, origin="http://example.com")[0], 403)
        self.assertEqual(self.request("POST", "/w/home/library/ask", good | {"question": "why"})[0], 404)
        status, text, headers = self.request("POST", "/w/home/library/ask", good | {"year": talk["year"] - 1})
        self.assertEqual((status, headers["Content-Type"]), (409, "text/plain; charset=utf-8"))
        self.assertIn("Reload it", text)
        self.assertFalse((self.directory / "home.asked.json").exists())

    def test_looking_changes_nothing_in_the_save(self):
        self.serve()
        before = (self.directory / "home.save").read_bytes()
        self.somebody(False)
        self.assertEqual((self.directory / "home.save").read_bytes(), before)
        self.assertEqual(self.get("/w/home/library/person/999999999999")[0], 404)

    def test_after_an_advance_it_is_another_day_with_other_people(self):
        self.serve()
        before = self.data("world")
        fields = self.form("/w/home", "/w/home/advance") | {"months": "1"}
        self.assertEqual(self.request("POST", "/w/home/advance", fields)[0], 303)
        after = self.data("world")
        self.assertNotEqual(before["date"], after["date"])
        self.assertNotEqual([one["id"] for one in before["people"]], [one["id"] for one in after["people"]])

    def test_a_world_without_social_life_has_people_with_nothing_to_ask(self):
        conn = sqlite3.connect(self.directory / "home.save")
        with conn:
            conn.execute("DELETE FROM social_life")
        conn.close()
        self.serve()
        talk = self.data(f"person/{self.data('world')['people'][0]['id']}")
        self.assertEqual((talk["moments"], talk["nothing"]), ([], library.NOTHING))


class TheFiles(unittest.TestCase):
    def test_the_game_needs_nothing_outside_itself(self):
        design = ROOT / "docs" / "design" / "animations" / "taller-hair-skin-v1.0" / "skin-colors.csv"
        self.assertEqual((library.HERE / "skin-colors.csv").read_text("utf-8"), design.read_text("utf-8"))
        for file in (ROOT / "src" / "origin" / "web" / "library.py", *library.HERE.glob("[!p]*.js"), library.HERE / "picture.js"):
            text = file.read_text("utf-8")
            self.assertNotRegex(text, r"https?://|docs/design|\btools\b", file)


class TheBrowserItself(unittest.TestCase):
    def test_a_start_up_file_that_cannot_be_read_yet_is_waited_for(self):
        """Windows refuses to open it while the browser is still writing it. A folder is refused the same way."""
        acceptance = first.module("browser_acceptance")
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(acceptance.written(pathlib.Path(folder)), "")
            file = pathlib.Path(folder) / "port"
            self.assertEqual(acceptance.written(file), "")
            file.write_text("4711\n/devtools")
            self.assertEqual(acceptance.written(file), "4711\n/devtools")


class InTheBrowser(LibraryCase):
    until, key, press = first.InTheBrowser.until, first.InTheBrowser.key, first.InTheBrowser.press

    def test_a_player_goes_in_asks_advances_and_comes_back(self):
        acceptance = first.module("browser_acceptance")
        program = next((p for p in acceptance.BROWSERS if pathlib.Path(p).exists()), None)
        if not program:
            self.skipTest("needs Edge or Chrome")
        self.serve()
        who, _ = self.somebody()
        folder = self.enterContext(tempfile.TemporaryDirectory(ignore_cleanup_errors=True))
        tools, _ = self.enterContext(acceptance.browser(program, pathlib.Path(folder) / "profile"))
        page = self.page = acceptance.Page(tools, pathlib.Path(folder))
        page.goto(f"http://{self.host}/menu")
        page.follow("Millbrook Library")
        self.until("window.trial && trial.ready")
        self.assertGreater(page.js("trial.visitors.length"), 1)
        date = page.js("trial.date")
        page.js(f"trial.only([trial.bring({who}, 1000, 660)]); trial.place(1040, 660); 0")
        self.press("KeyE")
        self.until("!!document.querySelector('#talk button[data-question]')")
        page.js("document.querySelector('#talk button[data-question]').click()")
        self.until("document.getElementById('talk').innerText.includes('said: “')")
        self.assertEqual(len(Saves(self.directory).asked("home").answers), 1)
        self.press("Escape")
        page.follow("Back to the world")
        page.press("Advance one month")
        page.follow("Millbrook Library")
        self.until("window.trial && trial.ready")
        self.assertNotEqual(page.js("trial.date"), date)



if __name__ == "__main__":
    unittest.main()
