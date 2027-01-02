"""Friends: invitations, regular meetings, groups, gatherings and drifting apart (step 3 of
docs/superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md)."""
import collections
import contextlib
import dataclasses
import pathlib
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from origin.config import default_config
from origin.engine import calendar, friends, social
from origin.engine.clock import DAY, YEAR
from origin.engine.friends import Stand, later
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.knowledge import player
from origin.store import encounters
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.world import lines
from origin.world.region import BEFORE_HOURS, create_world
from tests.helpers import StoreCase, engine, rust_built

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSIONS = ("python", "rust") if rust_built() else ("python",)
SEED, YEARS = 11, 4
RULES = default_config().social["friends"]
MONTH = 30 * DAY
TABLES = ("bond", "regular", "regular_member", "meeting", "gathering", "gathering_day", "gathering_guest", "friend_due")
# Worlds of 5cb7a91 (rules 21) keep their own settings. Seed 11, two and a half years, from that code.
BEFORE_FRIENDS = "06d35729b0f54426c846d55833044472188eac66f810413b95f4b506fc9976ad"
# Worlds of b2edcce, whose friends only met. The same, from that code, with all about friends.
BEFORE_MEETINGS = "371ee3578dd9a21eefe5325903ee8831ab4086e9fd36782f306fb284885b24a4"
# Worlds of the first trial of help and arguments when friends meet (2027-01-02), before they could make up first.
BEFORE_MAKING_UP = "f72255edcd68eac98edd118d36f70a3b7312bc29dae87343ac55f5c29171a6f8"
KILLED = """
import os, pathlib, sys
from origin.config import default_config
from origin.engine import friends
from origin.engine.scheduler import advance
from origin.store.db import open_save
real, calls = friends.Friends.save, []
def dying(self, until):
    real(self, until)
    calls.append(1)
    if len(calls) == int(sys.argv[2]):
        os._exit(9)
friends.Friends.save = dying
advance(open_save(pathlib.Path(sys.argv[1])), default_config(), int(sys.argv[3]))
"""


class Slowly(unittest.TestCase):
    """Feelings are worked out from the last real change and the date."""

    def test_together_they_grow_one_to_two_points_a_month_at_first_then_less(self):
        start = Stand(50, 50, (55, 55), (55, 55))
        found = [later(RULES, start, 0, months, together=True, aims=(90, 90)).fond[0] for months in (0, 6, 12, 60, 120)]
        self.assertEqual(found, sorted(found))
        self.assertTrue(1 <= (found[1] - found[0]) / 6 <= 2, found)
        self.assertLess(found[4] - found[3], found[1] - found[0])
        self.assertLessEqual(found[4], 90)

    def test_apart_affection_falls_to_half_of_its_highest_and_no_lower(self):
        start = Stand(80, 90, (80, 30), (84, 70))
        found = later(RULES, start, 0, 1200)
        self.assertEqual(found.fond, (42, 30))  # the other is below its floor already, and never rises by itself
        self.assertEqual(found.known, 27)
        self.assertLess(later(RULES, start, 0, 12).fond[0], 80)

    def test_whoever_sees_the_other_anyway_does_not_forget_them(self):
        start = Stand(50, 50, (70, 70), (70, 70))
        found = later(RULES, start, 60, 0)
        self.assertEqual(found.fond, (70, 70))
        self.assertTrue(50 < found.known <= 60)

    def test_the_most_they_ever_knew_each_other_is_kept_even_if_it_was_in_between(self):
        found = later(RULES, Stand(40, 40, (50, 50), (50, 50)), 60, 24)
        self.assertGreater(found.most_known, 50)
        self.assertLess(found.known, found.most_known)

    def test_who_is_hurt_does_not_grow_fonder(self):
        found = later(RULES, Stand(50, 50, (50, 50), (50, 50)), 0, 24, together=True, aims=(90, 90), hurt=(True, False))
        self.assertEqual(found.fond[0], 50)
        self.assertGreater(found.fond[1], 60)

    def test_how_many_friends_somebody_wants(self):
        found = collections.Counter(min(5, max(1, friends.wanted(3, who, RULES))) if friends.wanted(3, who, RULES) else 0
                                    for who in range(20_000))
        self.assertAlmostEqual(found[0] / 20_000, 0.08, 1)
        self.assertAlmostEqual(found[5] / 20_000, 0.39, 1)


