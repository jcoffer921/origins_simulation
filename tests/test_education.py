"""School, choosing to train, courses with places, and what follows them (step A, part 1)."""
import dataclasses

from origin.config import default_config
from origin.engine import calendar, education, hiring, lifecycle
from origin.engine.clock import DAY, YEAR
from origin.engine.occupations import OCCUPATIONS, study
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.knowledge import player
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.store.work import LOOKING, OUT
from origin.world.region import create_world
from tests.helpers import StoreCase
from tests.town import ELECTRICIAN, NURSE, PHYSICIAN, Town, rules

ALWAYS = {"school_leave": [[10, 0], [11, 0], [12, 1]], "trained": 1, "train_at_once": 1,
          "training_finished": 1, "seek_at_once": {"lost": 1, "left": 1, "education": 1}}


def day(year, month, date):
    return calendar.to_time(calendar.EPOCH.replace(year, month, date))


class Schooling(StoreCase):
    def towns(self, **work):
        for reference in (False, True):
            town = Town(self.directory / f"{reference}{len(list(self.directory.iterdir()))}.save",
                        rules(reference=reference, **{**ALWAYS, **work}))
            self.track(town.store)
            yield town

    def until(self, town, moment):
        advance(town.store, town.config, moment)
        self.assertEqual(check_invariants(town.store), [])

    def kinds(self, town, who):
        return [(kind, calendar.to_date(at).isoformat()) for kind, at in town.rows(
            "SELECT e.kind, e.sim_time FROM event e JOIN event_participant p ON p.event_id = e.id"
            " WHERE p.npc_id = ? AND e.kind != 'birth' ORDER BY e.id", who)]

    def test_a_whole_schooling_from_the_first_day_to_a_qualification(self):
        for town in self.towns():
            who = town.person(born=day(2020, 3, 1))
            town.course(NURSE, 1)
            town.queue(calendar.first_day(2026) * DAY, hiring.STARTING, "school_start", who)
            self.until(town, 17 * YEAR)
            found = self.kinds(town, who)
            self.assertEqual(found[:5], [
                ("school_start", "2026-09-01"), ("high_school_start", "2034-09-01"),
                ("school_finish", "2038-06-30"),
                ("training_start", "2038-09-01"), ("training_finish", "2041-06-28")])
            self.assertEqual(town.rows("SELECT occupation, completed FROM education"),
                             [(0, 1), (NURSE, 1)])
            self.assertEqual(town.one("SELECT occupation, taught, worked, qualified FROM"
                                      " proficiency"), (NURSE, 32, 0, 1))
            self.assertEqual(town.one("SELECT started FROM search"), (day(2041, 6, 28),))
            self.assertEqual(town.rows("SELECT * FROM applicant"), [])

    def test_pupils_leave_after_ten_eleven_or_twelve_years(self):
        """Before twelve years it is dropping out, and is saved as school not completed."""
        for shares, year in (([1, 0, 1], 2026), ([0, 1, 1], 2027), ([0, 0, 1], 2028)):
            for town in self.towns(trained=0, school_leave=[
                    [10 + n, share] for n, share in enumerate(shares)]):
                who = town.person(born=day(2010, 3, 1))
                town.pupil(who, 2016)
                self.until(town, 4 * YEAR)
                self.assertEqual(self.kinds(town, who)[0],
                                 ("school_finish" if year == 2028 else "school_leave",
                                  calendar.to_date(calendar.last_day(year) * DAY).isoformat()))
                self.assertEqual(town.one("SELECT completed FROM education"), (year == 2028,))
                self.assertEqual(town.one("SELECT state FROM worker"), (LOOKING,))

    def test_high_school_begins_with_the_ninth_school_year(self):
        for town in self.towns():
            who, gone = town.person(born=day(2020, 3, 1)), town.person(born=day(2020, 3, 1))
            for child in (who, gone):
                town.queue(calendar.first_day(2026) * DAY, hiring.STARTING, "school_start", child)
            self.until(town, day(2034, 8, 31))
            self.assertEqual(self.kinds(town, who), [("school_start", "2026-09-01")])
            lifecycle.record_death(town.store, command_key="d", npc_id=gone, reversible=False,
                                   config=town.config)
            advance(town.store, town.config, day(2034, 9, 2))
            self.assertEqual(self.kinds(town, who)[1:], [("high_school_start", "2034-09-01")])
            self.assertNotIn("high_school_start", dict(self.kinds(town, gone)))

    def test_about_one_in_ten_leaves_before_twelve_years(self):
        """The game value (Jay, 2026-12-27). The same table makes the generated past."""
        stays = 1.0
        for _, share in default_config().work["school_leave"][:-1]:
            stays *= 1 - share
        self.assertAlmostEqual(1 - stays, 0.10)
        self.assertEqual(default_config().work["school_leave"][-1], [12, 1])

    def test_a_leaver_of_fifteen_counts_as_without_work_only_from_sixteen(self):
        for town in self.towns(trained=0, school_leave=[[10, 1], [11, 1], [12, 1]]):
            who = town.person(born=day(2010, 8, 20))
            town.pupil(who, 2016)
            self.until(town, day(2026, 8, 20) - 1)
            self.assertEqual(town.rows("SELECT * FROM worker"), [])
            self.until(town, day(2026, 8, 20))
            self.assertEqual(town.one("SELECT state, since FROM worker"),
                             (LOOKING, day(2026, 8, 20)))

    def test_someone_may_train_a_year_later(self):
        for town in self.towns(train_at_once=0):
            who = town.person(born=day(2008, 3, 1))
            town.course(NURSE, 1)
            town.pupil(who, 2014)
            self.until(town, day(2027, 12, 1))
            self.assertEqual([k for k in self.kinds(town, who) if k[0] == "training_start"],
                             [("training_start", "2027-09-01")])
            self.assertEqual(town.rows("SELECT * FROM worker"), [])

    def test_places_go_to_the_best_and_the_refused_choose_again(self):
        """One place in each of two courses, three people: every refusal is a dated row."""
        for town in self.towns():
            people = [town.person(born=day(2008, 3, n)) for n in range(1, 4)]
            town.course(NURSE, 1)
            town.course(PHYSICIAN, 1)
            for who in people:
                town.pupil(who, 2014)
            self.until(town, day(2026, 12, 1))
            started = town.rows("SELECT npc_id, occupation FROM education WHERE occupation > 0")
            self.assertEqual({row[1] for row in started}, {NURSE, PHYSICIAN})
            left, = set(people) - {row[0] for row in started}
            refusals = town.rows("SELECT npc_id, refused_at, occupation FROM training_refusal")
            self.assertIn(left, {row[0] for row in refusals})
            self.assertEqual({row[1] for row in refusals}, {day(2026, 8, 1)})
            self.assertEqual(town.rows("SELECT npc_id, state, since FROM worker"),
                             [(left, LOOKING, day(2026, 8, 1))])
            for npc_id, _, occupation in refusals:  # nobody better was passed over
                taken = next(who for who, work in started if work == occupation)
                points = [education.standing(town.store.seed, who, 12, occupation)
                          for who in (taken, npc_id)]
                self.assertGreaterEqual(*points)

    def test_equal_applicants_are_settled_by_a_draw_for_that_place_and_year(self):
        from unittest import mock
        winners = set()
        for seed in range(8):
            town = Town(self.directory / f"tie{seed}.save", rules(**ALWAYS), seed=seed)
            self.track(town.store)
            people = [town.person(born=day(2008, 3, 1)) for _ in range(2)]
            town.course(NURSE, 1)
            for who in people:
                town.pupil(who, 2014)
            with mock.patch.object(education, "standing", lambda *_: 50):
                self.until(town, day(2026, 12, 1))
            winners.add(town.one("SELECT npc_id FROM education WHERE occupation > 0")[0]
                        - people[0])
        self.assertEqual(winners, {0, 1})

    def test_with_no_course_in_reach_nobody_waits_for_one(self):
        for town in self.towns():
            who = town.person(born=day(2008, 3, 1))
            town.pupil(who, 2014)
            self.until(town, day(2026, 7, 1))
            self.assertEqual(town.one("SELECT state FROM worker"), (LOOKING,))

    def test_a_dropout_may_choose_a_trade_or_a_program_but_not_college(self):
        for town in self.towns(school_leave=[[10, 1], [11, 1], [12, 1]]):
            people = [town.person(born=day(2009, 3, n)) for n in range(1, 4)]
            town.course(NURSE, 5)
            town.course(ELECTRICIAN, 2)
            for who in people:
                town.pupil(who, 2016)
            self.until(town, day(2026, 12, 1))
            self.assertEqual(town.rows("SELECT DISTINCT occupation, COUNT(*) FROM education"
                                       " WHERE occupation > 0"), [(ELECTRICIAN, 2)])
            self.assertEqual(town.rows("SELECT occupation FROM training_refusal"), [(ELECTRICIAN,)])
            self.assertEqual(town.one("SELECT COUNT(*) FROM worker"), (1,))

    def test_a_dropout_with_only_college_in_reach_turns_to_work_at_once(self):
        for town in self.towns(school_leave=[[10, 1], [11, 1], [12, 1]]):
            who = town.person(born=day(2009, 3, 1))
            town.course(NURSE, 5)
            town.pupil(who, 2016)
            self.until(town, day(2026, 7, 1))
            self.assertEqual(town.rows("SELECT * FROM applicant"), [])
            self.assertEqual(town.one("SELECT state FROM worker"), (LOOKING,))

    def test_leaving_training_early_gives_skill_but_no_qualification(self):
        for town in self.towns(training_finished=0, seek_at_once={
                "lost": 0, "left": 0, "education": 0}):
            who = town.person(born=day(2008, 3, 1), beliefs=(50, 0, 0, 100, 50, 0, 50, 0, 50, 0))
            town.course(NURSE, 1)
            town.pupil(who, 2014)
            self.until(town, 4 * YEAR)
            self.assertEqual(self.kinds(town, who)[-1][0], "training_leave")
            occupation, taught, worked, qualified = town.one(
                "SELECT occupation, taught, worked, qualified FROM proficiency")
            self.assertEqual((occupation, worked, qualified), (NURSE, 0, 0))
            self.assertTrue(0 < taught < 20)
            self.assertEqual(town.one("SELECT state FROM worker"), (OUT,))

    def test_choices_are_private_and_their_reasons_kept(self):
        town = next(self.towns())
        who = town.person(born=day(2008, 3, 1), means=5,
                          beliefs=(50, 0, 100, 100, 50, 0, 50, 0, 50, 0))
        town.course(NURSE, 1)
        town.pupil(who, 2014)
        self.until(town, day(2026, 12, 1))
        payload, = town.one("SELECT payload FROM event WHERE kind = 'school_finish'")
        self.assertIn('"next": "training"', payload)
        self.assertIn("6:40", payload)  # belief about learning
        conn = player.open_read(town.store.path)
        self.addCleanup(conn.close)
        view = player.PlayerView(conn)
        self.assertEqual([(i["kind"], i["detail"], i["reason"]) for i in view.timeline(who)][3:], [
            ("school_finish", None, None), ("training_start", "college: nursing", None)])
        self.assertEqual(view.profile(who)["school"], "In college: nursing")
        self.assertNotIn("6:40", repr(view.timeline(who)))

    def test_the_dead_neither_start_nor_finish(self):
        for town in self.towns():
            who = town.person(born=day(2008, 3, 1))
            town.pupil(who, 2014)
            lifecycle.record_death(town.store, command_key="d", npc_id=who, reversible=False,
                                   config=town.config)
            advance(town.store, town.config, YEAR)
            self.assertEqual(town.rows("SELECT ended FROM education"), [(None,)])
            self.assertEqual(town.rows("SELECT * FROM worker"), [])


