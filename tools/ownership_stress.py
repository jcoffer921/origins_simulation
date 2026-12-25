"""Several real processes fight over one world. Usage: py -3.14 tools/ownership_stress.py OUT_DIR

Each round starts headless commands together and kills some at random moments. Afterwards
the world must be sound and equal to one advanced straight to the same second with nobody
in the way. OUT_DIR must be new or empty. The kills depend on timing, so runs differ.
"""
import collections
import json
import os
import pathlib
import random
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.config import default_config  # noqa: E402
from origin.engine.commands import Saves  # noqa: E402
from origin.engine.population import check_invariants  # noqa: E402
from origin.engine.scheduler import advance  # noqa: E402
from origin.store.db import open_save  # noqa: E402
from origin.store.digest import world_digest  # noqa: E402

ROUNDS, SEED = 25, 2026
COMMANDS = (("advance", "--months", "60"), ("advance", "--months", "1"), ("resume",),
            ("cancel",), ("status",))


def outcome(process: subprocess.Popen, killed: bool) -> str:
    _, errors = process.communicate(timeout=300)
    if process.returncode == 0:
        return "done"
    for text, name in (("another window or program", "refused: busy"),
                       ("was interrupted", "refused: unfinished run"),
                       ("nothing unfinished", "refused: nothing unfinished"),
                       ("reload it", "refused: world changed first")):
        if text in errors:
            return name
    if killed and not errors:
        return "killed"
    raise AssertionError(f"unexpected failure: {errors}")


def main(out: pathlib.Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise SystemExit("OUT_DIR must be empty")
    saves, chance = Saves(out), random.Random(SEED)
    for name in ("fought", "calm"):
        saves.new_world(name, seed=SEED)
    counts: collections.Counter = collections.Counter()
    for _ in range(ROUNDS):
        running = []
        for _ in range(5):
            command, *rest = chance.choice(COMMANDS)
            running.append((command, subprocess.Popen(
                [sys.executable, "-m", "origin", "--saves", str(out), command, "fought", *rest],
                env=os.environ | {"PYTHONPATH": str(ROOT / "src")}, text=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)))
        time.sleep(chance.uniform(0.2, 0.9))
        victims = {id(process) for _, process in running if chance.random() < 0.4}
        for _, process in running:
            if id(process) in victims:
                process.kill()
        for command, process in running:
            counts[f"{command} {outcome(process, id(process) in victims)}"] += 1
    status = saves.status("fought")
    fought, calm = open_save(saves.path("fought")), open_save(saves.path("calm"))
    try:
        advance(calm, default_config(), fought.sim_time)
        result = {"rounds": ROUNDS, "outcomes": dict(sorted(counts.items())), "status": status,
                  "failed_checks": check_invariants(fought),
                  "same_world": world_digest(fought) == world_digest(calm)}
    finally:
        fought.close()
        calm.close()
    print(json.dumps(result, indent=2))
    if result["failed_checks"] or not result["same_world"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
