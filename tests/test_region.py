import dataclasses
from unittest import mock

from origin.config import default_config
from origin.engine import calendar, lifecycle
from origin.engine.clock import DAY
from origin.engine.population import check_invariants, counts
from origin.store.digest import world_digest
from origin.store.people import add_family_edge
from origin.store.policy import read_policy
from origin.world import region
from tests.helpers import StoreCase, build_world


class Region(StoreCase):
    def world(self, seed=11, name="w.save", **settings):
        region.create_world(self.directory / name, seed=seed,
                            config=dataclasses.replace(default_config(), **settings))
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
            [("Millbrook", 1100), ("Fairmont", 600), ("Oakridge", 300)])
        self.assertEqual(self.rows(store, "SELECT name FROM region WHERE parent_id IS NULL"),
                         [("Crestwood County",)])
        policy = read_policy(store)
        self.assertEqual((policy.scheduling, policy.preset, policy.preset_version),
                         ("event", "three-settlements", 6))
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

    def test_ages_follow_the_life_table_in_every_settlement(self):
        """As in a population with steady births: no bulge anywhere."""
        store = self.world(seed=4)
        for name, size in region.SETTLEMENTS:
            ages = sorted(calendar.age(row[0], 0) for row in store.conn.execute(
                "SELECT birth_time FROM npc n JOIN region r ON r.id = n.region_id"
                " WHERE r.name = ?", (name,)))
            self.assertEqual(ages, region.spread(size))
        found = region.spread(2000)
        each = [sum(low <= age < high for age in found) / (high - low)
                for low, high in ((0, 18), (18, 45), (45, 65), (65, 89))]
        self.assertTrue(26 <= each[0] <= 27 and each[0] > each[1] > each[2] > each[3] > 12, each)

    def test_partners_are_at_most_nine_years_apart_and_every_child_has_a_home(self):
        for seed in (1, 2, 3):
            store = self.world(seed=seed, name=f"{seed}.save")
            gaps = [abs(one - two) for one, two in self.rows(
                store, "SELECT a.birth_time, b.birth_time FROM family_edge e JOIN npc a"
                       " ON a.id = e.from_id JOIN npc b ON b.id = e.to_id"
                       " WHERE e.kind = 'partner'")]
            self.assertGreater(len(gaps), 300)
            self.assertLess(max(gaps), 9 * 31_557_600)
            self.assertEqual(self.rows(
                store, f"SELECT 1 FROM npc n WHERE n.birth_time > {calendar.add_years(0, -18)}"
                       " AND NOT EXISTS (SELECT 1 FROM family_edge e JOIN npc p"
                       " ON p.id = e.from_id WHERE e.to_id = n.id AND e.kind != 'partner'"
                       " AND p.household_id = n.household_id)"), [])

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

    def couples(self, store):
        """(all, same-sex) partnerships."""
        return self.rows(
            store, "SELECT COUNT(*), SUM(a.sex = b.sex) FROM family_edge e"
                   " JOIN npc a ON a.id = e.from_id JOIN npc b ON b.id = e.to_id"
                   " WHERE e.kind = 'partner'")[0]

    def test_the_same_sex_share_of_couples_follows_the_saved_setting(self):
        total = same = 0
        for number, seed in enumerate((1, 3, 2026)):
            store = self.world(seed=seed, name=f"{number}.save")
            counts = self.couples(store)
            total, same = total + counts[0], same + counts[1]
        self.assertEqual(read_policy(store).settings["p_same_sex_partnership"], 0.02)
        self.assertTrue(0.01 < same / total < 0.035, (same, total))
        for name, share in (("none.save", 0.0), ("all.save", 1.0)):
            count, alike = self.couples(self.world(name=name, p_same_sex_partnership=share))
            self.assertEqual(alike, count * share)

    def test_second_parent_adoption_is_labelled_a_fixture_shortcut(self):
        store = self.world(p_same_sex_partnership=0.5)
        shortcuts = self.rows(
            store, "SELECT COUNT(*) FROM event WHERE kind = 'adoption'"
                   " AND json_extract(payload, '$.fixture_shortcut') = 'second_parent'")[0][0]
        linked = self.rows(
            store, "SELECT COUNT(DISTINCT a.to_id) FROM family_edge a JOIN family_edge b"
                   " ON b.to_id = a.to_id AND b.kind = 'biological' WHERE a.kind = 'adoptive'")
        self.assertGreater(shortcuts, 0)
        self.assertEqual(linked, [(shortcuts,)])

    def test_generated_births_are_a_pregnancy_apart_for_each_mother(self):
        self.assertEqual(region.close_births(self.world().conn), [])


class BirthSpacing(StoreCase):
    """What the spacing check must and must not object to."""

    def setUp(self):
        super().setUp()
        self.store = self.new_store()
        self.ids, self.region, self.home = build_world(self.store, 4)
        self.store.conn.execute("UPDATE npc SET sex = 'm' WHERE id = ?", (self.ids[3],))

    def child(self, day, *parents, kind="biological"):
        result = lifecycle.create_person(
            self.store, command_key=f"{day}{parents}{kind}", birth_time=day * DAY, sex="f",
            region_id=self.region, household_id=self.home, traits=(1, 2, 3))
        for parent in parents:
            add_family_edge(self.store, parent, result.entity_ids[0], kind, day * DAY)
        return result.entity_ids[0]

    def close(self):
        return region.close_births(self.store.conn)

    def test_one_mother_cannot_have_births_months_apart(self):
        first, second = self.child(-1000, self.ids[0]), self.child(-800, self.ids[0])
        self.assertEqual(self.close(), [(self.ids[0], first, second)])

    def test_births_a_pregnancy_apart_are_accepted(self):
        self.child(-1000, self.ids[0])
        self.child(-700, self.ids[0])
        self.assertEqual(self.close(), [])

    def test_a_multiple_birth_is_one_birth(self):
        mother, father = self.ids[0], self.ids[3]
        pregnancy = lifecycle.conceive(self.store, command_key="c", gestating_id=mother,
                                       other_id=father, expected=3, due_time=DAY).entity_ids[0]
        self.store.sim_time = DAY
        born = lifecycle.deliver(self.store, command_key="d", pregnancy_id=pregnancy, children=[
            lifecycle.NewChild(sex, (1, 2, 3)) for sex in "fmf"])
        self.assertEqual(len(born.entity_ids), 3)
        self.assertEqual(self.close(), [])

    def test_two_separate_births_on_one_day_are_not_a_multiple_birth(self):
        self.child(-1000, self.ids[0])
        self.child(-1000, self.ids[0], self.ids[3])
        self.assertEqual(len(self.close()), 1)

    def test_half_siblings_through_the_father_may_be_close(self):
        self.child(-1000, self.ids[0], self.ids[3])
        self.child(-990, self.ids[1], self.ids[3])
        self.assertEqual(self.close(), [])

    def test_half_siblings_through_the_mother_may_not(self):
        self.child(-1000, self.ids[0], self.ids[3])
        self.child(-900, self.ids[0])
        self.assertEqual(len(self.close()), 1)

    def test_adopted_children_and_wards_do_not_count(self):
        self.child(-1000, self.ids[0])
        self.child(-990, self.ids[0], kind="adoptive")
        self.child(-980, self.ids[0], kind="guardian")
        self.assertEqual(self.close(), [])
