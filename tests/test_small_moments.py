"""Small moments: how they are saved, and what the player's pages show of them.

Every case here is prepared by hand, in worlds where nobody acts of their own accord. What people do
themselves is tested in test_social.py."""
import json
import pathlib
import re
import shutil
import sqlite3
from unittest import mock

from origin.config import default_config
from origin.engine.clock import DAY, YEAR
from origin.engine.commands import Saves
from origin.engine.scheduler import advance
from origin.knowledge import developer, player
from origin.store import db, encounters
from origin.store.db import create_save, open_save
from origin.store.digest import world_digest
from origin.store.encounters import Side
from origin.web import pages as style
from origin.world import lines
from origin.world.region import create_world
from tests.helpers import StoreCase, build_world, same_numbers
from tests.web_case import WebCase

NOW = 1000 * DAY
KEPT = lines.read()


class Prepared(StoreCase):
    """Four people, a school, a shop and a kitchen."""

    def setUp(self):
        super().setUp()
        self.store = self.prepare("w.save")

    def prepare(self, name, social=True):
        store = self.track(create_save(self.directory / name, seed=2, cap=20, scheduling="event"))
        same_numbers(store)
        self.ids, region, _ = build_world(store, 4, birth_time=-8 * 365 * DAY)
        for npc_id, given, family, sex in zip(self.ids, ("Dana", "Eli", "June", "Ada"),
                                              ("Cole", "Cole", "Hart", "Bell"), "fmff"):
            store.conn.execute("INSERT INTO person_name VALUES (?, ?, ?, ?)",
                               (npc_id, -8 * 365 * DAY, given, family))
            store.conn.execute("UPDATE npc SET sex = ? WHERE id = ?", (sex, npc_id))
        for number, sector, place in ((1, "Education", "School"), (2, "Business", "Trading"),
                                      (3, "Hospitality", "Kitchen")):
            store.conn.execute("INSERT INTO workplace VALUES (?, ?, ?, ?, NULL)",
                               (number, region, sector, f"Millbrook {place} 1"))
        store.sim_time = NOW
        store.conn.execute("UPDATE process SET next_due = next_due + ?", (NOW,))
        if social:
            encounters.begin(store, KEPT)
        return store

    def save(self, day, code, one=None, two=None, *more, store=None, **options):
        """A public moment with the line of that code. `more` are further people who took part."""
        store = store or self.store
        line = next(line for line in KEPT.lines if line.code == code)
        people = (one or self.ids[0], two or self.ids[1], *more)
        given = {"tie": "schoolmates", "place": 1, "inside": False, "line": code} | options
        why = given.pop("why", 1)
        return encounters.save(store, at=int(day * DAY), act=line.act, answer=line.answer,
                               sides=[Side(i, why, 2, 3, -1) for i in people], **given)

    def private(self, day, act="argue", answer="none", one=None, two=None, store=None):
        return encounters.save(store or self.store, at=int(day * DAY), act=act, answer=answer,
                               tie="household",
                               sides=[Side(one or self.ids[0], 5, -4, -3, 8),
                                      Side(two or self.ids[1], 6, -5, -4, 9)])

    def view(self, at=None, store=None):
        conn = player.open_read((store or self.store).path)
        self.addCleanup(conn.close)
        return player.PlayerView(conn, as_of=at)

    def read(self, npc_id=None, **options):
        return [self.said(item) for item in self.view(**options).small_moments(npc_id or self.ids[0])]

    @staticmethod
    def said(item):
        return "".join(piece if isinstance(piece, str) else piece["name"]
                       for piece in (*item["pieces"], " ", *item["where"])).strip()


