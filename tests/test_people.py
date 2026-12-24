from origin.store import journal, lineage
from origin.store.people import (LineageError, add_family_edge, add_household, add_region,
                                 insert_person)
from tests.helpers import StoreCase


class People(StoreCase):
    def setUp(self):
        super().setUp()
        self.store = self.new_store()
        self.region = add_region(self.store, "Test region")
        self.household = add_household(self.store, self.region)

    def person(self, birth_time=0, traits=(1, 2, 3)):
        return insert_person(self.store, birth_time=birth_time, sex="f", region_id=self.region,
                             household_id=self.household, traits=traits)

    def edge(self, parent, child, kind="biological"):
        add_family_edge(self.store, parent, child, kind, 0)

    def edge_count(self):
        return self.store.conn.execute("SELECT COUNT(*) FROM family_edge").fetchone()[0]

    def test_three_distinct_traits_required(self):
        for traits in ((1, 1, 2), (1, 2), (1, 2, 3, 4)):
            with self.assertRaises(ValueError):
                self.person(traits=traits)
        self.assertEqual(self.store.conn.execute("SELECT COUNT(*) FROM npc").fetchone()[0], 0)

    def test_rejects_self_parent_and_cycles(self):
        a, b, c = self.person(-300), self.person(-200), self.person(-100)
        self.edge(a, b)
        self.edge(b, c)
        for parent, child in ((a, a), (c, a)):
            with self.assertRaises(LineageError):
                self.edge(parent, child, "adoptive")
        self.assertEqual(self.edge_count(), 2)

    def test_parent_must_be_born_first(self):
        older, younger = self.person(-100), self.person(0)
        with self.assertRaises(LineageError):
            self.edge(younger, older)

    def test_partner_of_self_refused(self):
        a = self.person()
        with self.assertRaises(LineageError):
            self.edge(a, a, "partner")

    def test_shared_ancestor_counted_once(self):
        root = self.person(-400)
        left, right = self.person(-300), self.person(-300)
        cousin_a, cousin_b = self.person(-200), self.person(-200)
        child = self.person(-100)
        for parent, offspring in ((root, left), (root, right), (left, cousin_a),
                                  (right, cousin_b), (cousin_a, child), (cousin_b, child)):
            self.edge(parent, offspring)
        self.assertEqual(lineage.ancestors(self.store, child),
                         [(cousin_a, 1), (cousin_b, 1), (left, 2), (right, 2), (root, 3)])
        self.assertEqual(lineage.descendants(self.store, root)[-1], (child, 3))
        self.assertEqual(len(lineage.ancestors(self.store, child, max_depth=1)), 2)

    def test_adoptive_edge_not_in_biological_ancestry(self):
        parent, child = self.person(-100), self.person()
        self.edge(parent, child, "adoptive")
        self.assertEqual(lineage.ancestors(self.store, child), [])

    def test_ids_are_never_reused(self):
        newest = add_region(self.store, "Temporary")
        self.store.conn.execute("DELETE FROM region WHERE id = ?", (newest,))
        self.assertGreater(add_region(self.store, "Next"), newest)

    def test_journal_prune_keeps_seven_days(self):
        now = 1_000_000
        for time in (now - 604_801, now - 604_800):
            self.store.sim_time = time
            journal.record(self.store, "needs", 1, {"physical": 0.5})
        self.assertEqual(journal.prune(self.store, now, 604_800), 1)
