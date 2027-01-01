"""Step K1 of docs/superpowers/specs/2026-12-31-case-kinds-and-questions.md: innocent people who lie about something harmless,
the hour in which a thing comes back, and innocent people seen putting something away. For new worlds only."""
import collections
import contextlib
import dataclasses
import hashlib
import json
import pathlib
import random
import shutil
import sqlite3
import sys
import tempfile
import unittest

from origin.config import default_config
from origin.engine import days, theft, theft_proof
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.knowledge import developer, player
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.web import pages
from origin.world.region import create_world
from tests.helpers import StoreCase, engine, power_cut, rust_built, same_numbers

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from theft_report import tried_with_two  # noqa: E402

FRONT, KITCHEN, STORE, OFFICE, OUTSIDE = range(5)
NEW = ("theft_story", "theft_stored", "theft_return", "theft_return_there")
TABLES = ("theft", "theft_there", "theft_fate", "theft_thought", "theft_due", *NEW)
VERSIONS = ("python", "rust") if rust_built() else ("python",)
RULES_20 = json.loads((ROOT / "tools/diner_case/theft.json").read_text("utf-8"))
SEEDS, YEARS = (31, 50, 67), 5
NOBODY = frozenset()


def settings(**changes):
    config = default_config()
    return dataclasses.replace(config, work=config.work | {"theft": config.work["theft"] | changes})


def often():
    """Many more thefts and harmless lies than any world will have, so that a test sees some."""
    return settings(chance=1.0, resentful_from=5, lies=default_config().work["theft"]["lies"] | {"harmless": 0.9, "talk within": 60}, stores=0.5)


def a_case(paths: dict, stories: dict, *, taken=2, kept=STORE, window=(-1, 4), silent=(), told=None, back=None):
    """`stories`: who -> (quarter, claimed, whether they give in, what they say then). 1 is the thief."""
    return theft_proof.Case(1, 1, kept, taken, stories[1][1], window, {who: tuple(path) for who, path in paths.items()}, frozenset(silent), told, {},
                            {who: theft_proof.Story(*story) for who, story in stories.items()}, back)


STANDS = (False, None)
SAM, RUTH, NORA, OMAR, LEE, BEN = range(1, 7)
EXAMPLE = {SAM: [KITCHEN, KITCHEN, OFFICE, KITCHEN], RUTH: [KITCHEN] * 4, NORA: [FRONT, FRONT, OUTSIDE, FRONT], OMAR: [FRONT] * 4,
           LEE: [FRONT, FRONT, OUTSIDE, FRONT], BEN: [KITCHEN] * 4}
LIES = {SAM: (2, KITCHEN, *STANDS), NORA: (2, FRONT, *STANDS)}