class Saving(Prepared):
    def test_each_persons_side_is_a_record_of_its_own(self):
        first = self.save(10, "CP01")
        second = self.private(20)
        rows = self.store.conn.execute(
            "SELECT encounter_id, role, npc_id, why, trust, affection, resentment, before"
            " FROM encounter_side ORDER BY 1, 2").fetchall()
        a, b, *_ = self.ids
        self.assertEqual(rows, [(first, 0, a, 1, 2, 3, -1, None), (first, 1, b, 1, 2, 3, -1, None),
                                (second, 0, a, 5, -4, -3, 8, first),
                                (second, 1, b, 6, -5, -4, 9, first)])

    def test_a_saved_moment_is_never_changed(self):
        self.save(10, "CP01")
        for table, column in (("encounter", "act"), ("encounter_side", "why"),
                              ("moment_line", "code")):
            for change in (f"UPDATE {table} SET {column} = 0", f"DELETE FROM {table}"):
                with self.assertRaisesRegex(sqlite3.IntegrityError, "append-only"):
                    self.store.conn.execute(change)

    def test_what_cannot_have_happened_is_refused(self):
        a, b, c, _ = self.ids
        sides = [Side(a, 1), Side(b, 1)]
        good = dict(at=0, act="help", answer="accepted", tie="family", sides=sides)
        public = {"place": 1, "line": "CH01"}
        for wrong in ({"act": "duel"}, {"answer": "answered"}, {"tie": "strangers"},
                      {"sides": sides[:1]}, {"sides": [Side(a, 1)] * 2},
                      {"sides": [*sides, Side(c, 1)]},  # a third side is for protecting only
                      {"place": 1}, {"line": "CH01"},  # public has a line, and private has none
                      public | {"line": "CA01"}, public | {"line": "CH99"}, public | {"place": 9},
                      {"mishap": True}, {"follows": 7}, {"act": "protect", "answer": "none"}):
            with self.subTest(wrong), self.assertRaises(ValueError):
                encounters.save(self.store, **good | wrong)
        self.assertEqual(self.store.conn.execute("SELECT COUNT(*) FROM encounter").fetchone(), (0,))
        encounters.save(self.store, **good | public)

    def test_a_world_keeps_the_lines_it_was_made_with(self):
        self.save(10, "CP01")
        before = self.read()
        with mock.patch.object(lines, "FILE", self.directory / "gone.toml"):
            self.assertEqual(self.read(), before)
            self.save(11, "CP02")
        self.assertEqual(lines.of_world(self.store.conn), dict(enumerate(KEPT.lines, 1)))

    def test_a_copy_of_the_world_keeps_its_moments(self):
        self.save(10, "CP01")
        db.save_copy(self.store, self.directory / "copy.save")
        self.assertEqual(self.read(store=self.track(open_save(self.directory / "copy.save"))),
                         self.read())