class Worlds(StoreCase):
    def world(self, name="w.save", seed=2026):
        create_world(self.directory / name, seed=seed)
        return self.track(open_save(self.directory / name))

    def test_everyone_young_has_the_next_step_waiting(self):
        store = self.world()
        one = lambda sql: store.conn.execute(sql).fetchone()[0]  # noqa: E731
        self.assertEqual(one(
            "SELECT COUNT(*) FROM npc n WHERE NOT EXISTS (SELECT 1 FROM worker w WHERE w.npc_id ="
            " n.id) AND NOT EXISTS (SELECT 1 FROM applicant a WHERE a.npc_id = n.id) AND NOT EXISTS"
            " (SELECT 1 FROM queue q WHERE q.subject_id = n.id AND q.kind IN"
            " ('school_start', 'school_year', 'training_end'))"), 0)
        ninth = calendar.first_day(calendar.EPOCH.year - 8) * DAY  # it began eight years before
        self.assertEqual(one(
            "SELECT COUNT(*) FROM education e WHERE occupation = 0 AND ended IS NULL AND"
            f" (started >= {ninth}) != EXISTS (SELECT 1 FROM queue q WHERE q.subject_id = e.npc_id"
            " AND q.kind = 'high_school_start')"), 0)
        self.assertEqual(one("SELECT COUNT(*) FROM applicant a JOIN worker w"
                             " ON w.npc_id = a.npc_id"), 0)
        self.assertEqual(one("SELECT COUNT(*) FROM queue WHERE kind = 'intake'"), 1)
        # Every course that the region has work for has a place each year, and never a queue of
        # places waiting: 1.2 times what the last ten generated years took in, rounded up.
        places = dict(store.conn.execute("SELECT occupation, places FROM course"))
        taken = dict(store.conn.execute("SELECT occupation, COUNT(*) FROM education WHERE"
                                        " occupation > 0 AND started >= ? GROUP BY 1", (-10 * YEAR,)))
        self.assertGreater(len(places), 20)
        for occupation, number in places.items():
            self.assertTrue(OCCUPATIONS[occupation].training)
            self.assertEqual(number, max(1, -(-taken.get(occupation, 0) * 12 // 100)))

    def test_ten_years_of_children_growing_up(self):
        store = self.world()
        children = [row[0] for row in store.conn.execute(
            "SELECT id FROM npc WHERE birth_time > ? AND birth_time <= ?", (-17 * YEAR, -14 * YEAR))]
        advance(store, default_config(), 10 * YEAR)
        self.assertEqual(check_invariants(store), [])
        for sql, share in (("occupation = 0 AND ended IS NOT NULL", 1), ("occupation > 0", 0.4)):
            found = {row[0] for row in store.conn.execute(
                f"SELECT npc_id FROM education WHERE {sql}")}
            self.assertGreaterEqual(len(found & set(children)) / len(children), share)
        left = store.conn.execute("SELECT COUNT(*) FROM event WHERE kind = 'school_leave'"
                                  " AND sim_time > 0").fetchone()[0]
        done = store.conn.execute("SELECT COUNT(*) FROM event WHERE kind = 'school_finish'"
                                  " AND sim_time > 0").fetchone()[0]
        self.assertTrue(0.04 < left / (left + done) < 0.17, (left, done))
        studied = [study(row[0]) for row in store.conn.execute(
            "SELECT c.occupation FROM education s JOIN education c ON c.npc_id = s.npc_id"
            " WHERE s.occupation = 0 AND s.completed = 0 AND c.occupation > 0")]
        self.assertGreater(len(studied), 30)  # in the generated past and in the ten years after
        self.assertFalse([what for what in studied if what.startswith("college")])
        hired = {row[0] for row in store.conn.execute("SELECT npc_id FROM job")}
        self.assertGreater(len(hired & set(children)) / len(children), 0.2)

    def test_one_world_simple_fast_or_stepped(self):
        digests = set()
        for name, step, changes in (("a", 2 * YEAR, {}), ("b", 53 * DAY + 7, {"page_size": 333}),
                                    ("c", YEAR, {"hiring_reference": True})):
            store = self.world(f"{name}.save", seed=8)
            config = dataclasses.replace(default_config(), **changes)
            while store.sim_time < 2 * YEAR:
                advance(store, config, min(2 * YEAR, store.sim_time + step))
            digests.add(world_digest(store))
        self.assertEqual(len(digests), 1)

    def test_identity_changes_no_choice(self):
        """The same world with every sex swapped: the same school, training, work and retirement."""
        found = []
        for swap in (False, True):
            store = self.world(f"{swap}.save", seed=9)
            if swap:
                store.conn.execute("UPDATE npc SET sex = CASE sex WHEN 'f' THEN 'm' ELSE 'f' END")
            advance(store, default_config(), 2 * YEAR)
            found.append([store.conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall()
                          for table in ("education", "training_refusal", "job", "retirement")])
        self.assertEqual(*found)
