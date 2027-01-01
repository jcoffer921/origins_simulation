"""What a player can learn about one theft in a diner (J2a.2b), for tools/diner_cases.py. It only reads.

Design: docs/superpowers/specs/2026-12-31-j2a2-theft-in-real-places.md, section 6. Everything somebody says follows from
the saved rows and is what the checker (origin.engine.theft_proof) counts on. `Session` is one player at one case: it hands
out what that player has learned so far and nothing else. The lines are in diner_case/lines.toml, all approved by Jay.
"""
import base64
import functools
import json
import pathlib
import re
import tomllib

from origin.engine import calendar, theft, theft_proof
from origin.engine.clock import DAY
from origin.engine.occupations import OCCUPATIONS
from origin.engine.rng import draw
from origin.engine.social_rules import NAMES
from origin.knowledge import developer
from origin.knowledge.looks import Look
from origin.knowledge.player import PlayerView
from origin.web import library, portrait

HERE = pathlib.Path(__file__).with_name("diner_case")
VOICES = {"Outgoing": "Chatty", "Reserved": "Quiet", "Diplomatic": "Careful", "Stubborn": "Blunt"}
ROOMS = dict(zip(theft.PARTS, ("Front", "Kitchen", "Storeroom", "Office", "Out back")))
AT = dict(zip(theft.PARTS, ("out front", "in the kitchen", "in the storeroom", "in the office", "out back")))
ASKED = 15  # days after the theft. Whatever becomes of the thing has happened by then
RECENT = 6  # days for which a weekday is enough


class NotThere(Exception):
    """Nobody here has that number. It never says whether somebody might later."""


class Done(Exception):
    """The case is over: somebody has been named."""


@functools.cache
def settings() -> dict:
    """The theft settings of rules 20, with which these cases were made. Later rules change nothing here."""
    return json.loads((HERE / "theft.json").read_text("utf-8"))


@functools.cache
def read() -> dict:
    return tomllib.loads((HERE / "lines.toml").read_text("utf-8"))


@functools.cache
def room() -> dict:
    return tomllib.loads((HERE / "room.toml").read_text("utf-8"))


# Words

def clock(quarter: int) -> str:
    return f"{(quarter // 4 - 1) % 12 + 1}:{quarter % 4 * 15:02}"


def on_the_clock(quarter: int) -> str:
    return f"{clock(quarter)} {'AM' if quarter % 96 < 48 else 'PM'}"


def quarter_of(time: str, hours: str) -> int:
    """How many quarters after the beginning of `hours` this time is, both as the page writes them."""
    def minutes(text: str) -> int:
        hour, rest, half = re.match(r"(\d+):(\d\d) ([AP])M", text).groups()
        return int(hour) % 12 * 60 + int(rest) + 720 * (half == "P")
    return (minutes(time) - minutes(hours)) // 15


def spoken_day(day: int, asked: int) -> str:
    date = calendar.to_date(day * DAY)
    return f"on {date:%A}" if asked - day <= RECENT else f"on {date:%B} {date.day}"


def full_date(day: int) -> str:
    date = calendar.to_date(day * DAY)
    return f"{date:%A}, {date:%B} {date.day}, {date.year}"


def fill(text: str, *, thing: str = "", mine: bool = False, name: str = "", at: str = "", time: str = "", day: str = "") -> str:
    bare = re.sub(r"^an? ", "", thing)
    for blank, words in {"{THE THING}": f"{'my' if mine else 'the'} {bare}", "{THAT THING}": f"that {bare}", "{NAME}": name, "{AT}": at,
                         "{TIME}": time, "{DAY}": day}.items():
        text = text.replace(blank, words)
    return text


def voice(seed: int, npc_id: int, traits: set) -> str:
    """One of four, from their traits. Drawn once for whoever has none of the four traits, or several."""
    fits = [one for trait, one in VOICES.items() if trait in traits] or list(VOICES.values())
    return fits[int(draw(seed, npc_id, "case: voice", 0) * len(fits))]


def where(parts: list[int]) -> str:
    """"I was out front until 7:30, then in the kitchen." `parts` are (a time, a part) pairs, the first time unused."""
    moves = [parts[0], *(one for before, one in zip(parts, parts[1:]) if one[1] != before[1])]
    if len(moves) == 1:
        return f"I was {AT[theft.PARTS[moves[0][1]]]} the whole hour."
    said = [f"{AT[theft.PARTS[part]]} until {clock(until)}" for (_, part), (until, _) in zip(moves, moves[1:])]
    return f"I was {', then '.join([*said, AT[theft.PARTS[moves[-1][1]]]])}."


# Where they stand in the room

@functools.cache
def part_of(work: str) -> str:
    """Where this occupation spends most of its time."""
    parts = settings()["parts"][work]
    return max(parts, key=parts.get)