class OnThePage(Prepared):
    def test_both_people_read_the_same_line_and_nobody_else_does(self):
        self.save(10, "CP01")
        place = "Outside Millbrook School 1"
        self.assertEqual([self.read(i) for i in self.ids], [
            [f"Dana bounced a red ball to Eli Cole. He bounced it back. {place}"],
            [f"Dana Cole bounced a red ball to Eli. He bounced it back. {place}"], [], []])

    def test_only_the_owner_of_the_page_goes_by_first_name_and_nothing_else_differs(self):
        """Every line there is, on both pages."""
        for day, line in enumerate(KEPT.lines, 10):
            if line.act != "protect":
                self.save(day, line.code)
        one, two = (self.view().small_moments(i) for i in self.ids[:2])
        self.assertEqual(len(one), sum(line.act != "protect" for line in KEPT.lines))

        def bare(items, names):
            text = json.dumps(items)
            for name, instead in names:
                text = text.replace(f'"name": "{name}"', f'"name": "{instead}"')
            return json.loads(text)

        self.assertNotIn('"Dana Cole"', json.dumps(one))
        self.assertNotIn('"Eli Cole"', json.dumps(two))
        self.assertEqual(bare(one, [("Dana", "Dana Cole")]), bare(two, [("Eli", "Eli Cole")]))

    def test_two_people_with_one_first_name_keep_their_full_names(self):
        self.store.conn.execute("UPDATE person_name SET given = 'Dana', family = 'Hart'"
                                " WHERE npc_id = ?", (self.ids[1],))
        self.save(10, "CP01")
        for npc_id in self.ids[:2]:
            self.assertIn("Dana Cole bounced a red ball to Dana Hart.", self.read(npc_id)[0])

    def test_a_name_that_is_only_spoken_is_given_beside_the_place(self):
        self.save(10, "CX01")
        self.assertEqual(self.read(), ["“Sorry, Eli,” Dana said, passing the ball back. "
                                       "Outside Millbrook School 1, with Eli Cole"])

    def test_plain_wording_has_the_place_in_it(self):
        self.save(10, "plain.help.refused", place=3, inside=True)
        self.assertEqual(self.read(), ["Dana offered to help Eli Cole at Millbrook Kitchen 1. "
                                       "Eli said “No, thanks.”"])

    def test_nothing_private_is_there_and_no_internal_name(self):
        self.save(10, "CP01")
        before = self.view().small_moments(self.ids[0])
        self.private(11)
        self.private(12, "apologize")
        self.assertEqual(self.view().small_moments(self.ids[0]), before)
        self.assertEqual(set(before[0]), {"date", "age", "pieces", "where"})
        for word in ("CP01", "schoolmates", "Children", "play", "line"):
            self.assertNotIn(word, json.dumps(before))

    def test_an_earlier_date_shows_nothing_later(self):
        self.save(10, "CP01")
        self.save(20, "CP02")
        self.assertEqual(len(self.read(at=20 * DAY)), 2)
        self.assertEqual(len(self.read(at=20 * DAY - 1)), 1)
        self.assertEqual(self.read(at=9 * DAY), [])

    def test_the_order_within_a_day_never_tells_which_came_first(self):
        other = self.prepare("other.save")
        for store, times in ((self.store, (10.2, 10.8)), (other, (10.8, 10.2))):
            for day, code in sorted(zip(times, ("CP01", "CP02"))):
                self.save(day, code, store=store)
        self.assertEqual(self.read(), self.read(store=other))

    def test_protecting_a_sibling_shows_on_the_two_siblings_pages_only(self):
        dana, eli, june, _ = self.ids
        quarrel = self.save(10, "CA02", eli, june)
        self.save(10, "plain.protect.none", dana, eli, june, tie="household", follows=quarrel)
        stood = "{} stood beside {} outside Millbrook School 1 and said “Leave him alone.”"
        argued = ("{} and {} talked over each other about who got the first ride on "
                  "the scooter. Outside Millbrook School 1")
        self.assertEqual([sorted(self.read(i)) for i in (dana, eli, june)], [
            [stood.format("Dana", "Eli Cole")],
            [stood.format("Dana Cole", "Eli"), argued.format("Eli", "June Hart")],
            [argued.format("Eli Cole", "June")]])
        self.assertEqual(self.store.conn.execute(
            "SELECT COUNT(*) FROM encounter_side WHERE encounter_id = ?", (quarrel + 1,)).fetchone(), (3,))

    def test_never_in_news_search_counts_or_the_larger_events(self):
        def larger():
            view = self.view()
            return [view.overview(), view.recent(), view.people(), view.notices(),
                    view.people(query="scooter"),
                    [(view.profile(i), view.timeline(i)) for i in self.ids]]

        before = larger()
        for day in range(10, 40):
            self.save(day, "CA02")
        self.assertEqual(larger(), before)

    def test_the_developer_sees_every_side(self):
        self.private(11)
        conn = player.open_read(self.store.path)
        self.addCleanup(conn.close)
        found = developer.profile(conn, self.ids[0])["small_moments"][0]
        self.assertEqual((found["act"], found["tie"], found["place"]), ("argue", "household", None))
        self.assertEqual([side["why"] for side in found["sides"]], ["Generous", "Forgiving"])


