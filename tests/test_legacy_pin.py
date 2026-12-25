"""The quarterly policy must keep giving the worlds it gave before M1."""
from origin.config import Config
from origin.engine import levels, lifecycle, scheduler
from origin.engine.clock import DAY, YEAR
from origin.engine.scheduler import advance
from origin.store.digest import legacy_digest
from tests.helpers import StoreCase, build_world

# Every field written out, so editing the config file cannot move the pin.
PINNED_CONFIG = Config(
    review_interval_seconds={"background": 90 * DAY, "active": 7 * DAY, "high_impact": DAY},
    quiet_decay_seconds=90 * DAY, page_size=7, page_span_seconds=30 * DAY,
    journal_enabled=True, journal_retention_seconds=7 * DAY, p_milestone=0.2, p_escalate=0.05,
    cache_mb=8, reference_period_seconds=30 * DAY)
PIN = "6736bedb5c0a6270a10e936a1475bc789829a31e68e3c2a07bb01718337aa7e6"


class LegacyPin(StoreCase):
    def test_quarterly_world_is_unchanged(self):
        store = self.new_store(cap=80, seed=3)
        ids, _, _ = build_world(store, 40)
        for number, npc_id in enumerate(ids[:6]):
            scheduler.schedule(store, due_time=(number + 1) * 40 * DAY,
                               priority=scheduler.DEMOGRAPHIC, kind="death", subject_id=npc_id,
                               payload={"reversible": number % 2 == 0})
        lifecycle.conceive(store, command_key="c", gestating_id=ids[10], other_id=ids[11],
                           expected=2, due_time=270 * DAY)
        levels.escalate(store, PINNED_CONFIG, ids[20], "high_impact", "disaster")
        advance(store, PINNED_CONFIG, YEAR)
        self.assertEqual(legacy_digest(store), PIN)
