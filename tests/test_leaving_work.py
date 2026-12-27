"""Leaving without another job, and choosing to retire from 60 (step A, part 1)."""
import json
from unittest import mock

from origin.config import default_config
from origin.engine import calendar, hiring, job_rules, scheduler
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.knowledge import player
from origin.store.db import SaveError, open_save
from origin.store.work import ACCEPTED, LOOKING, OUT, RESERVED, RETIRED, WORKING
from origin.world import lives
from origin.world.region import create_world
from tests.helpers import StoreCase, engine, rust_built
from tests.test_lives import some
from tests.town import COOK, Town, rules

NOBODY = {"look": [[0, 0]], "leave": [[0, 0]], "return": [[0, 0]], "return_retired": 0,
          "stop_looking": 0, "reconsider": 0, "retire": [[0, 0]],
          "seek_at_once": {"lost": 0, "left": 0, "education": 0}}
SURE = [[0, 10**6]]


class Case(StoreCase):
    def towns(self, **work):
        import dataclasses
        for reference in (False, True):
            config = rules(reference=reference, **{**NOBODY, **work})
            # Each person's own initiative fires about every ten days.
            config = dataclasses.replace(config, initiative_mean_seconds=10 * DAY,
                                         initiative_longest_mean_seconds=10 * DAY)
            town = Town(self.directory / f"{len(list(self.directory.iterdir()))}.save", config)
            self.track(town.store)
            yield town

    def sound(self, town):
        self.assertEqual(check_invariants(town.store), [])