class Worlds(StoreCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(folder.cleanup)
        cls.kept = pathlib.Path(folder.name)
        create_world(cls.kept / "start.save", seed=SEED)
        shutil.copyfile(cls.kept / "start.save", cls.kept / "whole.save")
        with contextlib.closing(open_save(cls.kept / "whole.save")) as store:
            advance(store, default_config(), YEARS * YEAR)
            cls.whole = world_digest(store)
            assert check_invariants(store) == []

    def world(self, name="start"):
        path = self.directory / f"{len(list(self.directory.iterdir()))}.save"
        shutil.copyfile(self.kept / f"{name}.save", path)
        return self.track(open_save(path))

    def ages(self, conn):
        born = dict(conn.execute("SELECT id, birth_time FROM npc"))
        return lambda who, at: calendar.age(born[who], at)

    def relatives(self, conn):
        houses, parents = dict(conn.execute("SELECT id, household_id FROM npc")), collections.defaultdict(set)
        for one, two in conn.execute("SELECT from_id, to_id FROM family_edge WHERE kind IN ('biological', 'adoptive')"):
            parents[two].add(one)
        return lambda one, two: (houses[one] == houses[two] or one in parents[two] or two in parents[one]
                                 or bool(parents[one] & parents[two]))


class Start(Worlds):
    """A world begins with friendships from ties that exist."""

    def setUp(self):
        super().setUp()
        self.conn = self.world().conn
        self.pairs = self.conn.execute("SELECT one_id, two_id, known, most_known, highest_one, highest_two FROM bond").fetchall()

    def test_about_as_many_as_the_plan_expects(self):
        fond, (least, known_from) = {row[:2]: row[2] for row in self.conn.execute("SELECT from_id, to_id, affection FROM feeling")}, RULES["counts"]
        both = [1 for one, two, known, *_ in self.pairs if known >= known_from and min(fond[one, two], fond[two, one]) >= least]
        self.assertTrue(2400 < len(both) < 3600, len(both))

    def test_they_are_dated_before_the_world_and_nobody_is_related(self):
        related, age = self.relatives(self.conn), self.ages(self.conn)
        for one, two, known, most, *highest in self.pairs:
            self.assertLess(one, two)
            self.assertFalse(related(one, two))
            self.assertEqual(age(one, 0) >= 18, age(two, 0) >= 18)
            self.assertLessEqual(known, most)
            for (me, other), high in zip(((one, two), (two, one)), highest):
                fond, sore, opened = self.conn.execute("SELECT affection, resentment, open FROM feeling WHERE from_id = ? AND to_id = ?",
                                                       (me, other)).fetchone()
                self.assertLessEqual(fond, high)
                self.assertEqual((sore, opened), (0, None))  # no old quarrel is invented
        since = self.conn.execute("SELECT since, until FROM regular").fetchall()
        self.assertGreater(len(since), 100)
        self.assertTrue(all(begun < -89 * DAY and until is None for begun, until in since))

    def test_every_friendship_comes_from_a_tie_of_the_two(self):
        work = dict(self.conn.execute("SELECT npc_id, workplace_id FROM job WHERE started < 0 AND (ended IS NULL OR ended >= 0)"))
        town, near = dict(self.conn.execute("SELECT id, region_id FROM npc")), {}
        house = dict(self.conn.execute("SELECT id, household_id FROM npc"))
        for number, houses in enumerate(social._neighbors(social.draw, SEED, tuple(self.conn.execute("SELECT id, region_id FROM household")))):
            near |= dict.fromkeys(houses, number)
        began = {who: calendar.school_begins(calendar.to_date(born)) for who, born in self.conn.execute("SELECT id, birth_time FROM npc")}
        groups = collections.defaultdict(set)
        for number, who in self.conn.execute("SELECT regular_id, npc_id FROM regular_member"):
            groups[who].add(number)
        school, mixed = self.school_towns(town, began), 0
        for one, two, *_ in self.pairs:
            classmates = school[one] == school[two] and abs(began[one] - began[two]) <= 1
            mixed += classmates and town[one] != town[two]
            self.assertTrue(work.get(one, one) == work.get(two, two) or near[house[one]] == near[house[two]]
                            or classmates or groups[one] & groups[two])
        self.assertGreater(mixed, 10)

    def school_towns(self, town, began):
        """Where everybody goes to school at the start, or went last. Fairmont's pupils go to Millbrook from grade 6."""
        towns = {name: number for number, name in self.conn.execute("SELECT id, name FROM region")}
        return {who: towns["Millbrook"] if home == towns["Fairmont"] and began[who] <= 2020 else home for who, home in town.items()}

    def test_an_older_recipe_and_a_world_without_social_life_have_none(self):
        create_world(self.directory / "old.save", seed=5, preset=BEFORE_HOURS)
        create_world(self.directory / "off.save", seed=5, social=False)
        for name in ("old", "off"):
            conn = self.track(open_save(self.directory / f"{name}.save")).conn
            self.assertEqual([conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] for table in TABLES], [0] * len(TABLES))