class PrivateCauses(Prepared):
    """The same public acts, for different private reasons, give the same answers."""

    def case(self, name, grudge: bool):
        """In one world Dana is angry with Eli over something at home, which follows them to school.
        In the other nothing is wrong, and what she says sorry for is a mishap of the moment."""
        store = self.prepare(name)
        dana, eli, june, ada = self.ids
        why = 9 if grudge else 2
        cause = None
        if grudge:
            cause = self.private(5, store=store)
            self.private(6, "apologize", store=store)
        self.save(10, "CA02", store=store, why=why, tie="household" if grudge else "schoolmates",
                  follows=cause)
        if grudge:
            self.private(11, one=june, two=eli, store=store)
        # One apology gets plain wording because nothing fits, and one although a line would.
        self.save(20, "plain.apologize.none", store=store, why=why, follows=cause, mishap=not grudge)
        self.save(30, "plain.apologize.none", june, ada, store=store, why=why, place=2,
                  mishap=not grudge)
        self.save(40, "CH03", june, ada, store=store, why=why, place=3, inside=True)
        for one, two in ((dana, eli), (eli, dana)):
            store.conn.execute("INSERT INTO feeling VALUES (?, ?, ?, ?, ?, 3, ?)",
                               (one, two, 20 if grudge else 80, 30 if grudge else 85,
                                70 if grudge else 0, cause))
        if grudge:
            store.conn.execute("INSERT INTO meeting_due VALUES (?, ?, ?, ?)",
                               (NOW + DAY, dana, eli, cause))
        return store

    def test_two_worlds_with_different_private_causes_read_the_same(self):
        def answers(store):
            found = []
            for at in (None, 25 * DAY, 7 * DAY):
                view = self.view(at, store)
                found.append([view.overview(), view.people(), view.recent(), view.last_advance(),
                              view.small_since_last_advance(self.ids),
                              view.since_last_advance(self.ids)]
                             + [(view.profile(i), view.timeline(i), view.small_moments(i))
                                for i in self.ids])
            return json.dumps(found)

        one, two = self.case("grudge.save", True), self.case("none.save", False)
        self.assertNotEqual(world_digest(one), world_digest(two))
        self.assertIn("scooter", answers(one))
        self.assertEqual(answers(one), answers(two))

    def test_two_pairs_in_one_world_read_the_same_apart_from_their_names(self):
        dana, eli, june, ada = self.ids
        self.store.conn.execute("UPDATE npc SET sex = 'm' WHERE id = ?", (ada,))
        self.private(5)
        for one, two, why in ((dana, eli, 9), (june, ada, 2)):
            self.save(10, "CA02", one, two, why=why)
            self.save(20, "CX02", two, one, why=why, follows=1 if why == 9 else 3)
            self.save(30, "plain.apologize.none", one, two, mishap=why == 2)
            self.save(40, "CH01", one, two, tie="family" if why == 9 else "neighbors")
        for one, other in ((dana, june), (eli, ada)):
            view = self.view()
            mine, theirs = (view.small_moments(i) for i in (one, other))
            pairs = [(view.numbers.person(i), view.numbers.person(j)) for i, j in ((june, dana), (ada, eli))]
            for item in (*mine, *theirs):  # an address differs with the people, as their names do
                self.assertRegex(item.get("ask", {}).pop("key", "0" * 16), "^[0-9a-f]{16}$")
                item.get("ask", {}).pop("person", None)
            text = json.dumps(theirs, ensure_ascii=False)
            for name, instead in (("June", "Dana"), ("Hart", "Cole"), ("Ada", "Eli"), ("Bell", "Cole"),
                                  *((f'"id": {i}', f'"id": {j}') for i, j in pairs)):
                text = text.replace(name, instead)
            self.assertEqual(json.loads(text), mine)