class Leaving(Case):
    def test_someone_leaves_on_their_own_initiative_and_the_post_is_advertised(self):
        for town in self.towns(leave=SURE):
            who = town.person()
            partner = town.person(household=town.one("SELECT household_id FROM npc")[0])
            town.post(COOK, holder=who)
            town.advance(200)
            self.assertEqual(town.one("SELECT why FROM job"), (3,))
            self.assertEqual(town.one("SELECT state FROM worker"), (OUT,))
            payload, = town.one("SELECT payload FROM event WHERE kind = 'left_job'")
            self.assertEqual(set(json.loads(payload)), {"why", "reasons"})
            self.assertEqual(town.rows("SELECT npc_id FROM exposure"), [(partner,)])
            self.assertGreaterEqual(town.one("SELECT COUNT(*) FROM vacancy")[0], 1)
            self.sound(town)
            conn = player.open_read(town.store.path)
            self.addCleanup(conn.close)
            item = player.PlayerView(conn).timeline(who)[-1]
            self.assertEqual((item["kind"], item["reason"]), ("left_job", "Reason unknown"))

    def test_a_birthday_in_the_middle_of_a_page_counts_for_leaving(self):
        """At 30 someone's own moments come less often, so the next one moves and weighs more.
        What a page noted about the old moment must not silence the new one."""
        import dataclasses
        left = {}
        for reference, span in ((True, 90), (False, 1), (False, 30), (False, 90)):
            config = dataclasses.replace(
                rules(reference=reference, **NOBODY | {"leave": [[0, 0.9]]}),
                age_rates=[[0, 1, 1], [30, 0.5, 1]], initiative_mean_seconds=60 * DAY,
                page_span_seconds=span * DAY)
            town = Town(self.directory / f"{reference}{span}.save", config)
            self.track(town.store)
            for number in range(80):
                born = calendar.add_years(5 * DAY + number * DAY // 2, -30)
                town.post(COOK, holder=town.person(  # with every reason to leave
                    born=born, means=5, beliefs=(0, 100, 50, 0, 100, 100, 50, 0, 50, 0)))
            town.advance(90)
            left[reference, span] = town.rows(
                "SELECT npc_id, ended FROM job WHERE ended IS NOT NULL ORDER BY npc_id")
        self.assertGreater(len(left[True, 90]), 5)
        for case, found in left.items():
            self.assertEqual(found, left[True, 90], case)

    def test_someone_with_a_new_job_arranged_does_not_leave_first(self):
        for town in self.towns(leave=SURE):
            who = town.person()
            town.post(COOK, holder=who)
            town.post(workplace=2)
            town.store.conn.execute("UPDATE post SET openings = 1 WHERE id = 2")
            town.put("vacancy", 1, 2, 1, -DAY, 0, 2, None, who, 90 * DAY, None)
            town.put("application", 1, who, -DAY, "public notice", "", 3, 1, 0, 0, None)
            town.put("worker", who, WORKING, -YEAR // 2, None, 1)
            town.queue(90 * DAY, hiring.STARTING, "job_start", 1)
            town.advance(89)
            self.assertEqual(town.rows("SELECT * FROM job WHERE ended IS NOT NULL"), [])

    def test_who_people_are_moves_the_chance_but_not_the_average(self):
        """Over a generated world, the average person's chance is the approved one."""
        create_world(self.directory / "w.save", seed=2026)
        store = self.track(open_save(self.directory / "w.save"))
        from origin.engine.desk import PlainDesk
        work = default_config().work
        desk, leave, retire = PlainDesk(store, work), [], []
        for npc_id, born in store.conn.execute(
                "SELECT w.npc_id, n.birth_time FROM worker w JOIN npc n ON n.id = w.npc_id"
                " WHERE w.state = ?", (WORKING,)).fetchall():
            person = desk.person(npc_id)
            leave.append(job_rules.tilt(job_rules.leaving(person, 0), work["leave_usual"]))
            if -born >= 60 * YEAR:
                retire.append(job_rules.tilt(job_rules.retiring(person, 0), work["retire_usual"]))
        for found, spread in ((leave, 0.05), (retire, 0.05)):
            mean = sum(found) / len(found)
            self.assertAlmostEqual(mean, 1, delta=0.05)
            self.assertGreater((sum((x - mean) ** 2 for x in found) / len(found)) ** 0.5, spread)


class Retiring(Case):
    def aged(self, town, years, state=WORKING):
        """Someone whose birthday, `years` old, is ten days from now."""
        born = calendar.add_years(10 * DAY, -years)
        who = town.person(born=born)
        if state == WORKING:
            town.post(COOK, holder=who)
        else:
            town.put("worker", who, state, -YEAR, None, None)
            if state == LOOKING:
                town.put("search", who, -YEAR, None, None)
                town.queue(DAY, hiring.SEEKING, "seek", who)
        if years > 60:
            town.queue(10 * DAY, scheduler.CIRCUMSTANCE, "retire", who)
        return who

    def test_it_is_considered_on_the_sixtieth_birthday_and_not_before(self):
        for years, retired in ((59, 0), (60, 1), (71, 1)):
            for town in self.towns(retire=SURE):
                who = self.aged(town, years)
                town.advance(9.9)
                self.assertEqual(town.rows("SELECT * FROM retirement"), [])
                town.advance(1)
                self.assertEqual(town.one("SELECT COUNT(*) FROM retirement"), (retired,))
                if retired:
                    self.assertEqual(town.one("SELECT why FROM job"), (4,))
                    self.assertEqual(town.one("SELECT state FROM worker"), (RETIRED,))
                    payload, = town.one("SELECT payload FROM event WHERE kind = 'retirement'")
                    self.assertIn("reasons", json.loads(payload))
                    self.assertEqual(town.rows("SELECT * FROM queue WHERE kind = 'retire'"), [])
                self.sound(town)

    def test_who_keeps_working_considers_it_again_a_year_later(self):
        for town in self.towns():
            who = self.aged(town, 60)
            town.advance(11)
            self.assertEqual(town.one("SELECT state FROM worker"), (WORKING,))
            self.assertEqual(town.rows("SELECT due_time FROM queue WHERE kind = 'retire'"),
                             [(calendar.add_years(town.one(
                                 "SELECT birth_time FROM npc WHERE id = ?", who)[0], 61),)])

    def test_someone_out_of_work_may_choose_it_too(self):
        for state in (OUT, LOOKING):
            for town in self.towns(retire=SURE):
                who = self.aged(town, 63, state)
                town.advance(11)
                self.assertEqual(town.one("SELECT state FROM worker"), (RETIRED,))
                self.assertEqual(town.rows("SELECT * FROM retirement"), [(who, 10 * DAY)])
                self.assertEqual(town.rows("SELECT 1 FROM search WHERE ended IS NULL"), [])
                self.sound(town)

    def test_a_job_that_starts_on_the_birthday_is_not_given_up_that_second(self):
        """Found at year 65 of a century: both happen at midnight."""
        for town in self.towns(retire=SURE):
            who = self.aged(town, 63, OUT)
            town.post(COOK)
            town.store.conn.execute("UPDATE post SET openings = 1")
            town.put("vacancy", 1, 1, 1, -DAY, 0, RESERVED, None, who, 10 * DAY, None)
            town.put("application", 1, who, -DAY, "public notice", "", ACCEPTED, 1, 0, 0, None)
            town.put("worker", who, OUT, -YEAR, None, 1)
            town.queue(10 * DAY, hiring.STARTING, "job_start", 1)
            town.advance(11)
            self.assertEqual(town.rows("SELECT started, ended FROM job"), [(10 * DAY, None)])
            self.assertEqual(town.rows("SELECT * FROM retirement"), [])
            self.assertEqual(town.one("SELECT COUNT(*) FROM queue WHERE kind = 'retire'"), (1,))
            self.sound(town)

    def test_a_retired_person_who_looks_again_considers_it_again_but_is_retired_once(self):
        for town in self.towns(return_retired=10**6, retire=SURE):
            who = self.aged(town, 63, RETIRED)
            town.store.conn.execute("DELETE FROM queue WHERE kind = 'retire'")
            town.put("retirement", who, -YEAR // 2)
            town.store.conn.execute("UPDATE worker SET since = ?", (-YEAR // 2,))
            town.advance(9)
            self.assertEqual(town.one("SELECT state FROM worker"), (LOOKING,))
            self.assertEqual(town.one("SELECT COUNT(*) FROM queue WHERE kind = 'retire'"), (1,))
            town.advance(1.5)
            self.assertEqual(town.rows("SELECT * FROM retirement"), [(who, -YEAR // 2)])
            self.assertEqual(town.one("SELECT result FROM search ORDER BY started"), (2,))
            self.sound(town)

    def test_nobody_below_sixty_is_ever_recorded_as_retired(self):
        for town in self.towns():
            who = town.person(age=59)
            town.post(COOK, holder=who)
            town.queue(DAY, hiring.LEAVING, "job_end", who, {"why": "retired"})
            town.advance(2)
            self.assertEqual(town.rows("SELECT * FROM retirement"), [])
            self.assertEqual(town.one("SELECT ended FROM job"), (None,))

    def test_a_job_lost_after_sixty_makes_them_consider_it(self):
        for age, state in ((61, RETIRED), (58, OUT)):
            for town in self.towns(retire=SURE):
                who = town.person(age=age)
                town.post(COOK, holder=who)
                town.queue(DAY, hiring.LEAVING, "job_end", who, {"why": "lost"})
                town.advance(2)
                self.assertEqual(town.one("SELECT why FROM job"), (2,))
                self.assertEqual(town.one("SELECT state FROM worker"), (state,))
                self.sound(town)

    def test_generated_lives_retire_from_sixty_too(self):
        for life in some(20_000):
            self.assertTrue(all((at - life.born) >= 60 * lives.YEAR - 1 for at in life.retired))
            self.assertNotIn("retired before 60", lives.problems(life))


class OrdinaryWorld(StoreCase):
    def test_the_job_market_is_read_once_in_an_advance(self):
        from origin.engine import desk, rust_page
        for version in ("python", "rust"):
            if version == "rust" and not rust_built():
                self.skipTest("the Rust part is not built")
            create_world(self.directory / f"{version}.save", seed=3)
            store = self.track(open_save(self.directory / f"{version}.save"))
            owner, name = ((rust_page, "_world") if version == "rust" else (desk.Desk, "_open"))
            real = getattr(owner, name)
            with engine(version), mock.patch.object(owner, name, autospec=True,
                                                    side_effect=real) as read:
                advance(store, default_config(), YEAR)
            self.assertEqual(read.call_count, 1)
            kinds = dict(store.conn.execute("SELECT kind, COUNT(*) FROM event WHERE sim_time > 0"
                                            " GROUP BY kind"))
            for kind in ("school_start", "school_finish", "training_start", "training_finish",
                         "left_job", "retirement", "hiring"):
                self.assertGreater(kinds.get(kind, 0), 0, kind)

    def test_everyone_who_could_retire_has_the_next_birthday_waiting(self):
        create_world(self.directory / "w.save", seed=4)
        store = self.track(open_save(self.directory / "w.save"))
        for years in (0, 2):
            advance(store, default_config(), years * YEAR)
            self.assertEqual(store.conn.execute(
                "SELECT COUNT(*) FROM worker w JOIN npc n ON n.id = w.npc_id WHERE w.state != ?"
                " AND n.birth_time < ? AND (SELECT COUNT(*) FROM queue q WHERE q.kind = 'retire'"
                " AND q.subject_id = n.id) != 1",
                (RETIRED, store.sim_time - 60 * YEAR - DAY)).fetchone()[0], 0)

    def test_a_world_from_the_first_step_is_refused_and_not_changed(self):
        path = self.directory / "w.save"
        create_world(path, seed=4)
        store = open_save(path)
        store.conn.execute("UPDATE world_policy SET rules_version = 3")
        store.close()
        before = path.read_bytes()
        with self.assertRaisesRegex(SaveError, "first step of M2B.*new world"):
            open_save(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual({file.name for file in self.directory.iterdir()
                          if "lock" not in file.name}, {"w.save"})