class Checker(unittest.TestCase):
    """Whether a case can be proven, on cases made by hand."""

    def test_the_example_of_the_design(self):
        found = theft_proof.judge(a_case(EXAMPLE, LIES, kept=OFFICE))
        self.assertEqual((found.proven, found.fits, found.broken), (True, (SAM,), (SAM, NORA)))

    def test_it_needs_somebody_beside_ruth(self):
        """Without Ben it is her word against Sam's. Either could have been in the office."""
        found = theft_proof.judge(a_case({who: path for who, path in EXAMPLE.items() if who != BEN}, LIES, kept=OFFICE))
        self.assertEqual((found.proven, found.fits), (False, (SAM, RUTH)))

    def test_it_stays_open_if_nobody_can_place_the_innocent_liar(self):
        found = theft_proof.judge(a_case(EXAMPLE, LIES, kept=OFFICE, silent=[LEE]))
        self.assertFalse(found.proven)

    def test_a_harmless_lie_about_another_time_needs_nobody(self):
        """The thing was still there in the first quarter, so a lie about that quarter cannot be the thief's."""
        paths = EXAMPLE | {NORA: [OUTSIDE, FRONT, FRONT, FRONT], LEE: [FRONT] * 4}
        lies = {SAM: (2, KITCHEN, *STANDS), NORA: (0, FRONT, *STANDS)}
        self.assertEqual(theft_proof.judge(a_case(paths, lies, kept=OFFICE, window=(0, 4))).fits, (SAM,))
        self.assertFalse(theft_proof.judge(a_case(paths, lies, kept=OFFICE)).proven)

    def test_the_word_of_the_buyer_is_enough(self):
        paths = {1: [0, 0, 2, 0], 2: [1] * 4, 3: [1] * 4, 4: [1] * 4}
        found = theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)}, told=(3, 1)))
        self.assertEqual((found.proven, found.broken, found.traced, found.questions), (True, (), True, 2))
        self.assertFalse(theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)}, told=(3, 1), silent=[3])).proven)

    def test_not_even_the_buyer_helps_if_a_harmless_lie_cannot_be_checked(self):
        """The player is told that somebody can always place the innocent liar. A case in which nobody can is never given."""
        self.assertTrue(theft_proof.judge(a_case(EXAMPLE, LIES, kept=OFFICE, told=(OMAR, 1))).proven)
        self.assertFalse(theft_proof.judge(a_case(EXAMPLE, LIES, kept=OFFICE, silent=[LEE], told=(OMAR, 1))).proven)

    def test_being_seen_putting_something_away_is_no_proof(self):
        paths = {1: [0, 0, 2, 0], 2: [0] * 4, 3: [1] * 4, 4: [1] * 4}
        self.assertFalse(theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)}, told=(3, 0))).proven)

    def test_giving_in_decides_between_two_who_contradict_each_other(self):
        """Whoever gives in did lie. If it were harmless, somebody would have seen them out back."""
        paths = {1: [0, 0, 2, 0], 2: [0] * 4, 3: [1] * 4, 4: [1] * 4}
        self.assertEqual(theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)})).fits, (1, 2))
        found = theft_proof.judge(a_case(paths, {1: (2, FRONT, True, (OUTSIDE, frozenset({3})))}))
        self.assertEqual((found.proven, found.fits, found.questions), (True, (1,), 6))

    def test_who_was_there_when_it_came_back(self):
        paths = {1: [0, 0, 2, 0], 2: [0] * 4, 3: [1] * 4, 4: [1] * 4}
        there = {1: (0, 2, 0, 0), 3: (1,) * 4, 4: (0,) * 4, 9: (0,) * 4}
        back = theft_proof.Return((-1, 4), there, frozenset({1}))
        found = theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)}, back=back))
        self.assertEqual((found.proven, found.fits, found.questions), (True, (1,), 5))  # 2 says that they were off that day
        back = theft_proof.Return((-1, 4), there | {2: (1, 0, 0, 0)}, frozenset({1, 2, 3, 4, 9}))
        self.assertFalse(theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)}, back=back)).proven)
        back = theft_proof.Return((-1, 4), there | {2: (1, 0, 0, 0)}, frozenset({1}))
        self.assertTrue(theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)}, back=back)).proven)

    def test_it_says_which_questions_settle_it(self):
        paths = {1: [0, 0, 2, 0], 2: [0] * 4, 3: [1] * 4, 4: [1] * 4}
        self.assertEqual(theft_proof.judge(a_case(EXAMPLE, LIES, kept=OFFICE)).used, ())  # everybody's first answer is enough
        self.assertEqual(theft_proof.judge(a_case(paths, {1: (2, FRONT, True, (OUTSIDE, frozenset({3})))})).used, (("gives in", 1),))
        there = {1: (0, 2, 0, 0), 2: (1, 0, 0, 0), 3: (1,) * 4, 4: (0,) * 4}
        self.assertEqual(theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)}, back=theft_proof.Return((-1, 4), there, frozenset({1})))).used, (("return", 2),))
        self.assertEqual(theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)}, told=(3, 1))).used, (("buyer", 3),))

    def test_no_more_than_twelve_questions(self):
        paths = {n: [0] * 4 for n in range(2, 10)} | {1: [0, 0, 2, 0]}
        self.assertEqual(theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)})).questions, 9)
        self.assertFalse(theft_proof.judge(a_case(paths, {1: (2, FRONT, *STANDS)}), most=8).proven)

    def test_against_trying_every_story(self):
        chance, proven, two = random.Random(11), 0, 0
        for _ in range(300):
            case = by_chance(chance)
            found = theft_proof.judge(case, most=99)
            fits = tuple(who for who in case.paths if tried_with_two(case, who))
            self.assertEqual(found.fits, fits, case)
            if found.proven and not found.traced:
                self.assertEqual(fits, (1,))
                proven, two = proven + 1, two + (len(found.broken) > 1)
        self.assertGreater(proven, 40)
        self.assertGreater(two, 5)


