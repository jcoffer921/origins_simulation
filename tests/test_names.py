"""Names of new worlds (N-008): none is shared in a family, and none on the blocked lists is made."""
import collections
import concurrent.futures
import json
import pathlib
import shutil
import tempfile
from unittest import mock

from origin.engine import calendar
from origin.engine.commands import CommandError, Saves
from origin.store.db import open_save
from origin.text import plain
from origin.world import names, region
from tests.helpers import StoreCase

FIRST = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def spelled(start: str, number: int) -> str:
    """Names more than one letter apart from each other."""
    return start + FIRST[number // 26].lower() * 2 + FIRST[number % 26].lower() * 2


def lists(**changes):
    """A valid small set of lists: 30 first names for each sex, and 60 last names."""
    return {"f": [{"names": [spelled("F", n) for n in range(30)]}],
            "m": [{"names": [spelled("M", n) for n in range(30)]}], "any": [],
            "family": [spelled("Last", n) for n in range(60)], "blocked": frozenset()} | changes


def of_a_new_world(seed: int) -> tuple[list, list]:
    """(everyone's name, sex and birth, every family link), in a process of its own."""
    with tempfile.TemporaryDirectory() as folder:
        region.create_world(pathlib.Path(folder) / "w.save", seed=seed)
        store = open_save(pathlib.Path(folder) / "w.save")
        try:
            return (store.conn.execute("SELECT npc_id, given, family, sex, birth_time FROM"
                                       " person_name JOIN npc ON id = npc_id").fetchall(),
                    store.conn.execute("SELECT from_id, to_id, kind FROM family_edge").fetchall())
        finally:
            store.close()


def first(*_):
    return 0


class Lists(StoreCase):
    def folder(self, data=None, full="", last=""):
        """A folder with these lists in it, or with the real ones."""
        folder = self.directory / "lists"
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir()
        for name in ("names.json", "blocked-full-names.txt", "blocked-last-names.txt"):
            shutil.copyfile(names.FOLDER / name, folder / name)
        if data is not None:
            (folder / "names.json").write_text(json.dumps(data), "utf-8")
        for name, more in (("full", full), ("last", last)):
            with open(folder / f"blocked-{name}-names.txt", "a", encoding="utf-8") as file:
                file.write(more)
        return folder

    def real(self, **changes):
        return json.loads((names.FOLDER / "names.json").read_text("utf-8")) | changes

    def test_the_lists_in_use_are_valid_and_whole(self):
        found = names.read()
        for key, size in (("f", 200), ("m", 200), ("any", 60)):
            self.assertEqual(sum(len(group["names"]) for group in found[key]), size)
        self.assertEqual(len(found["family"]), 300)

    def test_the_blocked_names_in_use_are_whole(self):
        """Jay goes on adding names, so their number is not tested."""
        blocked = names.read()["blocked"]
        for name in names.lines(names.FOLDER / "blocked-full-names.txt"):
            self.assertRegex(name, r"^\S+( \S+)+$")
            self.assertIn(plain(name), blocked)
        for name in ("george zimmerman", "richard ramirez", "michael jackson"):
            self.assertIn(name, blocked)

    def test_broken_lists_are_refused_with_a_plain_reason(self):
        real = self.real()
        gap = [real["f"][0], dict(real["f"][1], born=[1965, 1980]), real["f"][2]]
        old = [dict(group, born=[None, 1964]) for group in real["any"]]
        for broken, reason in (
                (self.real(family=real["family"][1:]), "299 last names"),
                (self.real(any=real["any"][1:]), "for anyone"),
                (self.real(f=gap, any=old, counts=real["counts"] | {"f": 150}), "girls born in 1981"),
                (self.real(family=[*real["family"][1:], "Young"]), "twice"),
                (self.real(any=[*real["any"][:-1], dict(real["any"][-1], names=[
                    "Agnes", *real["any"][-1]["names"][1:]])]), "twice"),
                (self.real(family=[" Ash", *real["family"][1:]]), "spaces"),
                ({"f": []}, "family")):
            with self.assertRaisesRegex(names.NamesError, reason):
                names.read(self.folder(broken))

    def test_a_list_with_a_blocked_last_name_is_refused(self):
        with self.assertRaisesRegex(names.NamesError, "blocked"):
            names.read(self.folder(last="# a note\nCOLON\n"))

    def test_a_blocked_full_name_needs_a_first_and_a_last_name(self):
        with self.assertRaisesRegex(names.NamesError, "first and a last"):
            names.read(self.folder(full="Madonna\n"))

    def test_blocking_may_not_use_up_a_last_name(self):
        real = self.real()
        full = "".join(f"{name} Yoder\n" for group in real["f"] for name in group["names"])
        with self.assertRaisesRegex(names.NamesError, "too many"):
            names.read(self.folder(full=full))

    def test_notes_and_empty_lines_are_not_names(self):
        self.assertEqual(names.read(self.folder(full="\n# Ada Yoder\n  \n"))["blocked"],
                         names.read()["blocked"])

    def test_a_player_is_told_only_where_to_look(self):
        with mock.patch.object(names, "FOLDER", self.folder(last="Yoder\n")):
            with self.assertRaises(CommandError) as caught:
                Saves(self.directory).new_world("w", seed=1)
        self.assertIn("origin.world.names", str(caught.exception))
        self.assertNotIn("oder", str(caught.exception))
        self.assertEqual(Saves(self.directory).list(), [])

    def test_a_first_name_follows_the_year_of_birth(self):
        found, real = names.Names(names.read()), self.real()
        older, middle, younger, always = (
            {name for key in ("f", "any") for group in real[key]
             if group["born"] == born for name in group["names"]}
            for born in ([None, 1964], [1965, 1999], [2000, None], [None, None]))
        for year, then in ((1940, older), (1964, older), (1965, middle), (1999, middle),
                           (2000, younger), (2026, younger), (2900, younger)):
            self.assertEqual(set(found.suiting("f", year)), then | always)


class Choosing(StoreCase):
    def test_a_free_name_is_taken_before_a_used_one_and_never_a_relatives(self):
        found = names.Names(lists())
        taken = [found.take("f", 2000, "Ash", [], first) for _ in range(30)]
        self.assertEqual(len(set(taken)), 30)
        again = found.take("f", 2000, "Ash", taken[:5], first)  # all are used by now
        self.assertNotIn(again, taken[:5])
        self.assertIn(found.take("f", 2000, "Birch", [], first), taken)

    def test_close_family_avoid_first_names_one_letter_apart_while_others_are_free(self):
        found = names.Names(lists(f=[{"names": ["Eva", "Evan", "Va", "Ada", "Renée", "Opal"]}]))
        self.assertEqual(found.take("f", 2000, "Ash", ["Ava", "Evan", "Rene"], first), "Opal")
        self.assertIn(found.take("f", 2000, "Ash", ["Ava", "Evan", "Rene", "Opal"], first),
                      ("Eva", "Va", "Ada", "Renée"))

    def test_one_letter_apart(self):
        for one, two, close in (("Ava", "Eva", True), ("Eric", "Erica", True), ("Ann", "An", True),
                                ("Renée", "Rene", True), ("Ava", "Ava", True), ("Ava", "Evan", False),
                                ("Amy", "May", False), ("Brian", "Brianna", False)):
            self.assertEqual((names.close(one, two), names.close(two, one)), (close, close), one)

    def test_a_blocked_name_is_never_made_however_it_is_written(self):
        found = names.Names(lists(f=[{"names": ["Renée", "Ada", "Opal"]}],
                                  blocked=frozenset({"renee obrien", "ada obrien"})))
        self.assertEqual([found.take("f", 2000, "O'Brien", [], first) for _ in range(3)], ["Opal"] * 3)

    def test_whoever_would_get_a_blocked_name_from_a_partner_keeps_their_own(self):
        found = names.Names(lists(f=[{"names": ["Ada"]}], family=["Ash", "Birch", "Elm"],
                                  blocked=frozenset({"ada ash", "ada birch"})))
        self.assertEqual(found.join("f", 2000, "Ash", [], lambda _, n, at: at % n), ("Ada", "Elm"))
        self.assertEqual(found.join("f", 2000, "Elm", [], lambda _, n, at: at % n)[1], "Elm")

    def test_a_new_household_gets_a_last_name_with_room(self):
        found = names.Names(lists(family=["Ash", "Birch"]))
        for sex in "fm":
            for _ in range(28):
                found.take(sex, 2000, "Ash", [], first)
        self.assertEqual({found.family(2000, lambda _, n, at: (at + start) % n)
                          for start in range(6)}, {"Birch"})


class Worlds(StoreCase):
    def world(self, seed, name="w"):
        region.create_world(self.directory / f"{name}{seed}.save", seed=seed)
        return self.track(open_save(self.directory / f"{name}{seed}.save"))

    def test_twenty_new_worlds_keep_every_rule(self):
        real = names.read()
        lasts = {plain(name) for name in names.lines(names.FOLDER / "blocked-last-names.txt")}
        handed = names.Names(real)
        kept = 0
        with concurrent.futures.ProcessPoolExecutor(4) as pool:
            worlds = list(pool.map(of_a_new_world, range(1, 21)))
        for seed, (people, edges) in enumerate(worlds, 1):
            people = {who: (given, family, sex, calendar.to_date(born).year)
                      for who, given, family, sex, born in people}
            for given, family, sex, year in people.values():
                self.assertNotIn(plain(f"{given} {family}"), real["blocked"])
                self.assertNotIn(plain(family), lasts)
                self.assertIn(given, handed.suiting(sex, year))
            children, pairs = collections.defaultdict(set), []
            for one, two, kind in edges:
                pairs.append((one, two))
                if kind != "partner":
                    children[one].add(two)
                else:
                    kept += people[one][1] != people[two][1]
            pairs += [(one, two) for brood in children.values() for one in brood for two in brood
                      if one < two]
            for one, two in pairs:
                self.assertFalse(names.close(people[one][0], people[two][0]), (seed, one, two))
            shared = collections.Counter(person[:2] for person in people.values())
            self.assertLessEqual(sum(times - 1 for times in shared.values()), 2)
        self.assertGreater(kept, 0)  # it does happen that someone keeps their own last name

    def test_names_change_nothing_else(self):
        """The same seed with other lists is the same world in every table but the names."""
        def rows(conn):
            tables = [t for t, in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
            return {t: sorted(map(repr, conn.execute(f"SELECT * FROM {t}"))) for t in tables
                    if t not in ("person_name", "save_identity")}

        ours = rows(self.world(5).conn)
        with mock.patch.object(region, "_names", lambda: names.Names(lists())):
            other = self.world(5, "other").conn
        self.assertTrue(other.execute("SELECT 1 FROM person_name WHERE given LIKE 'Faa%'").fetchone())
        self.assertEqual({t for t, found in rows(other).items() if found != ours[t]}, set())
