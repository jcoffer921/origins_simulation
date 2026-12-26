"""One busy event-driven world, written against calls that M1 and M2A share.

`M1_OUTCOME` in test_page.py is what revision 31105eb makes of it. To make it again, export
that revision and run this file with its `src` on the path:

    git archive 31105eb | tar -x -C FOLDER
    PYTHONPATH=FOLDER/src py -3.14 tests/m1_scenario.py
"""
import dataclasses

from origin.config import default_config
from origin.engine import levels, lifecycle, scheduler
from origin.engine.clock import DAY, YEAR
from origin.engine.scheduler import advance
from origin.store.db import create_save
from origin.store.people import add_household, add_region

RULES = dataclasses.replace(default_config(), initiative_mean_seconds=20 * DAY,
                            chance_mean_seconds=30 * DAY, p_chance_escalate=0.3,
                            timer_event_log=True,
                            **{name: empty for name, empty in (("age_rates", ()), ("work", {}))
                               if hasattr(default_config(), name)})


def build(path, config=RULES, people=30):
    store = create_save(path, seed=11, cap=2 * people, scheduling="event", config=config)
    region = add_region(store, "Test region")
    household = add_household(store, region)
    ids = []
    for number in range(people):
        ids += lifecycle.create_person(
            store, command_key=f"seed:{number}", birth_time=-(20 + number) * YEAR, sex="f",
            region_id=region, household_id=household, traits=(1, 2, 3),
            config=config).entity_ids
    for number, npc_id in enumerate(ids[:6]):
        scheduler.schedule(store, due_time=(number + 1) * 40 * DAY,
                           priority=scheduler.DEMOGRAPHIC, kind="death", subject_id=npc_id,
                           payload={"reversible": number % 2 == 0})
    lifecycle.conceive(store, command_key="c", gestating_id=ids[10], other_id=ids[11],
                       expected=2, due_time=270 * DAY)
    levels.escalate(store, config, ids[20], "high_impact", "disaster")
    return store, ids


def play(path, config=RULES):
    store, ids = build(path, config)
    advance(store, config, 40 * DAY + 3600)
    lifecycle.restore_death(store, command_key="back", npc_id=ids[0], config=config)
    advance(store, config, 2 * YEAR)
    return store


if __name__ == "__main__":
    import importlib.util
    import json
    import pathlib
    import tempfile

    found = pathlib.Path(__file__).resolve().parents[1] / "src/origin/bench/outcome.py"
    spec = importlib.util.spec_from_file_location("outcome", found)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory() as folder:
        store = play(pathlib.Path(folder) / "m1.save")
        print(store.conn.execute("SELECT kind, COUNT(*) FROM event GROUP BY 1").fetchall())
        print(json.dumps(module.outcome(store.conn), indent=4))
        store.close()
