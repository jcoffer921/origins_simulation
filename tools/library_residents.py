"""A still picture of real residents in the Millbrook Library, each beside their portrait.

Usage: py -3.14 tools/library_residents.py SAVE <empty folder>        (needs Edge or Chrome)

A trial, marked EXAMPLE: step 1 of docs/superpowers/specs/2026-12-30-library-residents.md. It writes library.png, four
residents and the player in the room, and twelve.png, the first twelve of the same lot beside their portraits. It works
on a copy of the save and reads only what a player's page shows. Nobody walks or talks. Where they stand is made up.

Heads: the first set (docs/design/animations/taller-hair-skin-v1.0 and taller-heads-v1.0), with waves, bob, high pony and
the hair colors from the second (docs/design/characters/walking-heads-v1.0).
"""
import base64
import contextlib
import importlib.util
import json
import pathlib
import shutil
import sys
import tempfile
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.knowledge.looks import Look  # noqa: E402
from origin.knowledge.player import PlayerView, open_read  # noqa: E402
from origin.web import library, portrait  # noqa: E402
from origin.web.library import BEARDS, SKIN_COLORS, TOWN, outfit  # noqa: E402, F401

# Feet, direction and what they are doing there. The player stands at the entrance.
PLACES = ((870, 600, "front", "photos"), (640, 575, "right", "exhibition"), (1345, 640, "back", "desk"), (420, 440, "left", "books"))
PLAYER = (740, 790)


def _module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    found = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(found)
    return found


def visitors(save: pathlib.Path, count: int) -> dict:
    """The first who may come today, read from a copy."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        copy = pathlib.Path(temp) / save.name
        for end in ("", "-wal"):
            if (one := save.with_name(save.name + end)).exists():
                shutil.copyfile(one, copy.with_name(one.name))
        with contextlib.closing(open_read(copy)) as conn:
            return library.visitors(PlayerView(conn), count)


def pictures(save: pathlib.Path, out: pathlib.Path) -> dict | None:
    acceptance, room = _module("browser_acceptance"), _module("library_phaser")
    program = next((path for path in acceptance.BROWSERS if pathlib.Path(path).exists()), None)
    if not program:
        return None
    coded = lambda data: base64.b64encode(data).decode()  # noqa: E731
    lot = visitors(save, 12)
    for one in lot["people"]:
        one["outfit"] = outfit(one["look"], one["trousers"])
        one["portrait"] = coded(portrait.draw(Look(**one.pop("look"))))
    given = {**lot, "places": PLACES, "player": PLAYER}
    out.mkdir(parents=True, exist_ok=True)
    serving = room.server(0)
    threading.Thread(target=serving.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp, \
                acceptance.browser(program, pathlib.Path(temp) / "profile") as (tools, _):
            page = acceptance.Page(tools, pathlib.Path(temp))
            tools.call("Emulation.setDeviceMetricsOverride", width=1920, height=1080, deviceScaleFactor=1, mobile=False)
            page.goto(f"http://127.0.0.1:{serving.server_address[1]}/")
            end = time.monotonic() + 30
            while not page.js("!!(window.trial && trial.ready)"):
                if time.monotonic() > end:
                    raise RuntimeError("the library did not open")
                time.sleep(0.05)
            script = pathlib.Path(__file__).with_suffix(".js").read_text("utf-8")
            whole = json.dumps(given)
            page.js("window.given = ''")
            for at in range(0, len(whole), 30_000):  # one message to the browser holds 64 KB
                page.js(f"window.given += {json.dumps(whole[at:at + 30_000])}; 0")
            reply = tools.call("Runtime.evaluate", awaitPromise=True, returnByValue=True, expression=f"({script})(JSON.parse(window.given))")
            if "exceptionDetails" in reply:
                raise RuntimeError(reply["exceptionDetails"]["exception"].get("description", "the picture failed"))
    finally:
        serving.shutdown()
        serving.server_close()
    seen = reply["result"]["value"]
    for name, data in seen.pop("pictures").items():
        (out / f"{name}.png").write_bytes(base64.b64decode(data.split(",")[1]))
    return seen


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    source, folder = map(pathlib.Path, sys.argv[1:])
    if not source.is_file():
        raise SystemExit("There is no such save.")
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit("Choose an empty folder.")
    result = pictures(source, folder)
    if result is None:
        raise SystemExit("This needs Edge or Chrome.")
    print(f"library.png and twelve.png are in {folder}. {result}")