def by_chance(chance: random.Random) -> theft_proof.Case:
    people = range(1, chance.randint(4, 6) + 1)
    paths = {n: [chance.choice((0, 0, 1, 1, 2, 3, 4)) for _ in range(4)] for n in people}
    taken, stories = chance.randrange(4), {}
    for n in people:
        if paths[n][taken] == STORE:
            paths[n][taken] = FRONT
    paths[1][taken] = STORE
    some = [(n, quarter) for n in people if n > 1 for quarter in range(4) if paths[n][quarter] == OUTSIDE]
    if some and chance.random() < 0.8:
        n, quarter = chance.choice(some)
        truth = OUTSIDE, frozenset(other for other in people if other != n and paths[other][quarter] == OUTSIDE)
        stories[n] = theft_proof.Story(quarter, chance.choice((0, 1, 3)), chance.random() < 0.5, truth)
    named = frozenset({chance.choice([n for n in people if n > 1])}) if chance.random() < 0.4 else NOBODY
    stories[1] = theft_proof.Story(taken, chance.choice((0, 1, 3)), chance.random() < 0.5, (OUTSIDE, named))
    silent = frozenset(n for n in people if n not in stories and chance.random() < 0.25)
    back = None
    if chance.random() < 0.4:
        there = {n: [chance.choice((0, 0, 1, 2, 3)) for _ in range(4)] for n in (*people, 8) if n == 1 or chance.random() < 0.7}
        again = chance.randrange(4)
        for n in there:
            there[n][again] = STORE if n == 1 else FRONT if there[n][again] == STORE else there[n][again]
        back = theft_proof.Return((again - 1 - chance.randrange(2), 4), {n: tuple(path) for n, path in there.items()},
                                  frozenset(n for n in there if n == 1 or n in silent or chance.random() < 0.3))
    return theft_proof.Case(1, 1, STORE, taken, stories[1].claimed, (taken - 1 - chance.randrange(2), 4),
                            {n: tuple(path) for n, path in paths.items()}, silent, None, {}, stories, back)


