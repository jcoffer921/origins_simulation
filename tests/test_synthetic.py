from origin.engine.population import check_invariants, counts
from origin.engine.scheduler import advance
from origin.config import load_config
from origin.engine.clock import DAY
from origin.store import lineage
from origin.store.digest import world_digest
from origin.world.synthetic import generate
from tests.helpers import StoreCase


class Synthetic(StoreCase):
    def build(self, name="world.save", living=500, dead=500, cap=600, seed=5):
        store = self.new_store(cap=cap, seed=seed, name=name)
        return store, generate(store, living=living, dead=dead)

    def test_counts_and_invariants(self):
        store, summary = self.build()
        self.assertEqual((counts(store).living, summary.living, summary.dead), (500, 500, 500))
        self.assertEqual(check_invariants(store), [])
        self.assertEqual(summary.rows["knowledge"], 10_000)
        self.assertEqual(summary.rows["event"], 10_000)
        self.assertEqual(summary.rows["relationship"], 5_000)

    def test_has_several_generations(self):
        store, _ = self.build()
        deepest = max((depth for npc_id, in store.conn.execute(
            "SELECT id FROM npc WHERE death_time IS NULL LIMIT 100").fetchall()
            for _, depth in lineage.ancestors(store, npc_id)), default=0)
        self.assertGreaterEqual(deepest, 3)

    def test_reproducible(self):
        first, _ = self.build("a.save")
        second, _ = self.build("b.save")
        self.assertEqual(world_digest(first), world_digest(second))

    def test_refuses_population_over_cap(self):
        store = self.new_store(cap=10)
        with self.assertRaises(ValueError):
            generate(store, living=11)
        self.assertEqual(store.conn.execute("SELECT COUNT(*) FROM npc").fetchone()[0], 0)

    def test_generated_world_can_advance(self):
        store, _ = self.build(living=200, dead=0, cap=200)
        self.assertGreater(advance(store, load_config(), 100 * DAY).processed, 200)
        self.assertEqual(check_invariants(store), [])