class Lived(Worlds):
    def setUp(self):
        super().setUp()
        self.conn = self.world("whole").conn
        self.age, self.related = self.ages(self.conn), self.relatives(self.conn)
        self.sides = collections.defaultdict(list)
        for number, who in self.conn.execute("SELECT encounter_id, npc_id FROM encounter_side ORDER BY encounter_id, role"):
            self.sides[number].append(who)
        self.acts = {number: (at, lines.ACTS[act], lines.ANSWERS[answer], follows) for number, at, act, answer, follows in
                     self.conn.execute("SELECT id, at, act, answer, follows FROM encounter")}

    def of(self, act):
        return {number: row for number, row in self.acts.items() if row[1] == act}

    def test_all_of_it_happens(self):
        for table in TABLES:
            self.assertGreater(self.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0], 0, table)
        self.assertEqual({row[2] for row in self.of("invite").values()}, {"accepted", "refused", "put off"})
        sizes = collections.Counter(self.conn.execute("SELECT COUNT(*) FROM regular_member WHERE left_at IS NULL GROUP BY regular_id"))
        self.assertGreater(sum(count for (size,), count in sizes.items() if size >= 3), 5)
        self.assertLessEqual(max(size for size, in sizes), friends.MOST)

    def test_who_meets_whom(self):
        """From 13 on, adults with adults and the young with the young, and never relatives."""
        for act in ("invite", "ask why"):
            for number, (at, *_) in self.of(act).items():
                one, two = self.sides[number]
                self.assertEqual(self.age(one, at) >= 18, self.age(two, at) >= 18)
                self.assertGreaterEqual(min(self.age(one, at), self.age(two, at)), 13)
                self.assertFalse(self.related(one, two))

    def test_a_meeting_follows_an_accepted_invitation_and_only_that(self):
        met = self.of("meet")
        self.assertGreater(len(met), 100)
        for number, (at, _, _, follows) in met.items():
            asked, act, answer, _ = self.acts[follows]
            self.assertEqual((act, answer, set(self.sides[follows])), ("invite", "accepted", set(self.sides[number])))
            self.assertTrue(0 < at - asked <= 14 * DAY)
        self.assertEqual({number for number, in self.conn.execute("SELECT encounter_id FROM meeting")}, set(met))

    def test_nobody_else_ever_sees_any_of_it(self):
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM encounter WHERE place IS NOT NULL AND act IN (?, ?, ?)", [
            lines.ACTS.index(act) for act in ("invite", "meet", "ask why")]).fetchone(), (0,))

    def test_places_are_open_and_no_tavern_is_for_the_young(self):
        kinds = dict(self.conn.execute("SELECT workplace_id, kind FROM workplace_kind"))
        there = [(number, place, self.acts[number][0], self.sides[number]) for number, place in self.conn.execute(
            "SELECT encounter_id, place FROM meeting WHERE place IS NOT NULL")]
        self.assertGreater(len(there), 50)
        for _, place, at, people in there:
            self.assertIn(kinds[place], ("cafe", "bakery", "diner", "evening restaurant", "tavern"))
            if min(self.age(who, at) for who in people) < 18:
                self.assertNotIn(kinds[place], friends._ALONE_FROM)

    def test_somebody_who_stopped_has_a_reason_and_whoever_is_left_over_has_none(self):
        over = self.conn.execute("SELECT r.id, r.until, m.npc_id, m.left_at, m.why FROM regular r JOIN regular_member m ON m.regular_id = r.id"
                                 " WHERE r.until IS NOT NULL").fetchall()
        groups = collections.defaultdict(list)
        for number, until, who, left, why in over:
            self.assertIsNotNone(left)
            if left == until:
                groups[number].append(why)
        self.assertGreater(len(groups), 20)
        for whys in groups.values():
            self.assertEqual(sorted(why is None for why in whys), [False, True])
        later = 0
        for quarrel, left in self.conn.execute("SELECT quarrel, left_at FROM regular_member WHERE quarrel IS NOT NULL"):
            at, act, *_ = self.acts[quarrel]
            self.assertEqual(act, "argue")
            self.assertTrue(0 <= left - at <= 29 * DAY)  # at once only if it was their second quarrel in a row
            later += left > at
        self.assertGreater(later, 20)

    def test_friends_may_make_up_at_their_next_meeting_before_anybody_stops(self):
        """Jay chose this on 2027-01-02. Whoever apologizes does so for that very quarrel, where the two meet."""
        made_up = {number: row for number, row in self.of("apologize").items() if self.conn.execute(
            "SELECT tie FROM encounter WHERE id = ?", (number,)).fetchone()[0] == encounters.TIES.index("friends")}
        next_time = 0
        for number, (at, _, _, follows) in made_up.items():
            quarreled, act, *_ = self.acts[follows]
            self.assertEqual(act, "argue")
            self.assertEqual(set(self.sides[follows]), set(self.sides[number]))
            next_time += DAY / 2 < at - quarreled <= 29 * DAY
        self.assertGreater(next_time, 50)
        # Somebody who was apologized to in time, and accepted it, seldom stops coming.
        stopped = {quarrel for quarrel, in self.conn.execute("SELECT quarrel FROM regular_member WHERE quarrel IS NOT NULL")}
        sorry = {row[3] for row in made_up.values()}
        self.assertLess(len(sorry & stopped) / len(sorry), 0.5)

    def test_enough_company_never_counts_against_a_friend_they_have(self):
        """Somebody with enough friends is slower to take up with new people, not with those friends."""
        store = self.world("whole")
        step = social.Social(store, default_config(), store.sim_time)
        step._read_facts(store.sim_time, store.sim_time)
        at, own, seen = store.sim_time, step.friends, collections.Counter()
        for me in sorted(own.of):
            if not step.memory.here(me, at) or not own._full(me, at):
                continue
            for other, fond, known, sore, _ in own.views(me, at):
                friend = own.counts(fond, known)
                no = own._says(at, me, other, 0.999999)
                if sore < 20 and no[0] == "refused":
                    self.assertEqual(no[1], "" if friend else "has enough company")
                    seen[friend] += 1
        self.assertGreater(seen[True], 100)
        self.assertGreater(seen[False], 100)

    def test_gatherings(self):
        """An adult asks at least four. Everybody decides alone, and a change of day is told to all."""
        for number, host, made, held, came in self.conn.execute("SELECT id, host_id, made, held_at, came FROM gathering"):
            self.assertGreaterEqual(self.age(host, made), 18)
            guests = self.conn.execute("SELECT npc_id, told, answer, came FROM gathering_guest WHERE gathering_id = ?", (number,)).fetchall()
            days = self.conn.execute("SELECT day FROM gathering_day WHERE gathering_id = ? ORDER BY number", (number,)).fetchall()
            self.assertGreaterEqual(len(guests), 4)
            self.assertEqual(days[-1], (held,))
            self.assertTrue(all(told == len(days) and self.age(who, made) >= 18 for who, told, *_ in guests))
            self.assertEqual(came, sum(row[3] for row in guests))

    def test_a_bond_is_symmetrical_and_both_feelings_exist(self):
        for one, two, *highest in self.conn.execute("SELECT one_id, two_id, highest_one, highest_two FROM bond").fetchall():
            for me, other, high in ((one, two, highest[0]), (two, one, highest[1])):
                row = self.conn.execute("SELECT 1 FROM feeling WHERE from_id = ? AND to_id = ?", (me, other)).fetchone()
                self.assertIsNotNone(row)

    def test_pages_say_only_the_approved_plain_facts(self):
        conn = player.open_read(self.kept / "whole.save")
        self.addCleanup(conn.close)
        view = player.PlayerView(conn)
        seen = 0
        for number, place in self.conn.execute("SELECT encounter_id, place FROM meeting ORDER BY 1 LIMIT 120").fetchall():
            for who in self.sides[number]:
                day = calendar.to_date(self.acts[number][0]).isoformat()
                found = ["".join(p if isinstance(p, str) else p["name"] for p in item["pieces"])
                         for item in view.small_moments(who) if item["date"] == day]
                found = [text for text in found if " ate together at " in text]
                if place is None:
                    self.assertEqual(found, [])
                else:
                    self.assertEqual(len(found), 1)
                    seen += 1
        self.assertGreater(seen, 50)

    def test_often_seen_together(self):
        """After three months, at a public place only, and an earlier date hides what came later."""
        conn = player.open_read(self.kept / "whole.save")
        self.addCleanup(conn.close)
        number, one, two, since, until = self.conn.execute(
            "SELECT r.id, a.npc_id, b.npc_id, r.since, r.until FROM regular r JOIN regular_member a ON a.regular_id = r.id JOIN regular_member b"
            " ON b.regular_id = r.id AND b.npc_id > a.npc_id WHERE r.place IS NOT NULL AND r.since > 0 AND r.until > r.since + ? AND"
            " (SELECT COUNT(*) FROM regular_member WHERE regular_id = r.id) = 2 ORDER BY r.id LIMIT 1", (200 * DAY,)).fetchone()

        def says(at):
            view = player.PlayerView(conn, at)
            return [(row["words"], row["last"]) for row in view.together(one) if row["person"]["id"] == view.numbers.person(two)]

        begun, over = (calendar.to_date(time).year for time in (since, until))
        self.assertEqual(says(since + 30 * DAY), [])
        self.assertEqual(says(until - DAY), [(f"Often seen together since {begun}", "")])
        words = f"Often seen together in {begun}" if begun == over else f"Often seen together, {begun} to {over}"
        self.assertEqual([row[0] for row in says(until + DAY)][:1], [words])
        private = self.conn.execute("SELECT m.npc_id FROM regular r JOIN regular_member m ON m.regular_id = r.id WHERE r.place IS NULL AND NOT EXISTS"
                                    " (SELECT 1 FROM regular_member n JOIN regular q ON q.id = n.regular_id WHERE n.npc_id = m.npc_id AND q.place"
                                    " IS NOT NULL) LIMIT 5").fetchall()
        self.assertEqual([player.PlayerView(conn).together(who) for who, in private], [[]] * 5)