def stands(works: list[str]) -> list[dict]:
    """A place for everybody, from their occupation alone. Nobody gets one that is taken."""
    free, found = list(room()["spot"]), []
    for work in works:
        weights = settings()["parts"][work]
        order = [part_of(work), *sorted(weights, key=weights.get, reverse=True), *theft.PARTS]
        spot = next(one for part in order for one in free if one["part"] == part)
        free.remove(spot)
        found.append({key: spot[key] for key in ("x", "y", "way")})
    return found


# One case

def playable(conn) -> list[int]:
    """The thefts in a diner that were noticed and can be proven, newest first."""
    return [number for number, in conn.execute(
        "SELECT t.id FROM theft t JOIN workplace_kind k USING (workplace_id) WHERE k.kind = 'diner' AND t.noticed IS NOT NULL"
        " ORDER BY t.day DESC, t.id DESC").fetchall() if theft_proof.judge(theft_proof.load(conn, number)).proven]


class Told:
    """Everything that can be learned about one theft. Kept on this side; the browser gets it from Session, bit by bit."""

    def __init__(self, conn, number: int):
        self.conn, self.theft, self.view, self.lines = conn, number, PlayerView(conn), read()
        self.case = theft_proof.load(conn, number)
        self.at, self.place, self.hour, self.thing, self.owner, self.seen, self.seen_by, self.missed, self.missed_by, self.noticed, self.name = conn.execute(
            "SELECT t.day, t.workplace_id, t.hour, t.thing, t.owner_id, t.seen_at, t.seen_by, t.missed_at, t.missed_by, t.noticed, w.name FROM theft t"
            " JOIN workplace w ON w.id = t.workplace_id WHERE t.id = ?", (number,)).fetchone()
        self.thief, self.kept, self.thing = self.case.thief, self.case.kept, theft.THINGS[self.thing]
        self.fates = conn.execute("SELECT day, what, part, buyer_id, witness_id FROM theft_fate WHERE theft_id = ? ORDER BY number", (number,)).fetchall()
        self.buyer = next((buyer for _, _, _, buyer, _ in self.fates if buyer), None)
        self.asked = min(self.at + ASKED, self.view.now // DAY)
        staff, self.others = list(self.case.paths), self._others()
        self.full = {npc_id: self.view._name(npc_id) for npc_id in (*staff, *self.others, *filter(None, [self.buyer]))}
        staff.sort(key=lambda npc_id: (self.full[npc_id], npc_id))
        self.number = {npc_id: n for n, npc_id in enumerate((*staff, *self.others, *filter(None, [self.buyer])), 1)}
        self.short = self._spoken(staff)
        self.people = self._people(staff)
        self._answers = self._all(staff)

    def _others(self) -> list[int]:
        """Who else can be asked from the start. Nobody, in the first three cases."""
        return []

    def _spoken(self, staff: list[int]) -> dict[int, str]:
        """First names, and the whole name if two who worked that day share the first. The player does not know a buyer, so
        they always get their whole name."""
        first = {npc_id: self.view._names(npc_id)[0] for npc_id in (*staff, *self.others)}
        shared = {name for name in first.values() if list(first.values()).count(name) > 1}
        return {npc_id: self.full[npc_id] if npc_id not in first or first[npc_id] in shared else first[npc_id] for npc_id in self.full}

    def _people(self, staff: list[int]) -> list[dict]:
        works, found = [], []
        for npc_id in staff:
            occupation, = self.conn.execute(
                "SELECT occupation FROM job WHERE npc_id = ? AND workplace_id = ? AND started < ? AND (ended IS NULL OR ended > ?) ORDER BY started DESC",
                (npc_id, self.place, (self.at + 1) * DAY, self.at * DAY)).fetchone()
            works.append(OCCUPATIONS[occupation].name)
        for npc_id, work, spot in zip(staff, works, stands(works)):
            found.append(self._who(npc_id) | {"work": work, "outfit": library.outfit(
                self.view._look(npc_id), draw(self.view.seed, npc_id, "library trousers", 0))} | spot)
        return found

    def _who(self, npc_id: int) -> dict:
        born, = self.conn.execute("SELECT birth_time FROM npc WHERE id = ?", (npc_id,)).fetchone()
        return {"id": self.number[npc_id], "name": self.full[npc_id], "age": calendar.age(born, self.at * DAY),
                "portrait": base64.b64encode(portrait.draw(Look(**self.view._look(npc_id)))).decode()}

    def time(self, quarter: int) -> str:
        return clock(quarter)

    def day(self, day: int) -> str:
        return spoken_day(day, self.asked)

    def _voice(self, npc_id: int) -> str:
        return voice(self.view.seed, npc_id, {NAMES.get(trait) for trait, in self.conn.execute(
            "SELECT trait_id FROM trait WHERE npc_id = ?", (npc_id,))})

    def _line(self, what: str, npc_id: int, **blanks) -> str:
        return fill(self.lines["line"][what][self._voice(npc_id)], thing=self.thing, mine=npc_id == self.owner, **blanks)

    def _all(self, staff: list[int]) -> dict[int, dict]:
        """What each of them answers, worked out at once, so that the order of asking changes nothing."""
        heard, found, used = theft_proof.accounts(self.case), {}, set()
        for npc_id in staff:
            one = {"id": self.number[npc_id], "name": self.full[npc_id], "short": self.short[npc_id], "cells": None, "more": []}
            if npc_id not in heard:
                found[npc_id] = one | {"said": [self._line("WILL NOT TALK", npc_id)]}
                continue
            remark = self._remark(npc_id, heard[npc_id], used)
            used.add(remark)
            more = self._more(npc_id)
            found[npc_id] = one | {
                "cells": [{"room": ROOMS[theft.PARTS[part]], "with": sorted(self.short[other] for other in those)} for part, those in heard[npc_id]],
                "said": [where([(self.hour + quarter, part) for quarter, (part, _) in enumerate(heard[npc_id])]), remark, *more], "more": more}
        if self.buyer:
            day = next(day for day, _, _, buyer, _ in self.fates if buyer)
            said = [self._line("BOUGHT IT", self.buyer, name=self.short[self.thief], day=self.day(day))]
            found[self.buyer] = {"id": self.number[self.buyer], "name": self.full[self.buyer], "short": self.short[self.buyer], "cells": None,
                                 "more": said, "said": said}
        return {self.number[npc_id]: one for npc_id, one in found.items()}

    def _remark(self, npc_id: int, heard: list[tuple], used: set) -> str:
        """One that fits what they say, whether it is true or not. It is never told who the thief is."""
        kinds = ["ANY", "MOVED" if len({part for part, _ in heard}) > 1 else "STAYED", *(["ALONE"] if any(not those for _, those in heard) else [])]
        fits = [text for kind in kinds for text in self.lines["remark"][self._voice(npc_id)][kind]]
        free = [text for text in fits if text not in used] or fits
        return free[int(draw(self.view.seed, npc_id, "case: remark", self.theft) * len(free))]

    def _sights(self) -> list[tuple]:
        """(who saw it, whom, the part, the quarter) of everybody seen putting something away."""
        return [(witness, self.thief, part, self.case.taken + 1) for _, what, part, _, witness in self.fates if what == theft.HIDDEN and witness]

    def _more(self, npc_id: int) -> list[str]:
        found = []
        for witness, who, part, quarter in self._sights():
            if witness == npc_id:
                found.append(self._line("PUT AWAY", npc_id, name=self.short[who], at=AT[theft.PARTS[part]], time=clock(self.hour + quarter)))
        if npc_id == self.seen_by:
            found.append(self._line("LAST SEEN", npc_id, at=AT[theft.PARTS[self.kept]], time=clock(self.seen)))
        if npc_id == self.missed_by:
            found.append(self._line("FOUND MISSING", npc_id, time=clock(self.missed)))
        for day, what, _, buyer, witness in self.fates:
            if witness == npc_id and what == theft.SOLD:
                found.append(self._line("SAW IT LATER", npc_id, name=self.short[buyer], day=self.day(day)))
        return found

    def answer(self, number: int) -> dict:
        return self._answers[number]

    def leads_to(self, number: int) -> int | None:
        """The number of the buyer, if this person names them."""
        if self.buyer and any(witness and self.number[witness] == number for _, what, _, _, witness in self.fates if what == theft.SOLD):
            return self.number[self.buyer] if self.answer(number)["cells"] else None
        return None

    def start(self) -> dict:
        bare = re.sub(r"^an? ", "", self.thing)
        return {"place": self.name, "date": full_date(self.at), "hours": f"{on_the_clock(self.hour)} to {on_the_clock(self.hour + 4)}",
                "today": full_date(self.asked), "times": [clock(self.hour + quarter) for quarter in range(4)], "people": self.people, "facts": [
                    f"Missing: {bare}. It belongs to {self.full[self.owner] if self.owner else 'the diner'}.",
                    f"It was kept {AT[theft.PARTS[self.kept]]}.",
                    f"Last seen at {on_the_clock(self.seen)}.",
                    f"First missed at {on_the_clock(self.missed)}.",
                    "Whoever took it was alone with it."]}

    @functools.cached_property
    def caller(self) -> dict | None:
        """The buyer, for a player who has heard of them. They did not work that day, so they stand nowhere in the room."""
        return self._who(self.buyer) if self.buyer else None

    @functools.cached_property
    def reason(self) -> dict:
        newer, = self.conn.execute("SELECT COUNT(*) FROM theft WHERE (day, id) >= (?, ?)", (self.at, self.theft)).fetchone()
        return developer.thefts(self.view, newer)["thefts"][-1]["reason"]

    def recap(self, named: int) -> dict:
        """The truth. Only for a player who has named somebody."""
        name, taken, hour = self.short[self.thief], self.case.taken, self.hour
        thing = re.sub(r"^an? ", "", self.thing)
        quarter = f"from {clock(hour + taken)} to {clock(hour + taken + 1)}"
        claimed, heard = self.case.claimed, theft_proof.accounts(self.case)
        broke = sorted(self.short[who] for who, said in heard.items() if who != self.thief and said[taken][0] == claimed)
        lie = f"{name} claimed to be {AT[theft.PARTS[claimed]]} {quarter}. In truth, {name} was {AT[theft.PARTS[self.kept]]}, alone."
        proof = f"{_listed(broke)} {'was' if len(broke) == 1 else 'were'} {AT[theft.PARTS[claimed]]} then, and did not see {name}."
        fates, timeline = [], [((self.at, self.seen), f"{on_the_clock(self.seen)}", "Last seen."),
                               ((self.at, hour + taken), on_the_clock(hour + taken), f"{name} was alone with it, and took it."),
                               ((self.at, self.missed), on_the_clock(self.missed), "First missed.")]
        for day, what, part, buyer, witness in self.fates:
            saw = f" {self.short[witness]} saw it." if witness and witness in heard else ""
            if what == theft.HIDDEN:
                fates.append(f"{name} hid it {AT[theft.PARTS[part]]}.{saw}")
                timeline.append(((day, hour + taken + 1), on_the_clock(hour + taken + 1), fates[-1]))
            elif what == theft.SOLD:
                fates.append(f"{name} sold it to {self.full[buyer]}.{saw}")
                timeline.append(((day, 0), full_date(day), fates[-1]))
            elif what == theft.BACK:
                fates.append(f"{name} put it back. Nobody saw it.")
                timeline.append(((day, 0), full_date(day), fates[-1]))
            elif len(self.fates) == 1:
                fates.append(f"{name} took it home.")
                timeline.append(((day, 96), "Later that day", fates[-1]))
        timeline.append(((self.noticed, -1), full_date(self.noticed), "It was clear that it had been stolen."))
        return {"right": named == self.number[self.thief], "named": next(one["name"] for one in self.people if one["id"] == named), "thief": self.full[self.thief],
                "facts": [("What was taken", f"{'The diner' if not self.owner else self.full[self.owner]}’s {thing}, kept {AT[theft.PARTS[self.kept]]}."),
                          ("When", f"{full_date(self.at)}, {quarter}."), ("Why", self._why(self.reason, name)), ("The lie", lie), ("Who broke it", proof),
                          ("What became of it", " ".join(fates))],
                "timeline": [(when, text) for _, when, text in sorted(timeline)]}

    def _why(self, reason: dict, name: str) -> str:
        date = calendar.to_date(0).fromisoformat(reason["date"])
        on, who = f"on {date:%B} {date.day}, {date.year}", reason["who"] and reason["who"]["name"]
        return {"post ending": f"{name} had learned {on} that their job was ending.", "job lost at home": f"{who}, who lives with {name}, lost a job {on}.",
                "not promoted": f"{name} was turned down for a promotion {on}.",
                "resentment": f"{name} resented {who}. It goes back to something between the two of them {on}."}[reason["what"]]


def _listed(names: list[str]) -> str:
    return "Nobody" if not names else names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


class Session:
    """One player at one case. Nothing of it is saved."""

    def __init__(self, case: Told):
        self._case, self._heard, self._callers, self._named = case, [], [], None

    def view(self) -> dict:
        """All that the browser may know now."""
        return self._case.start() | {"notebook": [{key: one[key] for key in ("id", "name", "short", "cells", "more")} for one in map(self._case.answer, sorted(self._heard))],
                                     "callers": [self._case.caller for _ in self._callers],
                                     "recap": None if self._named is None else self._case.recap(self._named)}

    def ask(self, number: int) -> dict:
        if self._named is not None:
            raise Done
        if number not in {one["id"] for one in self._case.people} and number not in self._callers:
            raise NotThere
        if number not in self._heard:
            self._heard.append(number)
            buyer = self._case.leads_to(number)
            self._callers += [buyer] if buyer else []
        return self._case.answer(number)

    def name(self, number: int) -> None:
        if self._named is not None:
            raise Done
        if number not in {one["id"] for one in self._case.people}:
            raise NotThere
        self._named = number
