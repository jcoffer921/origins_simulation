"""The questions of step K2 about one theft in a diner, for tools/diner_questions.py. It only reads, like diner_told.py.

Design: docs/superpowers/specs/2026-12-31-case-kinds-and-questions.md, section 4. `Followed` knows every answer. Each depends on the
question alone, so no order of asking can change one. `Questions` is one player at one case: which questions are offered follows
only from what that player has heard. The lines are in diner_case/follow.toml, all approved by Jay.
"""
import functools
import re
import tomllib

import diner_told as told
from diner_told import AT, ROOMS, Done, NotThere, clock, full_date, on_the_clock
from origin.engine import calendar, theft, theft_proof
from origin.engine.clock import DAY
from origin.engine.occupations import OCCUPATIONS
from origin.engine.rng import draw

RULE = ("An innocent person may lie about something harmless. If that lie is about the time the thing could have been taken, "
        "somebody else can place them.")  # Jay's words
QUARTER = "Whoever lies does so about one quarter of an hour only. All else that people say is true, but some will not talk."
AGAIN = "Nobody lies about the hour in which it came back, but some leave it out. Whoever took it was working then, and was alone with its place again."
CHANGED = {theft.CALL: "call", theft.TALK: "talk", theft.BREAK: "break"}


@functools.cache
def lines() -> dict:
    return tomllib.loads((told.HERE / "follow.toml").read_text("utf-8"))


def start_of(text: str) -> str:
    return text[:1].upper() + text[1:]