class AtMeetings(Worlds):
    """Friends who meet may help each other there, or argue, by the same rule as anywhere (2027-01-02)."""

    def setUp(self):
        super().setUp()
        self.store = self.world("whole")
        find = self.find = self.store.conn.execute
        self.sides = collections.defaultdict(list)
        for number, who, why in find("SELECT encounter_id, npc_id, why FROM encounter_side ORDER BY encounter_id, role"):
            self.sides[number].append((who, encounters.why(why)[0]))
        plain = [lines.ACTS.index(act) for act in ("help", "argue", "apologize")]
        self.rows = find("SELECT id, at, act, place, inside, line, IFNULL(subject, 0) FROM encounter WHERE tie = ? AND act IN (?, ?, ?)",
                         (encounters.TIES.index("friends"), *plain)).fetchall()
        self.meets = {at: (number, place) for number, at, place in find(
            "SELECT e.id, e.at, m.place FROM meeting m JOIN encounter e ON e.id = m.encounter_id")}
        self.parties = {held: (number, host, place) for number, host, place, held in find("SELECT id, host_id, place, held_at FROM gathering")}

    def regular(self, at, people):
        """The regular meeting that both came to on that day."""
        for number, place, weekday, every, since in self.find(
                "SELECT DISTINCT r.id, r.place, weekday, every, since FROM regular r JOIN regular_member a ON a.regular_id = r.id JOIN regular_member b"
                " ON b.regular_id = r.id WHERE a.npc_id = ?1 AND b.npc_id = ?2 AND a.joined < ?3 AND b.joined < ?3 AND IFNULL(a.left_at, ?3) >= ?3"
                " AND IFNULL(b.left_at, ?3) >= ?3", (*people, at)):
            first = next(day for day in range(since // DAY, since // DAY + 7) if (day + 3) % 7 == weekday)  # day 0 was a Thursday
            if (at // DAY - first) % (7 * every) == 0 and at % DAY == since % DAY:
                return number, place
        return None

    def test_it_happens_at_each_kind_of_meeting_and_where_they_met(self):
        kinds, open_at = collections.Counter(), dict(self.find("SELECT id, IFNULL(closing_at, 1 << 60) FROM workplace"))
        for number, at, act, place, inside, line, subject in self.rows:
            people = [who for who, _ in self.sides[number]]
            if at in self.meets and {who for who, _ in self.sides[self.meets[at][0]]} == set(people):
                kind, where = "invitation", self.meets[at][1]
            elif at in self.parties:
                kind, (party, host, where) = "gathering", self.parties[at]
                there = {host, *(who for who, in self.find("SELECT npc_id FROM gathering_guest WHERE gathering_id = ? AND came = 1", (party,)))}
                self.assertLessEqual(set(people), there)
            else:
                kind, found = "regular", self.regular(at, people)
                self.assertIsNotNone(found)
                where = found[1]
            kinds[kind, lines.ACTS[act]] += 1
            # Others see it only if it was at a public place, and then exactly there.
            if where is None or open_at[where] < at or lines.SUBJECTS[subject] in lines.PRIVATE:
                self.assertEqual((place, line), (None, None))
            else:
                self.assertEqual((place, inside), (where, 1))
                self.assertIsNotNone(line)
        for kind in ("regular", "invitation", "gathering"):
            for act in ("help", "argue"):
                self.assertGreater(kinds[kind, act], 5, (kind, act))

    def test_each_has_a_real_reason(self):
        self.assertGreater(len(self.rows), 100)
        for number, _, act, *_, subject in self.rows:
            if lines.ACTS[act] == "argue":
                self.assertTrue(subject)
            else:
                self.assertTrue(self.sides[number][0][1])

    def test_only_somebody_who_counts_the_other_as_a_friend_turns_to_them(self):
        store = self.world()
        step = social.Social(store, default_config(), 0)
        step._read_facts(0, 1)
        step._load(None)
        step.coming, step.until, own = [], 1, step.friends
        pair, likes = next((pair, views) for pair in sorted(own.bonds) for stand in [own._stand(pair, 0)[0]]
                           for views in [tuple(own.counts(fond, stand.known) for fond in stand.fond)] if sum(views) == 1)
        friend = pair[likes.index(True)]
        for which in range(40):
            before = len(step.saved)
            own._at_meeting(1, pair, None, pair[0], "a test", which)
            for row in step.saved[before:]:
                found = [side for side in step.memory.rows()[0] if side[0] == row[0]]
                self.assertEqual(next(side[2] for side in found if side[1] == 0), friend)
            if step.saved:
                break
        self.assertTrue(step.saved)

    def test_a_regular_meeting_gives_about_one_moment_a_year(self):
        years = sum((min(until or YEARS * YEAR, YEARS * YEAR) - max(0, since)) / YEAR for since, until in self.find("SELECT since, until FROM regular"))
        made = [row for row in self.rows if row[1] not in self.meets and row[1] not in self.parties]
        self.assertTrue(0.3 < len(made) / years < 1, len(made) / years)  # often nothing comes of it

    def test_a_world_of_b2edcce_goes_on_exactly_as_it_was(self):
        self.goes_on({name: value for name, value in RULES.items() if name != "at meetings"}, BEFORE_MEETINGS)

    def test_a_world_of_the_first_trial_goes_on_exactly_as_it_was(self):
        """There whoever was hurt decided on the day of the quarrel whether to stop coming."""
        self.goes_on(RULES | {"at meetings": {"regular, a year": 1}}, BEFORE_MAKING_UP)

    def goes_on(self, rates, expected):
        import hashlib
        config = default_config()
        create_world(self.directory / "before.save", seed=11, config=dataclasses.replace(config, social=config.social | {"friends": rates}))
        for version in VERSIONS:
            path = self.directory / f"before-{version}.save"
            shutil.copyfile(self.directory / "before.save", path)
            store, mark = self.track(open_save(path)), hashlib.sha256()
            with engine(version):
                advance(store, config, round(1.25 * YEAR))
                advance(store, config, round(2.5 * YEAR))
            for table in ("encounter", "encounter_side", "feeling", "meeting_due", *TABLES):
                for row in store.conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2"):
                    mark.update(repr(row).encode())
            self.assertEqual(mark.hexdigest(), expected, version)


class OneWorld(Worlds):
    """However it is computed."""

    def played(self, version, step=None, reopen=False, **change):
        store, config, end = self.world(), dataclasses.replace(default_config(), **change), YEARS * YEAR
        while store.sim_time < end:
            with engine(version):
                advance(store, config, min(end, store.sim_time + (step or end)))
            if reopen:
                path = store.path
                store.close()
                store = self.track(open_save(path))
        self.assertEqual(check_invariants(store), [])
        return world_digest(store)

    def test_both_versions_skipped_stepped_paged_and_reopened(self):
        for version in VERSIONS:
            for change in ({}, {"step": 91 * DAY + 5}, {"page_size": 97}, {"step": 200 * DAY, "reopen": True}):
                with self.subTest(version=version, **change):
                    self.assertEqual(self.played(version, **change), self.whole)

    def test_after_a_crash(self):
        for version, last in zip(VERSIONS, (9, 4)):
            store = self.world()
            path = store.path
            store.close()
            import os
            code = subprocess.run([sys.executable, "-c", KILLED, str(path), str(last), str(YEARS * YEAR)], cwd=ROOT,
                                  env=os.environ | {"PYTHONPATH": str(ROOT / "src"), "ORIGIN_ENGINE": version}).returncode
            self.assertEqual(code, 9)
            store = self.track(open_save(path))
            self.assertLess(store.sim_time, YEARS * YEAR)
            with engine(version):
                advance(store, default_config(), YEARS * YEAR)
            self.assertEqual(world_digest(store), self.whole, version)

    def test_work_and_school_are_the_same_without_friends(self):
        config = default_config()
        rates = {name: value for name, value in config.social.items() if name != "friends"}
        path = self.directory / "without.save"
        create_world(path, seed=SEED, config=dataclasses.replace(config, social=rates))
        store = self.track(open_save(path))
        advance(store, config, YEARS * YEAR)
        for table in TABLES:
            self.assertEqual(store.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone(), (0,), table)
        whole = self.world("whole")
        for table in ("npc", "job", "education", "post", "vacancy", "application", "event"):
            self.assertEqual(*(one.conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall() for one in (store, whole)), table)


class Older(StoreCase):
    def test_a_world_of_rules_21_goes_on_exactly_as_it_was(self):
        import hashlib
        config = default_config()
        rates = {name: value for name, value in config.social.items() if name not in ("friends", "school_towns")}
        rates["effects"] = {act: value for act, value in rates["effects"].items() if act not in ("invite", "meet", "ask why")}
        create_world(self.directory / "start.save", seed=11, config=dataclasses.replace(config, social=rates))
        for version in VERSIONS:
            path = self.directory / f"{version}.save"
            shutil.copyfile(self.directory / "start.save", path)
            store, mark = self.track(open_save(path)), hashlib.sha256()
            with engine(version):
                advance(store, config, round(1.25 * YEAR))
                advance(store, config, round(2.5 * YEAR))
            for sql in ("SELECT id, at, act, answer, tie, place, inside, follows, mishap FROM encounter ORDER BY 1",
                        "SELECT * FROM encounter_side ORDER BY 1, 2", "SELECT * FROM feeling ORDER BY 1, 2",
                        "SELECT * FROM meeting_due ORDER BY 1, 2, 3"):
                for row in store.conn.execute(sql):
                    mark.update(repr(row).encode())
            self.assertEqual(mark.hexdigest(), BEFORE_FRIENDS, version)


if __name__ == "__main__":
    unittest.main()