class Worlds(StoreCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(temp.cleanup)
        cls.folder, cls.conns = pathlib.Path(temp.name), []
        for seed in SEEDS:
            path = cls.folder / f"{seed}.save"
            create_world(path, seed=seed, config=often())
            with contextlib.closing(open_save(path)) as store:
                advance(store, default_config(), YEARS * YEAR)
            conn = sqlite3.connect(path)
            cls.addClassCleanup(conn.close)
            cls.conns.append(conn)

    def rows(self, sql: str):
        for conn in self.conns:
            for row in conn.execute(sql).fetchall():
                yield conn, row

    @staticmethod
    def paths(conn, number: int, table: str = "theft_there") -> dict:
        return {row[0]: row[1:] for row in conn.execute(f"SELECT npc_id, first, second, third, fourth FROM {table} WHERE theft_id = ?", (number,))}

    def test_every_thief_has_a_story_and_at_most_one_innocent_person_has(self):
        innocent = 0
        for conn, (number, thief, taken) in self.rows("SELECT id, thief_id, taken FROM theft"):
            those = conn.execute("SELECT npc_id, quarter, claimed, hides FROM theft_story WHERE theft_id = ?", (number,)).fetchall()
            claimed = dict(conn.execute("SELECT npc_id, claimed FROM theft_there WHERE theft_id = ? AND claimed IS NOT NULL", (number,)))
            self.assertEqual([(one[0], one[1], one[2], one[3]) for one in those if one[0] == thief], [(thief, taken, claimed[thief], None)])
            self.assertEqual(list(claimed), [thief])
            self.assertLessEqual(len(those), 2)
            innocent += len(those) - 1
        self.assertGreater(innocent, 10)

    def test_a_harmless_lie_hides_something_real(self):
        seen = collections.Counter()
        for conn, (number, who, quarter, hides, source, partner, day, place, kept, claimed) in self.rows(
                "SELECT s.theft_id, s.npc_id, s.quarter, s.hides, s.source, s.with_id, t.day, t.workplace_id, t.kept, s.claimed FROM theft_story s"
                " JOIN theft t ON t.id = s.theft_id WHERE s.hides IS NOT NULL"):
            paths, end = self.paths(conn, number), (day + 1) * DAY
            self.assertEqual(paths[who][quarter], OUTSIDE)
            self.assertNotIn(claimed, (kept, OUTSIDE))
            self.assertEqual(conn.execute("SELECT talks FROM theft_there WHERE theft_id = ? AND npc_id = ?", (number, who)).fetchone(), (0,))
            hides = theft.HARMLESS[hides]
            seen[hides] += 1
            if hides == "a call about another job":
                opened, closes, other = conn.execute("SELECT v.opened_at, v.closes_at, p.workplace_id FROM vacancy v JOIN post p ON p.id = v.post_id"
                                                     " WHERE v.id = ?", (source,)).fetchone()
                self.assertTrue(opened < closes < end)
                self.assertNotEqual(other, place)
                self.assertTrue(conn.execute("SELECT 1 FROM application WHERE npc_id = ?1 AND vacancy_id = ?2 UNION SELECT 1 FROM refusal WHERE npc_id = ?1"
                                             " AND vacancy_id = ?2 UNION SELECT 1 FROM vacancy WHERE holder_id = ?1 AND id = ?2", (who, source)).fetchone())
            if hides == "a private talk":
                at, where = conn.execute("SELECT at, place FROM encounter WHERE id = ?", (source,)).fetchone()
                self.assertTrue(where is None and end - 60 * DAY <= at < end)
                self.assertEqual({one for one, in conn.execute("SELECT npc_id FROM encounter_side WHERE encounter_id = ?", (source,))} & set(paths), {who, partner})
                self.assertEqual([one for one in paths if paths[one][quarter] == OUTSIDE], sorted((who, partner)))
            if hides == "a long break":
                self.assertEqual(paths[who][quarter - 1], OUTSIDE)
        self.assertEqual(set(seen), set(theft.HARMLESS))

    def test_the_two_kinds_of_lie_look_the_same(self):
        """Nobody claims to have been out back: an innocent liar was there and hides it."""
        for _, (claimed, kept, admits, excuse, hides) in self.rows(
                "SELECT s.claimed, t.kept, s.admits, s.excuse, s.hides FROM theft_story s JOIN theft t ON t.id = s.theft_id"):
            self.assertNotIn(claimed, (kept, OUTSIDE))
            self.assertIn(admits, (0, 1))
            self.assertIn(theft.HARMLESS[excuse], theft.HARMLESS)
            self.assertTrue(hides is None or hides == excuse)  # only an innocent person's reason is true
        for hides in ("IS NULL", "IS NOT NULL"):
            self.assertEqual({row for _, row in self.rows(f"SELECT admits FROM theft_story WHERE hides {hides}")}, {(0,), (1,)})

    def test_it_comes_back_in_an_hour_with_the_thief_alone_beside_its_place(self):
        found, rules = 0, {id(conn): days.Days(conn) for conn in self.conns}
        for conn, (number, day, hour, quarter, gone, back, then, place, thief, kept) in self.rows(
                "SELECT r.theft_id, r.day, r.hour, r.quarter, r.gone_at, r.back_at, t.day, t.workplace_id, t.thief_id, t.kept FROM theft_return r"
                " JOIN theft t ON t.id = r.theft_id"):
            found += 1
            paths, rule = self.paths(conn, number, "theft_return_there"), rules[id(conn)]
            self.assertEqual([who for who in paths if paths[who][quarter] == kept], [thief])
            self.assertTrue(then < day <= then + 14)
            self.assertTrue(4 <= len(paths) <= 9)
            self.assertEqual(set(paths), {who for who, stays in rule.at_work(place, day).items() if any(one.start < hour + 4 and one.end > hour for one in stays)})
            self.assertTrue(hour - 1 <= gone < hour + quarter < back <= hour + 4)
            self.assertEqual(conn.execute("SELECT day FROM theft_fate WHERE theft_id = ? AND what = ?", (number, theft.BACK)).fetchone(), (day,))
            self.assertIsNone(conn.execute("SELECT 1 FROM theft WHERE day = ? AND workplace_id = ?", (day, place)).fetchone())
            self.assertEqual(conn.execute("SELECT talks FROM theft_return_there WHERE theft_id = ? AND npc_id = ?", (number, thief)).fetchone(), (theft.LEAVES_OUT,))
            for one in rule.moments(day):
                for at in range(max(hour, one.start), min(hour + 4, one.end)):
                    if those := [who for who in one.people if who in paths]:
                        self.assertEqual(len({paths[who][at - hour] for who in those}), 1)
        self.assertGreater(found, 4)
        self.assertEqual(found, sum(row[0] for _, row in self.rows(f"SELECT COUNT(*) FROM theft_fate WHERE what = {theft.BACK}")))
        self.assertGreater(len({row for _, row in self.rows(
            "SELECT r.talks FROM theft_return_there r JOIN theft t ON t.id = r.theft_id WHERE r.npc_id <> t.thief_id")}), 1)

    def test_innocent_people_are_seen_putting_things_away(self):
        found = 0
        for conn, (number, who, witness, quarter, part, thief, owner, kept) in self.rows(
                "SELECT s.theft_id, s.npc_id, s.witness_id, s.quarter, s.part, t.thief_id, t.owner_id, t.kept FROM theft_stored s JOIN theft t ON t.id = s.theft_id"):
            paths = self.paths(conn, number)
            self.assertEqual((paths[who][quarter], paths[witness][quarter]), (part, part))
            self.assertNotEqual(who, witness)
            self.assertNotEqual(who, thief)
            self.assertNotEqual(witness, owner)  # the owner would know whether it was theirs
            self.assertNotIn(part, (kept, OUTSIDE))
            self.assertIn(quarter, (1, 2, 3))  # as for the thief, who puts it away after taking it
            found += 1
        self.assertGreater(found, 5)

    def test_the_checker_agrees_with_trying_every_story(self):
        proven = 0
        for conn, (number,) in self.rows("SELECT id FROM theft"):
            case = theft_proof.load(conn, number)
            found = theft_proof.judge(case)
            if found.proven and not found.traced:
                self.assertEqual([who for who in case.paths if tried_with_two(case, who)], [case.thief])
                self.assertLessEqual(found.questions, 12)
                proven += 1
        self.assertGreater(proven, 5)

    def test_the_developer_page_tells_all_of_it(self):
        for conn in self.conns:
            data = developer.thefts(player.PlayerView(conn), 500)
            page = pages.developer_thefts("world", data)
            innocent = [one for one in data["thefts"] if one["harmless"]]
            self.assertEqual(len(innocent), conn.execute("SELECT COUNT(*) FROM theft_story WHERE hides IS NOT NULL").fetchone()[0])
            self.assertEqual(page.count("Harmless lie"), len(innocent))
            self.assertEqual(page.count("Came back"), conn.execute("SELECT COUNT(*) FROM theft_return").fetchone()[0])
            self.assertEqual(page.count("Also seen"), conn.execute("SELECT COUNT(*) FROM theft_stored").fetchone()[0])

    def test_the_worlds_are_sound(self):
        for seed in SEEDS:
            with contextlib.closing(open_save(self.folder / f"{seed}.save")) as store:
                self.assertEqual(check_invariants(store), [])


class SameWorld(StoreCase):
    def test_stepped_skipped_reopened_killed_and_in_both_versions(self):
        start = self.directory / "start.save"
        create_world(start, seed=31, config=often())
        found = {}
        for version, step, cut in (("python", None, False), ("python", 13 * DAY + 7 * 3600 + 11, False), ("rust", None, False),
                                   ("rust", 45 * DAY + 5, False), ("rust", 300 * DAY + 5, True)):
            if version not in VERSIONS:
                continue
            path = self.directory / f"{version}-{step}.save"
            shutil.copyfile(start, path)
            with engine(version):
                store = self.track(open_save(path))
                same_numbers(store)
                for at in range(step or 4 * YEAR, 4 * YEAR, step or 4 * YEAR):
                    if cut:
                        with contextlib.suppress(RuntimeError), power_cut():
                            advance(store, default_config(), at)
                    advance(store, default_config(), at)
                    store.close()
                    store = self.track(open_save(path))
                advance(store, default_config(), 4 * YEAR)
                found[version, step] = world_digest(store)
                for name in NEW:
                    self.assertGreater(store.conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0], 0, name)
        self.assertEqual(len(set(found.values())), 1, found)


