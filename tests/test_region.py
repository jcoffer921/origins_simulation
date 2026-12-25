import pathlib
from unittest import mock

from origin.engine import calendar
from origin.engine.population import check_invariants, counts
from origin.store.digest import world_digest
from origin.store.policy import read_policy
from origin.world import region
from tests.helpers import StoreCase


class Region(StoreCase):
    def world(self, seed=11, name="w.save"):
        region.create_world(self.directory / name, seed=seed)
        from origin.store.db import open_save
        return self.track(open_save(self.directory / name))

    def rows(self, store, sql):
        return store.conn.execute(sql).fetchall()

    def test_same_seed_same_world(self):
        first, second = self.world(name="a.save"), self.world(name="b.save")
        self.assertEqual(world_digest(first), world_digest(second))
        self.assertNotEqual(world_digest(first), world_digest(self.world(seed=12, name="c.save")))

    def test_size_shape_and_policy(self):
        store = self.world()
        self.assertEqual((counts(store).living, counts(store).cap), (2000, 2600))
        self.assertEqual(self.rows(
            store, "SELECT r.name, COUNT(*) FROM npc JOIN region r ON r.id = npc.region_id"
                   " GROUP BY r.id ORDER BY r.id"),
            [("Millbrook", 1100), ("Harbour", 600), ("Fernhollow", 300)])
        self.assertEqual(self.rows(store, "SELECT COUNT(*) FROM region WHERE parent_id IS NULL"),
                         [(1,)])
        policy = read_policy(store)
        self.assertEqual((policy.scheduling, policy.preset, policy.preset_version),
                         ("event", "three-settlements", 2))
        self.assertEqual(check_invariants(store), [])

    def test_households_stay_inside_one_settlement(self):
        store = self.world()
        self.assertEqual(self.rows(
            store, "SELECT 1 FROM npc JOIN household h ON h.id = npc.household_id"
                   " WHERE h.region_id != npc.region_id"), [])

    def test_genealogy_is_coherent(self):
        store = self.world()
        births = dict(self.rows(store, "SELECT id, birth_time FROM npc"))
        home = dict(self.rows(store, "SELECT id, household_id FROM npc"))
        edges = self.rows(store, "SELECT from_id, to_id, kind FROM family_edge")
        parents = {}
        for one, two, kind in edges:
            if kind == "biological":
                self.assertTrue(18 <= calendar.age(births[one], births[two]) <= 50)
                parents.setdefault(two, set()).add(one)
            if kind == "partner":
                self.assertGreaterEqual(calendar.age(births[one], 0), 18)
                self.assertGreaterEqual(calendar.age(births[two], 0), 18)
                self.assertFalse(parents.get(one, set()) & parents.get(two, set()))
                self.assertNotIn(one, parents.get(two, set()))
        carers = {}
        for one, two, kind in edges:
            if kind != "partner":
                carers.setdefault(two, []).append(one)
        for npc_id, born in births.items():
            if calendar.age(born, 0) < 18:
                self.assertTrue(any(home[c] == home[npc_id] for c in carers.get(npc_id, [])))
        self.assertTrue(any(kind == "adoptive" for _, _, kind in edges))
        self.assertTrue(any(len(p) == 2 and calendar.age(births[c], 0) >= 18
                            for c, p in parents.items()))

    def test_ages_are_mixed_and_names_are_labels(self):
        store = self.world()
        ages = [calendar.age(row[0], 0) for row in self.rows(store, "SELECT birth_time FROM npc")]
        self.assertLess(min(ages), 5)
        self.assertGreater(max(ages), 75)
        names = self.rows(store, "SELECT given, family FROM person_name")
        self.assertEqual(len(names), 2000)
        self.assertLess(len(set(names)), 2000)  # duplicates are allowed, ids stay distinct

    def test_history_before_the_start_is_marked_generated(self):
        store = self.world()
        self.assertEqual(self.rows(store, "SELECT 1 FROM event WHERE sim_time > 0"), [])
        self.assertEqual(self.rows(
            store, "SELECT 1 FROM event e LEFT JOIN event_meta m ON m.event_id = e.id"
                   " WHERE m.origin IS NOT 'initialization'"), [])
        kinds = {row[0] for row in self.rows(store, "SELECT DISTINCT kind FROM event")}
        self.assertEqual(kinds, {"birth", "partnership", "adoption"})

    def test_a_failed_generation_leaves_no_save(self):
        with mock.patch.object(region, "_names", side_effect=RuntimeError("stop")):
            with self.assertRaises(RuntimeError):
                region.create_world(self.directory / "w.save", seed=1)
        self.assertEqual(list(self.directory.glob("w.save*")), [])

    def test_an_existing_save_is_never_replaced(self):
        (self.directory / "w.save").write_bytes(b"mine")
        with self.assertRaises(Exception):
            region.create_world(self.directory / "w.save", seed=1)
        self.assertEqual((self.directory / "w.save").read_bytes(), b"mine")

    def test_a_new_world_can_be_opened_for_writing_while_someone_reads(self):
        from origin.knowledge.player import open_read
        from origin.store.db import open_save
        region.create_world(self.directory / "w.save", seed=1)
        reader = open_read(self.directory / "w.save")
        self.addCleanup(reader.close)
        reader.execute("SELECT seed FROM world").fetchone()
        self.track(open_save(self.directory / "w.save"))

    def test_biological_parents_are_never_two_of_one_sex(self):
        for number, seed in enumerate((1, 3, 2026)):
            store = self.world(seed=seed, name=f"{number}.save")
            self.assertEqual(self.rows(
                store, "SELECT e.to_id FROM family_edge e JOIN npc n ON n.id = e.from_id"
                       " WHERE e.kind = 'biological' GROUP BY e.to_id"
                       " HAVING COUNT(*) > 2 OR COUNT(*) != COUNT(DISTINCT n.sex)"), [])

    def test_siblings_by_one_parent_are_born_a_pregnancy_apart(self):
        for number, seed in enumerate((1, 3, 2026)):
            store = self.world(seed=seed, name=f"{number}.save")
            born = {}
            for parent, when in self.rows(
                    store, "SELECT e.from_id, n.birth_time FROM family_edge e JOIN npc n"
                           " ON n.id = e.to_id WHERE e.kind = 'biological'"
                           " ORDER BY e.from_id, n.birth_time"):
                born.setdefault(parent, []).append(when)
            gaps = [later - earlier for dates in born.values()
                    for earlier, later in zip(dates, dates[1:])]
            self.assertTrue(gaps)
            self.assertGreaterEqual(min(gaps), 300 * 86_400)

    def test_nobody_adopts_a_partners_child_before_the_partnership(self):
        for number, seed in enumerate((1, 3, 2026)):
            store = self.world(seed=seed, name=f"{number}.save")
            found = self.rows(
                store, "SELECT a.since, p.since FROM family_edge a"
                       " JOIN family_edge b ON b.to_id = a.to_id AND b.kind = 'biological'"
                       " JOIN family_edge p ON p.kind = 'partner' AND"
                       " ((p.from_id = a.from_id AND p.to_id = b.from_id) OR"
                       "  (p.to_id = a.from_id AND p.from_id = b.from_id))"
                       " WHERE a.kind = 'adoptive'")
            self.assertTrue(found)
            self.assertEqual([pair for pair in found if pair[0] < pair[1]], [])
