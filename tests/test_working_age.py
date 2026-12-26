"""Nobody looks for work, applies or starts a job before their sixteenth birthday."""
from origin.bench import jobs
from origin.config import default_config
from origin.engine import calendar, job_rules
from origin.engine.clock import DAY, YEAR
from origin.engine.hiring import LEAVING, STARTING
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.knowledge import developer
from origin.store.db import create_save, open_save
from origin.store.work import ACCEPTED, LOOKING, OFFERED, OUT, RESERVED, WORKING
from origin.world import lives
from origin.world.region import create_world
from origin.world.synthetic import generate
from tests.helpers import StoreCase
from tests.test_lives import some
from tests.town import Town, rules

AT_ONCE = {"lost": 1, "left": 1, "education": 1}
AFTER = 20  # days from the start of the world to the birthday in these cases
HOUR = 3600


def born_for(days, hour=15):
    """Someone born in the afternoon, whose sixteenth birthday is `days` days from the start."""
    return calendar.add_years(days * DAY, -16) + hour * HOUR


class Rule(StoreCase):
    def test_the_birthday_counts_from_its_first_second(self):
        born = born_for(AFTER)
        self.assertEqual(job_rules.first_working_time(born), AFTER * DAY)
        self.assertFalse(job_rules.old_enough(born, AFTER * DAY - 1))
        self.assertTrue(job_rules.old_enough(born, AFTER * DAY))

    def test_quick_and_exact_answers_agree_at_every_birthday(self):
        for day in range(-9000, 9000, 7):
            born = day * DAY + 5 * HOUR
            first = job_rules.first_working_time(born)
            self.assertEqual(calendar.age(born, first), 16)
            self.assertEqual(calendar.age(born, first - 1), 15)
            self.assertTrue(job_rules.old_enough(born, first))
            self.assertFalse(job_rules.old_enough(born, first - 1))


class Engine(StoreCase):
    def towns(self, **changes):
        for reference in (False, True):
            town = Town(self.directory / f"{reference}{len(self.stores)}.save",
                        rules(reference=reference, seek_at_once=AT_ONCE, seeker_bar=-100, **changes))
            self.stores.append(self.track(town.store))
            yield town

    def setUp(self):
        super().setUp()
        self.stores = []

    def test_a_leaver_of_fifteen_waits_for_the_birthday(self):
        for town in self.towns():
            who = town.person(born=born_for(AFTER))
            town.post(closes=60 * DAY)
            jobs.schedule_entry(town.store, who, 5 * DAY,
                                education=[[-9 * YEAR, 0, 5 * DAY, 1]], skill=None)
            town.advance(AFTER - 1)  # the first second of the day before
            self.assertEqual(town.rows("SELECT ended, completed FROM education"), [(5 * DAY, 1)])
            for moment in (town.store.sim_time, AFTER * DAY - 1):  # and its last second
                advance(town.store, town.config, moment)
                for table in ("worker", "search", "application"):
                    self.assertEqual(town.rows(f"SELECT * FROM {table}"), [], table)
                self.assertEqual(developer.work(town.store.conn, who)["gaps"], [])
            advance(town.store, town.config, AFTER * DAY)
            self.assertEqual(town.one("SELECT state, since FROM worker"), (LOOKING, AFTER * DAY))
            self.assertEqual(town.rows("SELECT started FROM search"), [(AFTER * DAY,)])
            self.assertEqual(check_invariants(town.store), [])

    def test_a_gap_starts_at_the_birthday_and_not_on_leaving_school(self):
        for town in self.towns():
            who = town.person(born=born_for(AFTER))
            jobs.schedule_entry(town.store, who, 5 * DAY,
                                education=[[-9 * YEAR, 0, 5 * DAY, 1]], skill=None)
            town.advance(AFTER + 30)
            gap, = developer.work(town.store.conn, who)["gaps"]
            self.assertEqual(gap["from"], calendar.to_date(AFTER * DAY).isoformat())

    def test_someone_already_counted_as_looking_does_nothing_until_then(self):
        """An older save can hold such a person."""
        for town in self.towns():
            who = town.person(born=born_for(AFTER), state=LOOKING)
            town.post(closes=90 * DAY)
            town.store.conn.execute("DELETE FROM queue WHERE kind = 'seek'")
            for day in (AFTER - 1, AFTER):
                town.queue(day * DAY, 45, "seek", who)
            advance(town.store, town.config, AFTER * DAY - 1)
            self.assertEqual(town.rows("SELECT * FROM application"), [])
            advance(town.store, town.config, AFTER * DAY)
            self.assertEqual(town.rows("SELECT npc_id, applied_at FROM application"),
                             [(who, AFTER * DAY)])

    def test_their_own_initiative_waits_too(self):
        from origin.engine.desk import PlainDesk
        from origin.engine.hiring import Hiring
        town = next(self.towns())
        young, old = town.person(born=born_for(1)), town.person(born=born_for(0))
        for who in (young, old):
            town.put("worker", who, OUT, 0, None, None)
        town.store.sim_time = 0
        for who in (young, old):
            for occurrence in range(60):
                Hiring(town.store, PlainDesk(town.store, town.config.work)).initiative(
                    who, occurrence, YEAR)
        self.assertEqual({row[0] for row in town.rows("SELECT npc_id FROM search")}, {old})

    def test_no_offer_is_made_accepted_or_started_before_then(self):
        for day, started in ((AFTER - 1, False), (AFTER, True)):
            for town in self.towns():  # a job accepted in an older save
                who = town.person(born=born_for(AFTER), state=LOOKING)
                town.store.conn.execute("DELETE FROM queue WHERE kind = 'seek'")
                town.post()
                town.store.conn.execute("UPDATE post SET openings = 1")
                town.put("vacancy", 1, 1, 1, -DAY, 0, RESERVED, None, who, day * DAY, None)
                town.put("application", 1, who, -DAY, "public notice", "", ACCEPTED, 1, 0, 0, None)
                town.put("worker", who, LOOKING, 0, None, 1)
                town.queue(day * DAY, STARTING, "job_start", 1)
                advance(town.store, town.config, day * DAY)
                self.assertEqual(bool(town.rows("SELECT * FROM job")), started)
                self.assertEqual(town.one("SELECT state, accepted FROM worker"),
                                 (WORKING if started else LOOKING, None))
            for town in self.towns():  # an offer waiting for an answer in an older save
                who = town.person(born=born_for(AFTER), state=LOOKING)
                town.post()
                town.put("vacancy", 1, 1, 1, -DAY, 0, 1, None, None, None, None)
                town.put("application", 1, who, -DAY, "public notice", "", OFFERED, 1, 0,
                         day * DAY, None)
                town.queue(day * DAY, 16, "reply", who)
                town.store.conn.execute("DELETE FROM queue WHERE kind = 'seek'")
                advance(town.store, town.config, day * DAY)
                self.assertEqual(town.one("SELECT accepted FROM worker"), (1 if started else None,))

    def test_an_employer_does_not_rank_anyone_younger(self):
        for day, offered in ((AFTER - 1, 0), (AFTER, 1)):
            for town in self.towns():
                who = town.person(born=born_for(AFTER), state=LOOKING)
                town.store.conn.execute("DELETE FROM queue WHERE kind = 'seek'")
                town.post(closes=day * DAY)
                town.put("application", 1, who, 0, "public notice", "", 0, None, None, None, None)
                advance(town.store, town.config, day * DAY)
                self.assertEqual(town.one("SELECT COUNT(*) FROM application WHERE state = ?",
                                          OFFERED), (offered,))