class OlderWorlds(Prepared):
    def older(self, name="older.save"):
        """As the version before this one made it: schema 9, with no place for small moments."""
        path = self.directory / name
        with mock.patch.object(db, "MIGRATIONS", db.MIGRATIONS[:8]), \
                mock.patch.object(db, "SCHEMA_VERSION", 9):
            store = self.prepare(name, social=False)
        self.assertEqual(store.conn.execute("PRAGMA user_version").fetchone(), (9,))
        store.close()
        return path

    def test_an_older_world_opens_and_goes_on_without_social_life(self):
        path = self.older()
        store = self.track(open_save(path))
        before = store.conn.execute("SELECT name FROM sqlite_master ORDER BY 1").fetchall()
        advance(store, default_config(), NOW + YEAR)
        self.assertEqual(store.conn.execute("PRAGMA user_version").fetchone(), (9,))
        self.assertEqual(store.conn.execute("SELECT name FROM sqlite_master ORDER BY 1").fetchall(),
                         before)
        view = self.view(store=store)
        self.assertFalse(view.overview()["social_life"])
        self.assertEqual(view.small_moments(self.ids[0]), [])
        self.assertEqual(developer.profile(view.conn, self.ids[0])["small_moments"], [])

    def test_reading_an_older_world_leaves_the_file_alone(self):
        path = self.older()
        before = path.read_bytes()
        conn = player.open_read(path)
        player.PlayerView(conn).overview()
        conn.close()
        self.assertEqual(path.read_bytes(), before)

    def test_an_older_world_lives_the_same_years_as_an_upgraded_copy(self):
        path = self.older()
        db.upgrade(path, self.directory / "upgraded.save")
        found = []
        for name in ("older.save", "upgraded.save"):
            store = self.track(open_save(self.directory / name))
            advance(store, default_config(), NOW + 2 * YEAR)
            self.assertFalse(self.view(store=store).overview()["social_life"])
            found.append([store.conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall()
                          for table in ("event", "npc", "process", "event_participant", "queue")])
        self.assertEqual(*found)

    def test_a_world_without_it_says_so(self):
        self.assertFalse(self.view(store=self.prepare("new.save", social=False)).overview()["social_life"])
        self.assertTrue(self.view().overview()["social_life"])


