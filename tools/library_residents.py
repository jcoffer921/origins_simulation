"""A still picture of real residents in the Millbrook Library, each beside their portrait.

Usage: py -3.14 tools/library_residents.py SAVE <empty folder>        (needs Edge or Chrome)

A trial, marked EXAMPLE: step 1 of docs/superpowers/specs/2026-12-30-library-residents.md. It writes library.png, four
residents and the player in the room, and twelve.png, the first twelve of the same lot beside their portraits. It works
on a copy of the save and reads only what a player's page shows. Nobody walks or talks. Where they stand is made up.

Heads: the first set (docs/design/animations/taller-hair-skin-v1.0 and taller-heads-v1.0), with waves, high puff and the
hair colors from the second (docs/design/characters/walking-heads-v1.0).
"""
import base64
import csv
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

from origin.engine import calendar  # noqa: E402
from origin.engine.rng import draw  # noqa: E402
from origin.knowledge.looks import Look  # noqa: E402
from origin.knowledge.player import PlayerView, open_read  # noqa: E402
from origin.web import portrait  # noqa: E402

TOWN = "Millbrook"
ART = ROOT / "docs" / "design"
SKIN_COLORS = ART / "animations" / "taller-hair-skin-v1.0" / "skin-colors.csv"
SHEETS = {"body": "animations/taller-walk-v1.0/body.webp", "head": "animations/taller-walk-v1.0/head.webp",
          "skin": "animations/taller-hair-skin-v1.0/skin-layer.webp", "hair": "animations/taller-hair-skin-v1.0/hair-layer.webp",
          "beard": "animations/taller-heads-v1.0/facial-hair.webp", "own": "characters/walking-heads-v1.0/hair.webp"}
FIRST = ("buzz cut", "low fade", "high top", "twists", "afro", "cornrows", "locs", "box braids", "high puff", "twin puffs",
         "curls", "side part", "bob", "waves", "high pony")  # the columns of the first set
SECOND = {"high puff": 8, "waves": 13}  # taken from the second set, and their columns there
# The twelve of the portraits, by the nearest of the four that are drawn: stubble, mustache, goatee, full beard
BEARDS = {"light stubble": 1, "heavy stubble": 1, "mustache": 2, "handlebar": 2, "chin puff": 3, "goatee": 3, "circle beard": 3,
          "van dyke": 3, "chin strap": 4, "short boxed": 4, "full beard": 4, "long beard": 4}
HAIR = ("201627", "322035", "493146", "644551")
JACKET = ("542b22", "823919", "b35413", "dc7210", "f09611", "f7ae1c", "ffc537", "ffdf6c")
TROUSERS = ("1d1930", "29243f", "353256", "434474", "585886", "7373a0", "9389af", "b9a7bb")
PLAIN = ((67, 68, 116), (61, 76, 92), (107, 90, 73), (70, 62, 58), (52, 52, 70), (88, 92, 70))
# Feet, direction and what they are doing there. The player stands at the entrance.
PLACES = ((870, 600, "front", "photos"), (640, 575, "right", "exhibition"), (1345, 640, "back", "desk"), (420, 440, "left", "books"))
PLAYER = (740, 790)


def _module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    found = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(found)
    return found


def visitors(save: pathlib.Path, count: int) -> dict:
    """The first of a lot over all adults of the town, by the world's seed, the date and the person. Nothing else counts."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        copy = pathlib.Path(temp) / save.name
        for end in ("", "-wal"):
            if (one := save.with_name(save.name + end)).exists():
                shutil.copyfile(one, copy.with_name(one.name))
        conn = open_read(copy)
        try:
            view = PlayerView(conn)
            day = view.now // 86_400
            adults = [one for one in view.people(settlement=TOWN, limit=1_000_000)["people"] if one["age"] >= 18 and one["alive"]]
            adults.sort(key=lambda one: draw(view.seed, one["id"], "library visit", day))
            found = []
            for one in adults[:count]:
                page = view.profile(view.numbers.whose(one["id"]))
                studying = page["school"].startswith(("At school", "In "))
                found.append({"id": one["id"], "name": page["name"], "age": page["age"], "look": page["look"],
                              "does": page["school"] if studying else page["job"],
                              "trousers": draw(view.seed, one["id"], "library trousers", 0)})
            date = calendar.to_date(view.now)
            return {"date": f"{date:%b} {date.day}, {date.year}", "people": found}
        finally:
            conn.close()


def _hex(color) -> str:
    return "%02x%02x%02x" % tuple(color)


def _shades(keys: tuple, middle: str, color: tuple) -> dict:
    """The shading of the walking sheet, for another main color: darker towards violet, lighter towards white."""
    light = [sum(part * int(key[i:i + 2], 16) for part, i in ((0.3, 0), (0.59, 2), (0.11, 4))) for key in (middle, *keys)]
    made = {}
    for key, own in zip(keys, light[1:]):
        by = own / light[0]
        made[key] = _hex(max(0, min(255, round(main * by + deep * (1 - by) * 0.6 if by < 1 else main + (255 - main) * min(0.6, (by - 1) * 0.55))))
                         for main, deep in zip(color, (38, 20, 44)))
    return made


def outfit(look: dict, trousers: float) -> dict:
    """What the figure takes from the portrait. Trousers are drawn by lot, because a portrait has none."""
    top, *presets = csv.reader(SKIN_COLORS.read_text("utf-8").splitlines())
    natural = portrait._HAIR[look["color"]]
    whole = (natural, natural, portrait._GREY, portrait._WHITE)[look["grey"]]
    own = look["hair"] in SECOND
    return {"skin": look["skin"], "own": own, "hair": SECOND[look["hair"]] if own else FIRST.index(look["hair"]),
            "beard": BEARDS[look["beard"]] if look["beard"] else 0,
            "colors": dict(zip(top[1:], presets[look["skin"]][1:])) | dict(zip(HAIR, map(_hex, whole)))
            | _shades(JACKET, "f7ae1c", portrait._CLOTH[look["cloth"]][0]) | _shades(TROUSERS, "434474", PLAIN[int(trousers * len(PLAIN))]),
            "temples": dict(zip(HAIR, map(_hex, portrait._GREY))) if look["grey"] == 1 else None}


def pictures(save: pathlib.Path, out: pathlib.Path) -> dict | None:
    acceptance, library = _module("browser_acceptance"), _module("library_room")
    program = next((path for path in acceptance.BROWSERS if pathlib.Path(path).exists()), None)
    if not program:
        return None
    coded = lambda data: base64.b64encode(data).decode()  # noqa: E731
    lot = visitors(save, 12)
    for one in lot["people"]:
        one["outfit"] = outfit(one["look"], one["trousers"])
        one["portrait"] = coded(portrait.draw(Look(**one.pop("look"))))
    given = {**lot, "places": PLACES, "player": PLAYER, "sheets": {name: coded((ART / path).read_bytes()) for name, path in SHEETS.items()}}
    out.mkdir(parents=True, exist_ok=True)
    serving = library.server(0)
    threading.Thread(target=serving.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp, \
                acceptance.browser(program, pathlib.Path(temp) / "profile") as (tools, _):
            page = acceptance.Page(tools, pathlib.Path(temp))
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