class Followed(told.Told):
    """Everything that can be asked and answered about one theft."""

    def __init__(self, conn, number: int):
        self.stored = conn.execute("SELECT witness_id, npc_id, part, quarter FROM theft_stored WHERE theft_id = ?", (number,)).fetchall()
        self.back = conn.execute("SELECT day, hour, quarter, gone_at, back_at FROM theft_return WHERE theft_id = ?", (number,)).fetchone()
        self.there = {npc_id: (path, talks) for npc_id, *path, talks in conn.execute(
            "SELECT npc_id, first, second, third, fourth, talks FROM theft_return_there WHERE theft_id = ? ORDER BY npc_id", (number,))}
        super().__init__(conn, number)
        self.whose = {n: npc_id for npc_id, n in self.number.items()}
        self.behind = {row[0]: row[1:] for row in conn.execute(
            "SELECT npc_id, hides, source, with_id, excuse, said_with FROM theft_story WHERE theft_id = ?", (number,))}
        self.voices = {npc_id: self._voice(npc_id) for npc_id in self.number}
        self.heard = theft_proof.accounts(self.case)
        self.rows = self._rows()
        self._pools = {}
        self.extra = [self._beside(npc_id) for npc_id in self.others]

    def _voice(self, npc_id: int) -> str:
        return self.voices[npc_id] if npc_id in getattr(self, "voices", {}) else super()._voice(npc_id)

    def ready(self) -> "Followed":
        """Reads all that will be needed, so that the world can be closed."""
        self.caller, self.reason, self.lies, self.settled
        return self

    # Who else, and what was seen

    def _others(self) -> list[int]:
        """Whoever worked only when the thing came back. They are known from the start, as the others are."""
        return sorted((npc_id for npc_id in self.there if npc_id not in self.case.paths), key=lambda npc_id: (self.view._name(npc_id), npc_id))

    def _beside(self, npc_id: int) -> dict:
        occupation, = self.conn.execute("SELECT occupation FROM job WHERE npc_id = ? AND workplace_id = ? AND started < ? AND (ended IS NULL OR ended > ?)"
                                        " ORDER BY started DESC", (npc_id, self.place, (self.back[0] + 1) * DAY, self.back[0] * DAY)).fetchone()
        return self._who(npc_id) | {"work": OCCUPATIONS[occupation].name}

    def _sights(self) -> list[tuple]:
        """Innocent people are seen putting things away too. In the order of the hour, which tells nothing."""
        return sorted([*super()._sights(), *self.stored], key=lambda one: (one[3], self.short[one[1]]))

    # What they say about the hour of the theft

    def _rows(self) -> dict[str, tuple]:
        """Every statement: whose, and for each quarter the part and who was there. "3" is what the third person says at first, and
        "3+" what they say once they have given in."""
        found = {}
        for npc_id, said in self.heard.items():
            found[str(self.number[npc_id])] = npc_id, said
            story = self.case.stories.get(npc_id)
            if story and story.admits:
                found[f"{self.number[npc_id]}+"] = npc_id, [*said[:story.quarter], story.then, *said[story.quarter + 1:]]
        return found

    def cells(self, said: list) -> list[dict]:
        return [{"room": ROOMS[theft.PARTS[part]], "with": sorted(self.short[other] for other in those)} for part, those in said]

    def clash(self, mine: str, theirs: str, quarter: int) -> bool:
        """Whether two statements about that quarter cannot both be true."""
        (one, here), (other, there) = self.rows[mine], self.rows[theirs]
        same = here[quarter][0] == there[quarter][0]
        return same != (one in there[quarter][1]) or same != (other in here[quarter][1])

    def about(self, row: str, quarter: int) -> bool:
        """Whether that statement says anything of its own about the quarter. A changed story differs in one only."""
        return not row.endswith("+") or self.case.stories[self.rows[row][0]].quarter == quarter

    # Lines

    def _say(self, what: str, npc_id: int, turn: int = 0, **blanks) -> str:
        """An approved line in their voice. Whoever has the same voice and may need the same lines gets others while there are any."""
        kind, _, part = what.partition(".")
        pool = lines()[kind][part][self.voices[npc_id]] if part else lines()[kind][self.voices[npc_id]]
        mine = self._share(what, npc_id, len(pool))
        return self._filled(pool[mine[turn % len(mine)]], **blanks)

    def _filled(self, text: str, hour: str = "", **blanks) -> str:
        text = text.replace("{HOUR}", hour).replace("{AT_START}", start_of(blanks.get("at", "")))
        return told.fill(text, thing=self.thing, **blanks)

    def _share(self, what: str, npc_id: int, size: int) -> list[int]:
        if what not in self._pools:
            voices = {}
            for one in sorted(self._users(what), key=lambda one: draw(self.view.seed, one, f"case: {what}", self.theft)):
                voices.setdefault(self.voices[one], []).append(one)
            self._pools[what] = {one: n for those in voices.values() for n, one in enumerate(those)}, {voice: len(those) for voice, those in voices.items()}
        place, many = self._pools[what]
        return list(range(size))[place[npc_id]::many[self.voices[npc_id]]] or [place[npc_id] % size]

    def _users(self, what: str) -> list[int]:
        """Everybody who may ever need such a line."""
        if what in ("fits", "stands", "changes"):
            return list(dict.fromkeys(self.rows[mine][0] for mine in self.rows for theirs in self.rows for quarter in range(4)
                                      if self.rows[mine][0] != self.rows[theirs][0] and self.about(mine, quarter) and self.about(theirs, quarter)
                                      and self._reacts(mine, theirs, quarter) == what))
        if what.startswith("back."):
            return [npc_id for npc_id in (*self.case.paths, *self.others) if self._then(npc_id) == what.removeprefix("back.")]
        return list(self.number)

    # Every answer

    def _reacts(self, mine: str, theirs: str, quarter: int) -> str:
        if not self.clash(mine, theirs, quarter):
            return "fits"
        story = self.case.stories.get(self.rows[mine][0])
        return "changes" if story and story.admits and story.quarter == quarter and not mine.endswith("+") else "stands"

    def held(self, mine: str, theirs: str, quarter: int) -> dict:
        """Q3: somebody's statement held against one of theirs."""
        who, other, what = self.rows[mine][0], self.rows[theirs][0], self._reacts(mine, theirs, quarter)
        part = (self.rows[f"{mine}+"] if what == "changes" else self.rows[mine])[1][quarter][0]
        text = self._say(what, who, self.number[other] + quarter + 2 * theirs.endswith("+"), name=self.short[other], at=AT[theft.PARTS[part]], time=clock(self.hour + quarter))
        return self._told(who, self.asks("Q3", name=self.short[other], time=clock(self.hour + quarter)), [text]) | {"changes": what == "changes"}

    def asks(self, which: str, **blanks) -> str:
        return self._filled(lines()["ask"][which], **blanks)

    def _told(self, npc_id: int, asked: str, said: list[str]) -> dict:
        return {"id": self.number[npc_id], "name": self.full[npc_id], "asked": asked, "said": said}

    def _quiet(self, npc_id: int) -> str:
        return self._line("WILL NOT TALK", npc_id)

    def question(self, npc_id: int, key: str) -> str:
        """What the player says for it."""
        kind, _, by = key.partition(":")
        name = self.short[self.whose[int(by)]] if by else ""
        if kind == "talk":
            return self.asks("Q7", name=name, at=AT["outside"], time=clock(self.hour + self.case.stories[self.whose[int(by)]].quarter))
        if kind == "put":
            return self.asks("Q8", name=name, at=AT[theft.PARTS[self._sight(npc_id, int(by))[2]]])
        if kind == "sold":
            return self.asks("Q9", name=self.short[self.buyer])
        return self.asks({"hour": "Q1", "why": "Q4", "back": "Q5", "from": "Q6"}[kind])

    def _sight(self, npc_id: int, by: int) -> tuple:
        return next(one for one in self._sights() if one[1] == npc_id and self.number[one[0]] == by)

    def replies(self, npc_id: int, key: str) -> dict:
        kind, _, by = key.partition(":")
        if kind in ("hour", "from"):
            said = self.answer(self.number[npc_id])["said"]
        elif kind == "why":
            said = [self._say(f"why.{CHANGED[self.behind[npc_id][3]]}", npc_id)]
        elif kind == "back":
            said = [self._again(npc_id)]
        elif npc_id in self.case.silent:
            said = [self._quiet(npc_id)]
        elif kind == "talk":
            quarter, other = self.case.stories[self.whose[int(by)]].quarter, self.whose[int(by)]
            part, those = self.heard[npc_id][quarter]
            said = [self._say("talk.true" if part == theft.OUTSIDE and other in those else "talk.false", npc_id, at=AT[theft.PARTS[part]])]
        elif kind == "put":
            said = [self._say("put", npc_id)]
        else:
            said = [self._say("sold", npc_id, name=self.short[self.buyer])]
        return self._told(npc_id, self.question(npc_id, key), said)

    # The hour in which it came back

    def _then(self, npc_id: int) -> str:
        """Which kind of answer they give about it."""
        if npc_id in self.case.silent or self.there.get(npc_id, (None, 0))[1] == theft.SAYS_NOTHING:
            return "quiet"
        return "off" if npc_id not in self.there else "leaves" if self.there[npc_id][1] else "there"

    def _again(self, npc_id: int) -> str:
        what = self._then(npc_id)
        if what == "quiet":
            return self._quiet(npc_id)
        hour = told.where([(self.back[1] + quarter, part) for quarter, part in enumerate(self.there[npc_id][0])]) if what == "there" else ""
        return self._say(f"back.{what}", npc_id, hour=hour)

    def again(self, npc_id: int) -> dict:
        """Their row in the second table."""
        what, cells = self._then(npc_id), None
        if what == "there":
            path = self.there[npc_id][0]
            cells = self.cells([(part, [other for other, (its, _) in self.there.items() if other != npc_id and its[quarter] == part]) for quarter, part in enumerate(path)])
        return {"id": self.number[npc_id], "name": self.full[npc_id], "short": self.short[npc_id], "cells": cells,
                "why": {"there": "", "off": "Was not working", "leaves": "Left it out", "quiet": "Did not say"}[what]}

    # What the player sees

    def start(self) -> dict:
        found = super().start() | {"rules": [RULE, QUARTER], "back": None}
        if self.back:
            day, hour, _, gone, back = self.back
            found["rules"].append(AGAIN)
            found["back"] = {"date": full_date(day), "hours": f"{on_the_clock(hour)} to {on_the_clock(hour + 4)}", "times": [clock(hour + quarter) for quarter in range(4)],
                             "facts": [f"It came back on {full_date(day)}, {on_the_clock(hour)} to {on_the_clock(hour + 4)}.",
                                       f"Its place was last seen empty at {on_the_clock(gone)}.", f"It was found there at {on_the_clock(back)}."]}
        return found

    def _claims(self, npc_id: int) -> str:
        story = self.case.stories[npc_id]
        begins = self.hour + story.quarter
        return f"{self.short[npc_id]} claimed to be {AT[theft.PARTS[story.claimed]]} from {clock(begins)} to {clock(begins + 1)}."

    def _against(self, npc_id: int) -> str:
        """Who contradicts that lie."""
        quarter, mine = self.case.stories[npc_id].quarter, str(self.number[npc_id])
        those = sorted(self.short[who] for who in self.heard if who != npc_id and self.clash(mine, str(self.number[who]), quarter))
        return f" {told._listed(those)} {'contradicts' if len(those) == 1 else 'contradict'} that." if those else " Nobody contradicts that."

    @functools.cached_property
    def lies(self) -> list[tuple[str, str]]:
        """Each of them, with what was really so."""
        name, found = self.short[self.thief], []
        found.append(("The thief’s lie", f"{self._claims(self.thief)} In truth, {name} was {AT[theft.PARTS[self.case.kept]]}, alone.{self._against(self.thief)}"))
        _, _, _, excuse, named = self.behind[self.thief]
        if self.case.stories[self.thief].admits:
            second = {theft.CALL: "a call about another job", theft.BREAK: "a long break"}.get(excuse) or f"a private talk with {self.short[named]}"
            found.append(("The thief’s second lie", f"If contradicted, {name} says they were out back, and gives a reason: {second}. That is not true either."))
        for npc_id, (hides, source, other, _, _) in self.behind.items():
            if npc_id == self.thief:
                continue
            quarter, who = self.case.stories[npc_id].quarter, self.short[npc_id]
            placed = sorted(self.short[one] for one, said in self.heard.items() if one != npc_id and said[quarter][0] == theft.OUTSIDE and npc_id in said[quarter][1])
            places = f" {told._listed(placed)} can place them." if placed else ""
            found.append(("The harmless lie", f"{self._claims(npc_id)} In truth, {who} was out back: {self._harmless(hides, source, other)}.{self._against(npc_id)}{places}"
                          + (f" If contradicted, {who} says so." if self.case.stories[npc_id].admits else f" If contradicted, {who} stands by it.")))
        return found

    def _harmless(self, hides: int, source: int, other: int) -> str:
        if hides == theft.CALL:
            occupation, where = self.conn.execute("SELECT p.occupation, w.name FROM vacancy v JOIN post p ON p.id = v.post_id JOIN workplace w ON w.id = p.workplace_id"
                                                  " WHERE v.id = ?", (source,)).fetchone()
            return f"a call about another job. They had applied to {where} ({OCCUPATIONS[occupation].name.lower()})"
        if hides == theft.TALK:
            at, = self.conn.execute("SELECT at FROM encounter WHERE id = ?", (source,)).fetchone()
            date = calendar.to_date(at)
            return f"a private talk with {self.short[other]}. It goes back to something between the two of them on {date:%B} {date.day}, {date.year}"
        return "a break that ran longer than it should have"

    @functools.cached_property
    def settled(self) -> str:
        """Which questions are enough."""
        found, by_word = [], theft_proof.judge(self.case)
        if by_word.traced and by_word.proven:
            witness = self.short[by_word.used[0][1]]
            found.append(f"{witness}, asked about the hour, leads to {self.full[self.buyer]}. Asked who sold it, {self.full[self.buyer]} names {self.short[self.thief]}.")
        by_rows = theft_proof.judge(self.case._replace(told=None))
        if by_rows.proven:
            text = ("Or ask" if found else "Ask") + " everybody where they were"
            for what, who in by_rows.used:
                if what == "gives in":
                    quarter, mine = self.case.stories[who].quarter, str(self.number[who])
                    other = next(theirs for theirs, (one, _) in self.rows.items() if one != who and not theirs.endswith("+") and self.clash(mine, theirs, quarter))
                    text += f", then hold what {self.short[self.rows[other][0]]} says about {clock(self.hour + quarter)} against {self.short[who]}"
            if again := [self.short[who] for what, who in by_rows.used if what == "return"]:
                text += f", then ask {told._listed(again)} about the hour it came back"
            found.append(f"{text}. Only {self.short[self.thief]} fits all of it.")
        return " ".join(found)

    def recap(self, named: int) -> dict:
        found, name = super().recap(named), self.short[self.thief]
        facts = dict(found["facts"])
        for _, who, part, quarter in self.stored:  # a witness first, whom nobody may have heard
            facts["What became of it"] += f" {self.short[who]} was seen putting something away {AT[theft.PARTS[part]]} at {clock(self.hour + quarter)}. It was their own."
        if self.back:
            day, hour, quarter, *_ = self.back
            at = on_the_clock(hour + quarter)
            facts["What became of it"] = facts["What became of it"].replace(f"{name} put it back. Nobody saw it.", f"{name} put it back on {full_date(day)}, at {at}. Nobody saw it.")
            found["timeline"] = [(f"{full_date(day)}, {at}", text) if text == f"{name} put it back. Nobody saw it." else (when, text) for when, text in found["timeline"]]
        found["facts"] = [(what, facts[what]) for what in ("What was taken", "When", "Why")] + self.lies + [
            ("What became of it", facts["What became of it"]), ("What settles it", self.settled)]
        return found