EARLY = ("SELECT n.birth_time, x.started FROM {} x JOIN npc n ON n.id = x.npc_id"
         " WHERE x.started < n.birth_time + 17 * 31557600")


class Worlds(StoreCase):
    def early(self, store):
        return {table: sum(not job_rules.old_enough(*row)
                           for row in store.conn.execute(EARLY.format(table)))
                for table in ("job", "search")} | {"worker": sum(
                    not job_rules.old_enough(*row) for row in store.conn.execute(
                        "SELECT n.birth_time, w.since FROM worker w JOIN npc n"
                        " ON n.id = w.npc_id"))}

    NOBODY = {"job": 0, "search": 0, "worker": 0}

    def test_generated_lives(self):
        found, first = some(20_000), []
        self.assertEqual([p for life in found for p in lives.problems(life)], [])
        young = [life for life in found if life.school_end is not None
                 and not job_rules.old_enough(life.born * DAY, life.school_end * DAY)]
        self.assertGreater(len(young), 100)
        for life in young:
            begins = job_rules.first_working_time(life.born * DAY) // DAY
            first += [day == begins for day in [j.start for j in life.jobs[:1]]
                      + [s[0] for s in life.searches[:1]]]
            self.assertLess(begins, 0)
        self.assertGreater(sum(first), 20)  # many look on the day itself

    def test_the_test_region(self):
        create_world(self.directory / "w.save", seed=2026)
        store = self.track(open_save(self.directory / "w.save"))
        self.assertEqual(self.early(store), self.NOBODY)
        advance(store, default_config(), YEAR)
        self.assertEqual(self.early(store), self.NOBODY)

    def test_the_benchmark_load_for_three_years(self):
        store = self.track(create_save(self.directory / "b.save", seed=4, cap=4400,
                                       scheduling="event"))
        generate(store, living=4000, dead=10, work=True)
        self.assertEqual(self.early(store), self.NOBODY)
        config = default_config()
        for year in range(3):
            jobs.schedule_departures(store, config.work, 144)
            jobs.schedule_entries(store, config.work)
            advance(store, config, (year + 1) * YEAR)
        self.assertEqual(self.early(store), self.NOBODY)
        self.assertEqual(check_invariants(store), [])