class InTheBrowser(WebCase):
    """The same prepared acts in a real world, over the real server."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        path = pathlib.Path(cls.template.name) / "home.save"
        path.unlink()
        create_world(path, seed=3, social=False)

    def prepared(self, grudge, folder):
        """Two real people, an adult pair, with the same public acts and different causes."""
        folder.mkdir()
        shutil.copyfile(self.directory / "home.save", folder / "home.save")
        store = open_save(folder / "home.save")
        one, two = self.pair(store)
        place, = store.conn.execute("SELECT id FROM workplace WHERE sector = 'Business'").fetchone()
        encounters.begin(store, KEPT)

        def act(day, line, **options):
            found = next(entry for entry in KEPT.lines if entry.code == line)
            encounters.save(store, at=int(day * DAY), act=found.act, answer=found.answer, line=line,
                            tie="family" if grudge else "neighbors", place=place,
                            sides=[Side(one, 9 if grudge else 1), Side(two, 4)], **options)

        advance(store, default_config(), 1)  # so that everything below falls within the last run
        if grudge:
            encounters.save(store, at=2 * DAY, act="argue", answer="answered", tie="household",
                            sides=[Side(one, 9, -9, -9, 9), Side(two, 9, -9, -9, 9)])
        for day, line in ((3, "FA03"), (4, "FX03"), (5, "plain.help.accepted"), (6, "NH11")):
            act(day, line)
        act(7, "plain.apologize.none", mishap=not grudge)
        store.close()
        saves = Saves(folder)
        for npc_id in (one, two):
            saves.set_bookmark("home", npc_id, True)
        saves.advance("home", "go", saves.status("home")["revision"], months=1)
        return one, two

    @staticmethod
    def pair(store):
        return [row[0] for row in store.conn.execute(
            "SELECT id FROM npc WHERE birth_time < ? ORDER BY id LIMIT 2", (-40 * YEAR,))]

    def pages(self, folder, people):
        self.directory, kept = folder, self.directory
        try:
            self.serve()
        finally:
            self.directory = kept
        found, self.first = {}, f"/w/home/p/{self.public(people[0], folder=folder)}"
        for path in ("/", "/menu", "/worlds", "/settings", "/new", "/w/home", "/w/home?as_of=2026-01-05",
                     "/w/home/people", "/w/home/people?q=scooter", "/w/home/notices", "/w/home/dev",
                     "/lines", "/w/home/p/999999", "/w/none",
                     *(f"/w/home/p/{self.public(i, folder=folder)}{date}" for i in people for date in ("", "?as_of=2026-01-05"))):
            status, body, headers = self.request("GET", path)
            body = re.sub(r'name="(token|operation)" value="[^"]*"', "", body)
            found[path] = status, body, sorted((k, v) for k, v in headers.items()
                                               if k not in ("Date", "Content-Length"))
        return found

    def test_every_page_is_the_same_whatever_the_private_cause(self):
        people = self.prepared(True, self.directory / "one")
        self.assertEqual(self.prepared(False, self.directory / "two"), people)
        one, two = (self.pages(self.directory / name, people) for name in ("one", "two"))
        self.assertIn("I carried the last two", one[self.first][1])
        self.assertEqual([path for path in one if one[path] != two[path]], [])

    def test_the_summary_lists_three_at_most_below_the_larger_changes(self):
        people = self.prepared(True, self.directory / "one")
        pages = self.pages(self.directory / "one", people)
        world = pages["/w/home"][1]
        self.assertIn("I’m sorry", world)
        self.assertNotIn("You carried one", world)  # the older two are on their own page
        self.assertIn("More on their own page", world)
        self.assertNotIn("2 earlier", world)
        news = world[world.index("Recent public events"):]
        self.assertNotIn("I’m sorry", news)

    def test_the_words_are_in_normal_text_and_only_the_date_and_place_are_lighter(self):
        css = (pathlib.Path(style.__file__).parent / "style.css").read_text("utf-8")
        for rule in re.findall(r"([^{}]*)\{([^{}]*)\}", css):
            if "small" in rule[0].replace("small,", "") or "li.small" in rule[0]:
                self.assertNotIn("color", rule[1], rule)
        people = self.prepared(True, self.directory / "one")
        page = self.pages(self.directory / "one", people)[self.first][1]
        small = re.findall(r'<li class="small">.*?</li>', page)
        self.assertTrue(small)
        for item in small:
            self.assertRegex(item, r'^<li class="small"><time>[^<]+</time> <span>')
        self.assertIn('<span class="why">Outside', "".join(small))

    def test_the_other_person_is_a_link_and_no_code_is_in_the_page(self):
        people = self.prepared(True, self.directory / "one")
        page = self.pages(self.directory / "one", people)[self.first][1]
        small = "".join(re.findall(r'<li class="small">.*?</li>', page))
        self.assertIn(f'href="/w/home/p/{self.public(people[1], folder=self.directory / "one")}"', small)
        self.assertNotIn(f'href="/w/home/p/{self.public(people[0], folder=self.directory / "one")}"', small)
        for word in ("FA03", "FX03", "NH11", "plain", "neighbor", "household", "id="):
            self.assertNotIn(word, small)

    def test_an_older_world_says_it_was_made_before_social_life(self):
        self.serve()
        self.assertIn("made before social life", self.get("/w/home")[1])
        self.assertNotIn("made before social life", self.get("/worlds")[1])

    def test_the_lines_page_is_for_developers(self):
        self.serve()
        self.assertEqual(self.get("/lines")[0], 404)
        self.serve(developer=True)
        status, page = self.get("/lines")
        self.assertEqual(status, 200)
        for line in KEPT.lines:
            if not line.plain:
                self.assertIn(line.code, page)
        self.assertIn("DEVELOPER VIEW", page)

    def test_a_broken_file_is_explained_there_and_stops_nothing_else(self):
        broken = self.directory / "lines.toml"
        broken.write_text("[lines.CP01]\ntext = 'no'\n", "utf-8")
        with mock.patch.object(lines, "FILE", broken):
            self.serve(developer=True)
            status, page = self.get("/lines")
            self.assertEqual(status, 200)
            self.assertIn("CP01: it has no ages", page)
            self.assertEqual(self.get("/w/home")[0], 200)


class TheExample(StoreCase):
    def test_the_prepared_world_says_on_every_page_that_it_is_an_example(self):
        from origin.web import pages
        from tools import small_moments_example

        people = small_moments_example.main(self.directory / "example")
        conn = player.open_read(self.directory / "example" / "EXAMPLE.save")
        self.addCleanup(conn.close)
        view = player.PlayerView(conn)
        self.assertTrue(view.example)
        for npc_id in people:
            small = view.small_moments(npc_id)
            self.assertGreaterEqual(len(small), 7)
            page = pages.profile("EXAMPLE", view.profile(npc_id), [], small, False, "", "", False,
                                 view.example)
            self.assertIn("EXAMPLE. These small moments were written by hand", page)