class Questions:
    """One player at one case. Nothing of it is saved."""

    def __init__(self, case: Followed):
        self._case, self._named = case, None
        self._asked = {}  # (who, question) -> the answer, in the order of asking
        self._opened = [(case.number[npc_id], "hour") for npc_id in case.case.paths]  # (who, question) in the order in which each came up
        if case.back:
            self._opened += [(case.number[npc_id], "back") for npc_id in (*case.case.paths, *case.others)]
        self._rows, self._callers = [], list(case.others)

    def _opens(self, npc_id: int, key: str) -> None:
        if (one := (self._case.number[npc_id], key)) not in self._opened:
            self._opened.append(one)

    def ask(self, number: int, key: str) -> dict:
        """Any question but Q3."""
        if self._named is not None:
            raise Done
        if (number, key) not in self._opened:
            raise NotThere
        case, npc_id = self._case, self._case.whose[number]
        if (number, key) not in self._asked:
            self._asked[number, key] = case.replies(npc_id, key)
            self._follows(npc_id, number, key)
        return self._asked[number, key]

    def _follows(self, npc_id: int, number: int, key: str) -> None:
        """What somebody has told opens questions for others."""
        case = self._case
        if key == "hour" and npc_id in case.heard:
            self._rows.append(str(number))
            for witness, who, _, _ in case._sights():
                if witness == npc_id:
                    self._opens(who, f"put:{number}")
            if case.leads_to(number):
                self._callers.append(case.buyer)
                self._opens(case.buyer, "from")
        if key == "why" and case.behind[npc_id][3] == theft.TALK:
            self._opens(case.behind[npc_id][4], f"talk:{number}")
        if key == "from":
            self._opens(case.thief, "sold")

    def hold(self, mine: str, theirs: str, quarter: int) -> dict:
        """Q3. Any statement the player has heard, against any other."""
        if self._named is not None:
            raise Done
        case = self._case
        if (mine not in self._rows or theirs not in self._rows or quarter not in range(4) or case.rows[mine][0] == case.rows[theirs][0]
                or not case.about(mine, quarter) or not case.about(theirs, quarter)):
            raise NotThere
        number, key = int(mine.rstrip("+")), f"hold:{mine}:{theirs}:{quarter}"
        if (number, key) not in self._asked:
            self._asked[number, key] = case.held(mine, theirs, quarter)
            if self._asked[number, key]["changes"] and f"{mine}+" not in self._rows:
                self._rows.append(f"{mine}+")
                self._opens(case.rows[mine][0], "why")
        return self._asked[number, key]

    def name(self, number: int) -> None:
        if self._named is not None:
            raise Done
        if number not in {one["id"] for one in self._case.people}:
            raise NotThere
        self._named = number

    def view(self) -> dict:
        """All that the browser may know now."""
        case = self._case
        rows = []
        for row in sorted(self._rows, key=lambda row: (int(row.rstrip("+")), row)):
            npc_id, said = case.rows[row]
            quarter = case.case.stories[npc_id].quarter if row.endswith("+") else None
            rows.append({"row": row, "id": case.number[npc_id], "name": case.full[npc_id], "short": case.short[npc_id], "cells": case.cells(said), "changed": quarter})
        silent = [{"row": None, "id": number, "name": case.full[case.whose[number]], "short": case.short[case.whose[number]], "cells": None, "changed": None}
                  for number, key in self._asked if key == "hour" and case.whose[number] not in case.heard]
        return case.start() | {
            "notebook": sorted([*rows, *silent], key=lambda row: (row["id"], row["changed"] is not None)),
            "again": [case.again(case.whose[number]) for number, key in sorted(self._asked) if key == "back"],
            "told": self._notes(), "questions": {number: self._offered(number) for number in sorted({who for who, _ in self._opened})},
            "callers": [next((one for one in case.extra if one["id"] == case.number[npc_id]), None) or case.caller for npc_id in self._callers],
            "recap": None if self._named is None else case.recap(self._named)}

    def _offered(self, number: int) -> dict:
        """The general questions, and what follows from what was told, newest first."""
        ask = [{"key": key, "text": self._case.question(self._case.whose[number], key), "asked": (number, key) in self._asked} for who, key in self._opened if who == number]
        return {"general": [one for one in ask if one["key"] in ("hour", "back")], "follow": [one for one in reversed(ask) if one["key"] not in ("hour", "back")]}

    def _notes(self) -> list[dict]:
        """What was said beside the two tables."""
        found = []
        for (number, key), answer in self._asked.items():
            said = self._case.answer(number)["more"] if key == "hour" else [] if key == "back" else answer["said"]
            if said:
                found.append({"name": answer["name"], "asked": None if key == "hour" else answer["asked"], "said": said})
        return found


def solved_by_first_answers(case: theft_proof.Case) -> bool:
    """Whether everybody's first answer is enough, without any other question. Also if nobody contradicts the thief, and only they can have done it."""
    return theft_proof.at_first(case) == (case.thief,)
