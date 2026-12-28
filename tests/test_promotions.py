"""Rising from the initial to the experienced grade in the same post (step A, part 3)."""
import collections
import json

from origin.config import default_config
from origin.engine import job_rules
from origin.engine.clock import DAY, YEAR
from origin.engine.hiring import LEAVING
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.knowledge import player
from origin.store.db import open_save
from origin.store.work import LOOKING, WORKING
from origin.world.region import create_world
from tests.helpers import StoreCase, engine, rust_built
from tests.town import BASE, CLERK, Town, rules

SURE = {"promotion": [[2, 1]], "promotion_declined": 0}
NEVER = {"promotion": [[2, 0]], "promotion_declined": 0}
REFUSED = {"promotion": [[2, 1]], "promotion_declined": 3}


class Promotions(StoreCase):
    def hired(self, worked=0, grade=0, **work):
        """Someone who starts as a clerk on day 1 or so, after `worked` seconds as one before."""
        for version in ("plain", "fast", "rust"):
            if version == "rust" and not rust_built():
                continue
            with engine("rust" if version == "rust" else "python"):
                town = Town(self.directory / f"{version}{len(list(self.directory.iterdir()))}.save",
                            rules(seeker_bar=-100, reference=version == "plain", **work))
                self.track(town.store)
                who = town.person(state=LOOKING, skills=[(CLERK, 0, worked, 0)] if worked else ())
                town.post(CLERK, grade=grade, closes=5 * DAY)
                town.advance(40)
                self.assertEqual(town.one("SELECT state FROM worker"), (WORKING,))
                yield town, who
                self.assertEqual([check for check in check_invariants(town.store)], [])

    def waiting(self, town):
        return [due for due, in town.rows("SELECT due_time FROM queue WHERE kind = 'promotion'")]

    def test_the_offer_comes_on_a_whole_year_in_the_occupation_and_never_before_two(self):
        for worked, when in ((0, 2), (YEAR // 2, 2), (2 * YEAR, 3), (int(3.4 * YEAR), 4)):
            for town, _ in self.hired(worked, **NEVER):
                started, = town.one("SELECT started FROM job")
                self.assertEqual(self.waiting(town), [started + when * YEAR - worked])

    def test_an_accepted_offer_is_a_rise_in_the_same_post(self):
        for town, who in self.hired(**SURE):
            started, post = town.one("SELECT started, post_id FROM job")
            town.advance(2 * 365.25)
            self.assertEqual(town.rows("SELECT started, post_id, grade, experienced_at, senior_at,"
                                       " ended FROM job"),
                             [(started, post, 0, started + 2 * YEAR, None, None)])
            self.assertEqual(town.rows("SELECT e.sim_time, p.npc_id FROM event e JOIN"
                                       " event_participant p ON p.event_id = e.id"
                                       " WHERE e.kind = 'grade'"), [(started + 2 * YEAR, who)])
            self.assertEqual(self.waiting(town), [])  # the senior grade needs an open senior post

    def test_no_offer_this_year_means_another_chance_next_year(self):
        for town, _ in self.hired(**NEVER):
            started, = town.one("SELECT started FROM job")
            town.advance(2 * 365.25)
            self.assertEqual(self.waiting(town), [started + 3 * YEAR])
            self.assertEqual(town.rows("SELECT 1 FROM event WHERE kind LIKE 'promotion%'"
                                       " OR kind = 'grade'"), [])

    def test_a_person_may_decline_and_only_the_private_record_says_so(self):
        shown = []
        for work in (REFUSED, NEVER):
            for town, who in self.hired(**work):
                started, = town.one("SELECT started FROM job")
                town.advance(2 * 365.25)
                self.assertEqual(town.one("SELECT experienced_at FROM job"), (None,))
                self.assertEqual(self.waiting(town), [started + 3 * YEAR])
                declined = town.rows("SELECT payload FROM event WHERE kind = 'promotion_declined'")
                self.assertEqual(len(declined), work is REFUSED)
                if declined:
                    self.assertEqual(json.loads(declined[0][0])["years"], 2)
                conn = player.open_read(town.store.path)
                self.addCleanup(conn.close)
                view = player.PlayerView(conn)
                shown.append(json.dumps([view.timeline(who), view.profile(who), view.recent(50),
                                         view.notices(), view.overview()]))
        self.assertEqual(len(set(shown)), 1)

    def test_leaving_the_job_ends_the_wait(self):
        for town, who in self.hired(**SURE, seek_at_once={"lost": 0, "left": 0, "education": 0}):
            town.queue(DAY, LEAVING, "job_end", who, {"why": "left", "load": "test"})
            town.advance(2)
            self.assertEqual(self.waiting(town), [])

    def test_nobody_is_offered_a_rise_in_a_post_that_is_ending(self):
        for town, who in self.hired(**SURE):
            town.advance(2 * 365.25 - 60)
            town.store.conn.execute("UPDATE post SET cut_at = ?, cut_why = 1",
                                    (town.store.sim_time + 90 * DAY,))
            town.queue(90 * DAY, LEAVING, "job_end", who, {"why": "lost", "post": 1})
            town.advance(80)
            self.assertEqual(town.one("SELECT experienced_at FROM job"), (None,))
            town.advance(20)
            self.assertEqual(self.waiting(town), [])

    def test_a_job_above_the_initial_grade_has_nothing_to_wait_for(self):
        for town, _ in self.hired(3 * YEAR, grade=1, **SURE):
            self.assertEqual(self.waiting(town), [])

    def test_the_yearly_chances_give_the_two_to_six_years_of_the_generated_past(self):
        left, found = 1.0, []
        for years in range(2, 7):
            chance = job_rules.by_age(years, BASE.work["promotion"])
            found.append(left * chance)
            left *= 1 - chance
        for share, expected in zip(found, (0.125, 0.25, 0.25, 0.25, 0.125)):
            self.assertAlmostEqual(share, expected, places=3)
        self.assertEqual(left, 0)

    def test_what_someone_has_and_wants_moves_the_choice_and_nothing_else_does(self):
        poor = job_rules.declining(1, [50, 0] * 5, [], CLERK)
        rich = job_rules.declining(5, [50, 0] * 5, [], CLERK)
        eager = job_rules.declining(3, [50, 0] * 5, [(1, 1, CLERK, 100, 50)], CLERK)
        a_living = job_rules.declining(3, [0, 100] + [50, 0] * 4, [], CLERK)
        middle = job_rules.declining(3, [50, 0] * 5, [], CLERK)
        self.assertEqual(job_rules.tilt(middle), 1)
        self.assertLess(job_rules.tilt(poor), 1)
        self.assertGreater(job_rules.tilt(rich), 1)
        self.assertLess(job_rules.tilt(eager), 1)
        self.assertGreater(job_rules.tilt(a_living), 1)

    def test_a_rise_reads_as_a_promotion(self):
        from origin.web.pages import happened
        town, who = next(self.hired(**SURE))
        town.advance(2 * 365.25)
        conn = player.open_read(town.store.path)
        self.addCleanup(conn.close)
        view = player.PlayerView(conn)
        rise = view.timeline(who)[-1]
        self.assertEqual((rise["kind"], rise["detail"]),
                         ("grade", "Office clerk (experienced), Employer 1"))
        self.assertEqual(view.recent(1)[0]["detail"], rise["detail"])
        self.assertIn("Promoted: Office clerk (experienced), Employer 1",
                      happened("w", rise, viewer=who))
        self.assertEqual(view.profile(who)["job"], "Office clerk (experienced), Employer 1")


class Worlds(StoreCase):
    def test_everyone_at_the_initial_grade_has_one_date_and_the_first_year_is_spread(self):
        months, rises = collections.Counter(), 0
        for seed in (4, 5, 6):
            path = self.directory / f"{seed}.save"
            create_world(path, seed=seed)
            store = self.track(open_save(path))
            for year in (0, 1):
                advance(store, default_config(), year * YEAR)
                self.assertEqual(store.conn.execute(
                    "SELECT COUNT(*) FROM job j WHERE ended IS NULL AND (grade = 0 AND"
                    " experienced_at IS NULL AND senior_at IS NULL) != ((SELECT COUNT(*) FROM queue"
                    " WHERE kind = 'promotion' AND subject_id = j.npc_id) = 1)").fetchone()[0], 0)
            for at, worked in store.conn.execute(
                    "SELECT j.experienced_at, COALESCE((SELECT SUM(o.ended -"
                    " o.started) FROM job o WHERE o.npc_id = j.npc_id AND o.occupation ="
                    " j.occupation AND o.ended <= j.started), 0) + j.experienced_at - j.started"
                    " FROM job j WHERE j.experienced_at > 0"):
                months[at * 12 // YEAR] += 1
                rises += 1
                self.assertGreaterEqual(worked, 2 * YEAR)
        self.assertGreater(rises, 60)
        self.assertEqual(len(months), 12)
        self.assertLess(max(months.values()), 2.5 * rises / 12)
