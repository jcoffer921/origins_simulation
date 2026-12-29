"""Public numbers for people and posts (privacy fixes 6 and 7). No page, address, order, count or
error shows who was created or born first, or that a workplace grew."""
import collections
import html
import json
import pathlib
import re
import shutil
import sqlite3
import tempfile
import unittest

from origin.bench import vital
from origin.config import default_config
from origin.engine.clock import YEAR
from origin.engine.commands import CommandError, Saves
from origin.engine.scheduler import advance
from origin.knowledge import asking, player
from origin.knowledge.numbers import MOST, Numbers
from origin.store.db import open_save
from origin.world.region import create_world
from tests.helpers import StoreCase, same_numbers
from tests.web_case import WebCase

IDS = range(1, 30_001)


def rank_agreement(values) -> float:
    """How much an order agrees with 1, 2, 3...: 1 if it is that order, about 0 if it is unrelated.
    All pairs of a small group: a few of them agree or not by chance alone."""
    apart = (1, 1) if len(values) <= 200 else (7, 11)
    pairs = [(i, j) for i in range(0, len(values), apart[0])
             for j in range(i + 1, len(values), apart[1])]
    return 2 * sum(values[i] < values[j] for i, j in pairs) / len(pairs) - 1


class TheNumbers(unittest.TestCase):
    def test_every_id_has_its_own_and_can_be_found_again(self):
        numbers = Numbers("a save")
        people = [numbers.person(i) for i in IDS]
        self.assertEqual(len(set(people)), len(people))
        self.assertTrue(all(0 < number <= MOST for number in people))
        self.assertEqual([numbers.whose(number) for number in people], list(IDS))
        self.assertLess(MOST, 10**12)  # what an address may hold

    def test_they_follow_no_order(self):
        numbers = Numbers("a save")
        for of in (numbers.person, numbers.post):
            self.assertLess(abs(rank_agreement([of(i) for i in range(1, 3001)])), 0.05)
            near = [abs(of(i) - of(i + 1)) for i in range(1, 3001)]
            self.assertGreater(sorted(near)[len(near) // 2], MOST // 10)

    def test_a_few_newcomers_follow_no_order_in_any_save(self):
        """Fixed keys, so this never depends on chance. An order that shows would give 1 or -1."""
        self.assertEqual(rank_agreement(range(30)), 1)
        for key in range(40):
            of = Numbers(f"save {key}").person
            self.assertLess(abs(rank_agreement([of(i) for i in range(2001, 2031)])), 0.5, key)

    def test_another_save_and_another_kind_have_others(self):
        one, other = Numbers("a save"), Numbers("another")
        same = [i for i in IDS if one.person(i) == other.person(i) or one.person(i) == one.post(i)]
        self.assertEqual(same, [])

    def test_a_number_that_was_never_given_out_is_only_a_number_nobody_has(self):
        numbers = Numbers("a save")
        for number in (0, -1, MOST + 1, 10**12):
            self.assertIsNone(numbers.whose(number))
        self.assertGreater(numbers.whose(1), 0)


class Worlds(StoreCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.kept = pathlib.Path(folder.name) / "kept.save"
        create_world(cls.kept, seed=11)
        store = open_save(cls.kept)
        same_numbers(store)  # a save's own key is random, and these tests may not depend on chance
        vital.schedule(store, births=30, deaths=30, until=YEAR)
        advance(store, default_config(), YEAR)
        store.close()

    def view(self):
        shutil.copyfile(self.kept, self.directory / "w.save")
        conn = player.open_read(self.directory / "w.save")
        self.addCleanup(conn.close)
        return player.PlayerView(conn)

    def everyone(self, view, **wanted):
        found, after = [], 0
        while after is not None:
            page = view.people(after=after, limit=50, **wanted)
            found += page["people"]
            after = page["next"]
        return found

    def test_the_list_of_people_is_by_name_and_complete(self):
        view = self.view()
        found = self.everyone(view)
        self.assertEqual({view.numbers.whose(p["id"]) for p in found},
                         {row[0] for row in view.conn.execute("SELECT id FROM npc")})
        self.assertEqual(len(found), 2030)
        surnames = [p["name"].split(" ")[-1].casefold() for p in found
                    if not p["name"].startswith("Person ")]
        self.assertEqual(surnames, sorted(surnames))
        # Families stand together, so this is about 750 names in a row: chance alone gives 0.05.
        self.assertLess(abs(rank_agreement([view.numbers.whose(p["id"]) for p in found])), 0.1)

    def test_whoever_was_born_has_no_number_that_tells(self):
        """Children have no names yet, so their number stands in for one."""
        view = self.view()
        born = [i for i, in view.conn.execute("SELECT id FROM npc WHERE birth_time > 0 ORDER BY id")]
        self.assertEqual(len(born), 30)
        for npc_id in born:
            shown = view.profile(npc_id)
            self.assertEqual(shown["name"], f"Person {view.numbers.person(npc_id)}")
        self.assertLess(abs(rank_agreement([view.numbers.person(i) for i in born])), 0.5)

    def test_a_notice_does_not_show_which_posts_are_new(self):
        view = self.view()
        numbers = [notice["number"] for notice in view.notices(limit=10**5)["notices"]]
        self.assertGreater(len(numbers), 20)
        posts = {row[0] for row in view.conn.execute("SELECT id FROM post")}
        shown = {int(number.split("-")[0]) for number in numbers}
        self.assertEqual(shown & posts, set())
        self.assertLessEqual(shown, {view.numbers.post(post) for post in posts})
        pages, after = [], 0
        while after is not None:
            page = view.notices(after=after, limit=7)
            pages, after = pages + [n["number"] for n in page["notices"]], page["next"]
        self.assertEqual(pages, numbers)

    def test_nobody_is_listed_in_the_order_they_were_created(self):
        """Households, families and the people of an event."""
        view = self.view()
        orders = collections.defaultdict(list)
        for npc_id, in view.conn.execute("SELECT id FROM npc WHERE death_time IS NULL").fetchall():
            shown = view.profile(npc_id)
            orders["household"].append([view.numbers.whose(p["id"]) for p in shown["household"]])
            for item in view.timeline(npc_id):
                orders["event"].append([(p["role"], p["name"], p["id"]) for p in item["people"]])
        for people in orders["household"]:
            born = [view.conn.execute("SELECT birth_time / 86400 FROM npc WHERE id = ?",
                                      (i,)).fetchone()[0] for i in people]
            self.assertEqual(born, sorted(born))  # the oldest first, as their ages show anyway
        for people in orders["event"]:
            self.assertEqual(people, sorted(people, key=lambda p: (p[0] != "child", p[1], p[2])))

    def test_no_internal_number_is_in_any_answer(self):
        """Neither as a number, nor in a code that somebody could work out by trying them all."""
        view, inside = self.view(), 0
        most = view.conn.execute("SELECT MAX(id) FROM npc").fetchone()[0]
        for npc_id in range(1, most + 1, 3):
            answers = view.profile(npc_id), view.timeline(npc_id), view.small_moments(npc_id)
            for found in re.findall(r'"(?:id|person)": (\d+)', json.dumps(answers)):
                self.assertIsNotNone(view.numbers.whose(int(found)))
                inside += int(found) <= most
            for item in answers[1]:
                tried = {player._address(item["kind"], item["date"], [[npc_id, role]], *rest)
                         for role in ("subject", "child", "died") for rest in (
                             [item["detail"]], [0], [1])}
                self.assertNotIn(item["key"], tried)
        self.assertEqual(inside, 0)

    def test_a_copy_of_the_save_has_its_own(self):
        saves = Saves(self.directory)
        view = self.view()
        saves.copy("w", "again")
        conn = player.open_read(self.directory / "again.save")
        self.addCleanup(conn.close)
        self.assertNotEqual(player.PlayerView(conn).numbers.person(5), view.numbers.person(5))


class Kept(StoreCase):
    """Bookmarks and answers were written before there were public numbers, and still are the same
    way: the files hold the internal ones, which no page shows."""

    def setUp(self):
        super().setUp()
        create_world(self.directory / "w.save", seed=11)
        store = open_save(self.directory / "w.save")
        advance(store, default_config(), YEAR // 2)
        self.save_id, = store.conn.execute("SELECT save_id FROM save_identity").fetchone()
        store.close()
        self.saves = Saves(self.directory)
        self.prefs = self.directory / "w.prefs.json"

    def test_older_bookmarks_still_name_the_same_people(self):
        self.prefs.write_text(json.dumps({"save": self.save_id, "bookmarks": [3, 77, 1500]}), "utf-8")
        before = self.prefs.read_bytes()
        self.assertEqual(self.saves.bookmarks("w"), [3, 77, 1500])
        self.assertEqual(self.prefs.read_bytes(), before)
        self.saves.set_bookmark("w", 8, True)
        self.assertEqual(self.saves.bookmarks("w"), [3, 8, 77, 1500])
        self.saves.copy("w", "copy")
        self.assertEqual(self.saves.bookmarks("copy"), [3, 8, 77, 1500])

    def test_bookmarks_that_cannot_be_read_are_kept_aside_and_never_written_over(self):
        for number, text in enumerate((
                "{not json", json.dumps({"save": "of another world", "bookmarks": [4]}),
                json.dumps({"save": self.save_id, "bookmarks": [4, "x"]}), "[]"), 1):
            self.prefs.write_text(text, "utf-8")
            self.assertTrue(self.saves.bookmark_fault("w"), text)
            self.assertEqual(self.prefs.read_text("utf-8"), text)
            self.saves.set_bookmark("w", 8, True)
            kept = self.directory / f"w.prefs.kept-{number}.json"
            self.assertEqual(kept.read_text("utf-8"), text)
            self.assertIn(8, self.saves.bookmarks("w"))
            self.assertEqual(self.saves.bookmark_fault("w"), "")
        self.assertEqual(self.saves.bookmarks("w"), [8])

    def test_a_copy_keeps_the_bookmarks_of_the_world_it_replaces(self):
        self.saves.set_bookmark("w", 8, True)
        self.saves.copy("w", "other")
        self.saves.set_bookmark("other", 9, True)
        before = (self.directory / "other.prefs.json").read_text("utf-8")
        self.saves.copy("w", "other", overwrite=True)
        self.assertEqual(self.saves.bookmarks("other"), [8])
        self.assertEqual((self.directory / "other.prefs.kept-1.json").read_text("utf-8"), before)

    def test_an_error_while_writing_leaves_the_bookmarks_as_they_were(self):
        from unittest import mock
        self.saves.set_bookmark("w", 8, True)
        with mock.patch("os.replace", side_effect=OSError("disk full")), \
                self.assertRaises(CommandError):
            self.saves.set_bookmark("w", 9, True)
        self.assertEqual(self.saves.bookmarks("w"), [8])
        self.assertEqual(list(self.directory.glob("*.tmp")), [])


class Pages(WebCase):
    """What a browser gets."""

    def setUp(self):
        super().setUp()
        conn = player.open_read(self.directory / "home.save")
        self.numbers = player.PlayerView(conn).numbers
        self.people, = conn.execute("SELECT MAX(id) FROM npc").fetchone()
        conn.close()

    def bookmark(self, number, marked="yes"):
        token = self.form(f"/w/home/p/{self.numbers.person(1)}", "/w/home/bookmark")["token"]
        return self.request("POST", "/w/home/bookmark",
                            {"token": token, "person": number, "marked": marked})

    def test_every_link_to_a_person_is_a_public_number_and_opens_that_person(self):
        self.serve()
        self.saves.set_bookmark("home", 5, True)
        linked = set()
        for path in ("/w/home", "/w/home/people", f"/w/home/p/{self.numbers.person(5)}"):
            status, body = self.get(path)
            self.assertEqual(status, 200)
            linked |= {(int(number), html.unescape(name)) for number, name in
                       re.findall(r'href="/w/home/p/(\d+)[^"]*">([^<]+)</a>', body)}
        self.assertGreater(len(linked), 40)
        for number, name in sorted(linked)[:12]:
            self.assertLessEqual(self.numbers.whose(number), self.people)
            status, body = self.get(f"/w/home/p/{number}")
            self.assertEqual(status, 200)
            self.assertIn(f"<h1>{html.escape(name)}</h1>", body)

    def test_an_internal_number_is_answered_like_one_that_nobody_has(self):
        self.serve(developer=True)
        nobody = next(n for n in range(10**9, 2 * 10**9) if self.numbers.whose(n) > self.people)
        for start in ("/w/home/p/", "/w/home/dev/p/"):
            unknown = self.get(f"{start}{nobody}")
            self.assertEqual(unknown[0], 404)
            for number in (0, 1, 5, self.people, self.people + 1, 999_999_999_999):
                self.assertEqual(self.get(f"{start}{number}"), unknown, number)
        unknown = self.bookmark(nobody)[:2]
        self.assertGreaterEqual(unknown[0], 400)
        for number in (1, 5, self.people):
            self.assertEqual(self.bookmark(number)[:2], unknown)
        self.assertEqual(self.saves.bookmarks("home"), [])

    def test_a_bookmark_goes_by_the_public_number_and_is_kept_by_the_internal_one(self):
        self.serve()
        number = self.numbers.person(5)
        status, _, headers = self.bookmark(number)
        self.assertEqual((status, headers["Location"]), (303, f"/w/home/p/{number}"))
        self.assertEqual(self.saves.bookmarks("home"), [5])
        self.assertIn("Remove bookmark", self.get(f"/w/home/p/{number}")[1])
        self.bookmark(number, "no")
        self.assertEqual(self.saves.bookmarks("home"), [])

    def test_bookmarks_are_listed_by_name(self):
        self.serve()
        for npc_id in range(1, 40, 3):
            self.saves.set_bookmark("home", npc_id, True)
        table = self.get("/w/home")[1].split("Bookmarks", 1)[1].split("</table>")[0]
        names = re.findall(r'href="/w/home/p/\d+">([^<]+)</a>', table)
        self.assertEqual(len(names), 13)
        self.assertEqual(names, sorted(names, key=str.casefold))

    def test_a_page_says_when_bookmarks_could_not_be_read(self):
        self.serve()
        self.assertNotIn("bookmarks could not be read", self.get("/w/home")[1])
        (self.directory / "home.prefs.json").write_text("{", "utf-8")
        self.assertIn("bookmarks could not be read", self.get("/w/home")[1])

    def test_the_developer_link_opens_the_same_person(self):
        self.serve(developer=True)
        number = self.numbers.person(5)
        page = self.get(f"/w/home/p/{number}")[1]
        self.assertIn(f'href="/w/home/dev/p/{number}"', page)
        self.assertEqual(self.get(f"/w/home/dev/p/{number}")[0], 200)


if __name__ == "__main__":
    unittest.main()