class Older(StoreCase):
    def test_a_world_of_rules_20_goes_on_as_it_was(self):
        """The number is from the code of acc5f66."""
        config = default_config()
        config = dataclasses.replace(config, work=config.work | {"theft": RULES_20 | {"chance": 1.0}})
        for version in VERSIONS:
            path = self.directory / f"{version}.save"
            create_world(path, seed=50, config=config)
            with engine(version):
                store = self.track(open_save(path))
                advance(store, default_config(), 3 * YEAR)
            rows = [store.conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall() for table in TABLES[:5]]
            self.assertEqual(hashlib.sha256(repr(rows).encode()).hexdigest()[:16], "6810425fc919a85a")
            for name in NEW:
                self.assertEqual(store.conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone(), (0,))

    def test_the_values_that_jay_approved_after_the_first_count(self):
        """2027-01-01. Worlds of rules 20 keep what they had."""
        now = default_config().work["theft"]
        self.assertEqual(now["lies"]["talk within"], 30)
        self.assertEqual(now["fate"], {"hidden": 0.1, "taken home": 0.15, "sold": 0.45, "put back": 0.3})
        self.assertEqual(now["seen_with_buyer"], 0.8)
        self.assertEqual(now["returns"]["leaves out"], 0.5)  # Jay, after K1: the thief always does
        self.assertEqual((RULES_20["fate"]["sold"], RULES_20["seen_with_buyer"]), (0.25, 0.5))

    def test_a_save_of_schema_14_goes_on_without_the_new_tables(self):
        path = self.directory / "old.save"
        create_world(path, seed=50, config=often())
        with contextlib.closing(sqlite3.connect(path)) as conn:
            conn.executescript("".join(f"DROP TABLE {name};" for name in reversed(NEW)) + "DROP INDEX vacancy_holder; PRAGMA user_version = 14;")
        store = self.track(open_save(path))
        advance(store, default_config(), 2 * YEAR)
        self.assertGreater(store.conn.execute("SELECT COUNT(*) FROM theft").fetchone()[0], 0)
        self.assertIsNotNone(developer.thefts(player.PlayerView(store.conn)))


if __name__ == "__main__":
    unittest.main()
