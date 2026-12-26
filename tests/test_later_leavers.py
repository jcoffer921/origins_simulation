"""People who were children when the world began: what they need by the time they leave school."""
import dataclasses

from origin.bench import jobs
from origin.config import default_config
from origin.engine import beliefs, calendar, lifecycle
from origin.engine.clock import DAY, YEAR
from origin.engine.population import check_invariants
from origin.engine.scheduler import advance
from origin.store.db import create_save
from origin.store.digest import world_digest
from origin.store.work import LOOKING
from origin.world.synthetic import generate
from tests.helpers import StoreCase
from tests.town import Town, rules


class LaterLeavers(StoreCase):
    def world(self, name, living=600):
        store = self.track(create_save(self.directory / name, seed=4, cap=2 * living,
                                       scheduling="event"))
        generate(store, living=living, dead=10, work=True)
        return store

    def without(self, store):
        return store.conn.execute(
            "SELECT n.id, n.birth_time FROM npc n WHERE n.death_time IS NULL AND NOT EXISTS"
            " (SELECT 1 FROM belief b WHERE b.npc_id = n.id) ORDER BY n.id").fetchall()

    def test_beliefs_come_on_the_thirteenth_birthday_and_not_before(self):
        store = self.world("w.save")
        children = self.without(store)
        self.assertGreater(len(children), 50)
        self.assertTrue(all(calendar.age(born, 0) < 13 for _, born in children))
        first = min(calendar.add_years(born, 13) for _, born in children)
        advance(store, default_config(), first - 1)
        self.assertEqual(self.without(store), children)
        advance(store, default_config(), first)
        self.assertEqual(len(self.without(store)), len(children) - 1)
        advance(store, default_config(), 3 * YEAR)
        self.assertEqual(self.without(store), [
            row for row in children if calendar.add_years(row[1], 13) > 3 * YEAR])

    def test_the_same_person_gets_the_same_beliefs_however_the_world_is_stepped(self):
        digests = set()
        for name, step, changes in (("a", 3 * YEAR, {}), ("b", 47 * DAY + 5, {"page_size": 333}),
                                    ("c", YEAR, {"hiring_reference": True})):
            store = self.world(f"{name}.save")
            config = dataclasses.replace(default_config(), **changes)
            while store.sim_time < 3 * YEAR:
                advance(store, config, min(3 * YEAR, store.sim_time + step))
            digests.add(world_digest(store))
        self.assertEqual(len(digests), 1)

    def test_everyone_who_leaves_school_in_ten_years_can_look_for_work(self):
        """The load that failed in year four."""
        store, config = self.world("ten.save", 800), default_config()
        children = {row[0] for row in self.without(store)}
        for year in range(10):
            jobs.schedule_entries(store, config.work)
            advance(store, config, (year + 1) * YEAR)
        self.assertEqual(check_invariants(store), [])
        entered = {row[0] for row in store.conn.execute("SELECT npc_id FROM worker")} & children
        self.assertGreater(len(entered), 20)
        for table in ("psychology", "belief", "needs", "education"):
            self.assertLessEqual(entered, {row[0] for row in store.conn.execute(
                f"SELECT npc_id FROM {table}")}, table)
        self.assertEqual(store.conn.execute(
            "SELECT COUNT(*) FROM npc n WHERE n.death_time IS NULL AND NOT EXISTS (SELECT 1 FROM"
            " household_means m WHERE m.household_id = n.household_id)").fetchone()[0], 0)

    def test_a_save_made_before_this_rule_gives_them_on_leaving_school(self):
        for reference in (False, True):
            town = Town(self.directory / f"{reference}.save", rules(
                reference=reference, seek_at_once={"lost": 1, "left": 1, "education": 1}))
            self.track(town.store)
            who = town.person(age=19)
            town.store.conn.execute("DELETE FROM belief")
            jobs.schedule_entry(town.store, who, DAY, education=[], skill=None)
            town.advance(2)
            self.assertEqual(town.one("SELECT state FROM worker"), (LOOKING,))
            self.assertEqual(town.one("SELECT * FROM belief"),
                             (who, *beliefs.drawn(town.store.seed, who)))

    def test_nobody_dead_forms_beliefs_but_someone_restored_later_has_them(self):
        store, config = self.world("d.save"), default_config()
        due, who = min((calendar.add_years(born, 13), npc_id)
                       for npc_id, born in self.without(store))
        advance(store, config, due - 1)
        lifecycle.record_death(store, command_key="death", npc_id=who, reversible=True,
                               config=config)
        advance(store, config, due + 1)
        has = "SELECT COUNT(*) FROM belief WHERE npc_id = ?"
        self.assertEqual(store.conn.execute(has, (who,)).fetchone()[0], 0)
        result = lifecycle.restore_death(store, command_key="back", npc_id=who, config=config)
        self.assertEqual(result.status, "accepted")
        self.assertEqual(store.conn.execute(has, (who,)).fetchone()[0], 1)
