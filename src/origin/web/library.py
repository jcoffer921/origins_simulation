"""The Millbrook Library: the room, who may come today, what they look like, and talking to them.

It reads only what a player's page shows, and asking follows the ordinary rules (origin.knowledge.asking). A visit is
made up by the screen. It is never saved, never a fact about anybody and never evidence.
"""
import base64
import csv
import pathlib
import tomllib

from origin.engine import calendar
from origin.engine.rng import draw
from origin.knowledge import asking
from origin.knowledge.looks import Look
from origin.knowledge.player import PlayerView
from origin.web import pages, portrait

HERE = pathlib.Path(__file__).with_name("assets") / "library"
# Everything a browser may load from /library/, with its kind. The rest of the folder is read here.
FILES = ({name: (HERE / name, "text/javascript") for name in ("game.js", "floor.js", "picture.js", "figures.js", "person.js", "visits.js", "phaser.min.js")}
         | {name: (HERE / name, "text/css") for name in ("style.css", "panel.css")}
         | {f"art/{name}.webp": (HERE / "art" / f"{name}.webp", "image/webp") for name in ("body", "head", "skin", "hair", "beard", "own")}
         | {"art/library.png": (HERE / "art" / "library.png", "image/png")})
TOWN = "Millbrook"
COMING = 60  # how many of the lot may come, one after another, before it begins again
NOTHING = "There is nothing to ask them about right now."  # accepted by Jay, 2026-12-30

SKIN_COLORS = HERE / "skin-colors.csv"
FIRST = ("buzz cut", "low fade", "high top", "twists", "afro", "cornrows", "locs", "box braids", "high puff", "twin puffs",
         "curls", "side part", "bob", "waves", "high pony")  # the columns of the first set of heads
SECOND = {"bob": 12, "waves": 13, "high pony": 14}  # taken from the second set, and their columns there
# The twelve of the portraits, by the nearest of the four that are drawn: stubble, mustache, goatee, full beard. A chin
# strap is a thin line, so it is stubble (CONFIRMED, Jay, 2026-12-31)
BEARDS = {"light stubble": 1, "heavy stubble": 1, "mustache": 2, "handlebar": 2, "chin puff": 3, "goatee": 3, "circle beard": 3,
          "van dyke": 3, "chin strap": 1, "short boxed": 4, "full beard": 4, "long beard": 4}
HAIR = ("201627", "322035", "493146", "644551")
JACKET = ("542b22", "823919", "b35413", "dc7210", "f09611", "f7ae1c", "ffc537", "ffdf6c")
TROUSERS = ("1d1930", "29243f", "353256", "434474", "585886", "7373a0", "9389af", "b9a7bb")
PLAIN = ((67, 68, 116), (61, 76, 92), (107, 90, 73), (70, 62, 58), (52, 52, 70), (88, 92, 70))


def painted() -> dict:
    """The room as it is painted, with the people in it."""
    return tomllib.loads((HERE / "library.toml").read_text("utf-8"))


def room() -> dict:
    """The room without the painted people, and where visitors stand."""
    found, empty = painted(), tomllib.loads((HERE / "empty.toml").read_text("utf-8"))
    found["thing"] = [one | ({"shape": empty["shape"][one["name"]]} if one["name"] in empty["shape"] else {})
                      for one in found["thing"] if one["name"] not in empty["gone"]]
    found["cover"] += empty["cover"]
    found["spot"], found["door"] = empty["spot"], empty["door"]
    return found


def stands_in(view: PlayerView) -> bool:
    return TOWN in view.settlements()


def does(page: dict) -> str:
    """Work, or school for whoever is still there, as their page says it."""
    return page["school"] if page["school"].startswith(("At school", "In ")) else page["job"]


def visitors(view: PlayerView, count: int = COMING) -> dict:
    """The first of a lot over all adults of the town, by the world's seed, the date and the person. Nothing else counts."""
    day = view.now // 86_400
    adults = [(view.numbers.whose(one["id"]), one) for one in view.people(settlement=TOWN, limit=1_000_000)["people"]
              if one["age"] >= 18 and one["alive"]]
    adults.sort(key=lambda pair: draw(view.seed, pair[0], "library visit", day))
    found = []
    for npc_id, one in adults[:count]:
        page = view.profile(npc_id)
        found.append({"id": one["id"], "name": page["name"], "age": page["age"], "look": page["look"], "does": does(page),
                      "trousers": draw(view.seed, npc_id, "library trousers", 0)})
    date = calendar.to_date(view.now)
    return {"date": f"{date:%b} {date.day}, {date.year}", "people": found}


def world(view: PlayerView) -> dict:
    """What the page needs before anybody is talked to."""
    lot = visitors(view)
    return {"date": lot["date"], "people": [{"id": one["id"], "name": one["name"], "outfit": outfit(one["look"], one["trousers"])}
                                            for one in lot["people"]]}


def talk(view: PlayerView, number: int, kept) -> dict:
    """Everything in the panel. asking.NotThere if nobody has this number."""
    npc_id = view.numbers.whose(number)
    page = None if npc_id is None else view.profile(npc_id)
    if page is None:
        raise asking.NotThere
    small, moments = view.small_moments(npc_id, answered=kept.moments), []
    newest = pages.newest(view.timeline(npc_id), small, number)
    for item in reversed(small):
        where = item.get("ask")
        if not where or not (where["open"] or where["answered"]):
            continue
        moment = asking.page(view, where["person"], where["key"], kept)
        own = next(one for one in moment["people"] if one["id"] == number)
        if own["questions"] or own["answers"]:
            told = ["".join(piece if isinstance(piece, str) else piece["name"] for piece in item[part]) for part in ("pieces", "where")]
            moments.append({"date": item["date"], "text": " ".join(filter(None, told)), "person": where["person"], "key": where["key"],
                            "questions": own["questions"], "answers": own["answers"],
                            "newest": (where["person"], where["key"]) == (newest.get("person"), newest.get("key"))})
    year = calendar.to_date(view.now).year
    return {"id": number, "name": page["name"], "age": page["age"], "does": does(page),
            "portrait": base64.b64encode(portrait.draw(Look(**page["look"]))).decode(), "newest": newest, "moments": moments, "year": year,
            "left": max(0, asking.rules().questions_a_year - kept.spent(year)),
            "nothing": "" if any(one["questions"] for one in moments) else NOTHING}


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
            "stubble": [None if shades is natural else _hex(shades[2]) for shades in (
                whole, portrait._GREY if look["grey"] == 1 else whole)],
            "temples": dict(zip(HAIR, map(_hex, portrait._GREY))) if look["grey"] == 1 else None}
