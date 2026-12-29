"""Asking people about a public moment they were part of (docs/superpowers/specs/2026-12-28-asking-people.md).

Everything here only reads. The person's saved side of the moment gives the answer, and only when
they tell it. Whether they tell, hold back or refuse is settled first, from the moment, their traits
and how that moment changed their feelings, so silence says nothing about what lies behind it.
A moment's address is made only from what its page shows, public numbers included. The answers and
the player's file go by another key, made with the internal numbers as before there were public ones,
and no page shows that one.
"""
import collections
import dataclasses
import functools
import hashlib
import json
import pathlib

from origin.config import CONFIG_PATH
from origin.engine import calendar
from origin.engine.rng import draw
from origin.engine.social_rules import MILD, TRAITS, Mind, pick, pull, weigh
from origin.store import encounters
from origin.store.asked import Kept
from origin.world import answers, lines

QUESTIONS = {"about": "What was it about?", "wrong": "Who was in the wrong?",
             "accepted": "Did you accept the apology?"}
NOTHING = Kept()


class NotThere(Exception):
    """No such moment, person or question. It never says which, or why."""


@dataclasses.dataclass(frozen=True)
class Rules:
    """How often people tell, hold back and refuse, in shares of 100, before personality; and what
    limits asking. Not saved with a world, so a change reaches every world."""
    tell: float
    hold: float
    refuse: float
    questions_a_year: int
    months: int
    youngest: int
    resentful_from: int  # resentment that the moment itself added


def read_rules(path: pathlib.Path | None = None) -> Rules:
    given = json.loads((path or CONFIG_PATH).read_text("utf-8"))["asking"]
    return Rules(**{field.name: given[field.name] for field in dataclasses.fields(Rules)})


@functools.cache
def rules() -> Rules:
    return read_rules()


# How someone answers

def manner(seed: int, npc_id: int, moment: str, question: str, traits: frozenset,
           resentment: int) -> str:
    """"tell", "hold" or "refuse". It is never given the answer."""
    kept, mind = rules(), Mind(traits, {})
    weights = dict(weigh([
        ("tell", kept.tell, pull(mind, ("Outgoing",))[0]),
        ("hold", kept.hold, pull(mind, ("Reserved", "Diplomatic"))[0]),
        ("refuse", kept.refuse, pull(mind, ("Stubborn",))[0]
         * (MILD if resentment >= kept.resentful_from else 1))]))
    talks = weights["tell"] + weights["hold"]
    if pick([("refuse", weights["refuse"]), ("talk", talks)],
            draw(seed, npc_id, f"asked:{moment}", 0)) == "refuse":
        return "refuse"  # the whole moment, whatever the question
    return pick([("tell", weights["tell"]), ("hold", weights["hold"])],
                draw(seed, npc_id, f"asked:{moment}:{question}", 0))


# Where a moment can be asked about

@dataclasses.dataclass(frozen=True)
class Seen:
    """A public moment as someone's page has it. What was done and what it was about come from the
    line, which shows them, and never from what the world saved about it."""
    encounter_id: int
    at: int
    act: str
    place: str
    text: str
    subject: str  # that the line shows, or nothing


@dataclasses.dataclass(frozen=True)
class Talk:
    seen: Seen
    people: tuple[int, int]  # whoever acted, and the other
    key: str  # in the player's file and for the draws, never on a page
    person: int  # whose address it has: the lower public number, which says nothing of who did what
    address: str
    same: tuple[int, int]  # (which of the identical ones that day, how many), as they happened
    open: bool  # to questions, now


def _code(content) -> str:
    return hashlib.blake2b(json.dumps(content).encode(), digest_size=8).hexdigest()


def talks(view, seen: list[Seen]) -> dict[int, Talk]:
    """By encounter, those of `seen` that are of a kind to ask about. `seen` is one person's, newest
    first, with whole days."""
    found = [one for one in reversed(seen) if one.act in ("argue", "apologize")]
    if view.example:  # written by hand, so nobody in it thought anything
        return {}
    contents = {}
    for one in found:
        people = tuple(npc_id for npc_id, in view.conn.execute(
            "SELECT npc_id FROM encounter_side WHERE encounter_id = ? AND role < 2 ORDER BY role",
            (one.encounter_id,)))
        contents[one.encounter_id] = (calendar.to_date(one.at).isoformat(), *people, one.text,
                                      one.place)
    total, number, made = collections.Counter(contents.values()), collections.Counter(), {}
    for one in found:
        content = contents[one.encounter_id]
        number[content] += 1
        people = content[1:3]
        shown = [view.numbers.person(npc_id) for npc_id in people]
        made[one.encounter_id] = Talk(
            one, people, _code([*content, number[content]]), min(shown),
            _code([content[0], *shown, *content[3:], number[content]]),
            (number[content], total[content]),
            _recent(view, one.at) and any(_old_enough(view, npc_id) for npc_id in (
                people if one.act == "argue" else people[1:])))
    return made


def _recent(view, at: int) -> bool:
    since = calendar.add_months(view.now, -rules().months)
    return calendar.to_date(at) >= calendar.to_date(since)


def _old_enough(view, npc_id: int) -> bool:
    born, died = view.conn.execute("SELECT birth_time, death_time FROM npc WHERE id = ?",
                                   (npc_id,)).fetchone()
    return died is None and calendar.age(born, view.now) >= rules().youngest


def questions(view, talk: Talk, who: int) -> list[str]:
    """What this person can be asked, whatever has been asked before."""
    if not talk.open or not _old_enough(view, who):
        return []
    if talk.seen.act == "apologize":
        return ["accepted"] if who == talk.people[1] else []
    # By the line alone. The saved subject never decides it.
    return ["about", "wrong"] if view.has_subjects and not talk.seen.subject else ["wrong"]


def _find(view, person: int, address: str) -> Talk | None:
    npc_id = view.numbers.whose(person)
    return None if npc_id is None else next(
        (talk for talk in talks(view, view.seen(npc_id)).values()
         if (talk.person, talk.address) == (person, address)), None)


def as_kept(view, person: int, address: str, who: int) -> tuple[int, str]:
    """(who, which moment) as the player's file names them."""
    talk, npc_id = _find(view, person, address), view.numbers.whose(who)
    if talk is None or npc_id not in talk.people:
        raise NotThere
    return npc_id, talk.key


# What the page shows, and one answer

def page(view, person: int, address: str, kept: Kept) -> dict | None:
    """Everything on the page of one moment. None if there is nothing to ask and nothing was."""
    talk = _find(view, person, address)
    if talk is None or not talk.open and talk.key not in kept.moments:
        return None
    today, refusing = view.as_of == view.now, answers.read()["refuse"]
    year, people = calendar.to_date(view.now).year, []
    for npc_id in talk.people:
        given = kept.about(npc_id, talk.key)
        asked = {entry["question"] for entry in given}
        young = not given and not _old_enough(view, npc_id)
        closed = any(entry["said"] in refusing for entry in given)
        people.append(view.stands(npc_id) | {
            "young": young,
            # Whoever apologized never learns whether it was accepted.
            "nothing": not young and talk.seen.act == "apologize" and npc_id == talk.people[0],
            "answers": [{"question": QUESTIONS[entry["question"]], "said": entry["said"],
                         "asked": entry["asked"]} for entry in given],
            "questions": [] if closed or not today else [
                {"id": question, "text": QUESTIONS[question]}
                for question in questions(view, talk, npc_id) if question not in asked]})
    return {"person": person, "key": address, "kind": talk.seen.act,
            "date": calendar.to_date(talk.seen.at).isoformat(), "same": talk.same,
            **view.told(None, talk.seen), "people": people, "open": talk.open, "today": today,
            "year": year, "left": max(0, rules().questions_a_year - kept.spent(year)),
            "months": rules().months, "fault": kept.fault}


def has_refused(kept: Kept, who: int, key: str) -> bool:
    refusing = answers.read()["refuse"]
    return any(entry["said"] in refusing for entry in kept.about(who, key))


def reply(view, person: int, address: str, who: int, question: str) -> str:
    """What this person says to this question: always the same in the same world."""
    talk, who = _find(view, person, address), view.numbers.whose(who)
    if talk is None or who not in talk.people or question not in questions(view, talk, who):
        raise NotThere
    how, why = intent(view, talk, who, question)
    name = _told(view, talk, question, why) if how == "tell" else how
    texts = answers.read()[name]
    text = texts[int(draw(view.seed, who, f"answer:{talk.key}:{question}", 0) * len(texts))]
    other = talk.people[talk.people[0] == who]
    return answers.say(text, view.person(who), view.person(other))


def intent(view, talk: Talk, who: int, question: str) -> tuple[str, int]:
    """(tell, hold or refuse; their saved view, which played no part in that)."""
    resentment, why = view.conn.execute(
        "SELECT resentment, why FROM encounter_side WHERE encounter_id = ? AND npc_id = ?",
        (talk.seen.encounter_id, who)).fetchone()
    traits = frozenset(row[0] for row in view.conn.execute(
        "SELECT trait_id FROM trait WHERE npc_id = ?", (who,)))
    return manner(view.seed, who, talk.key, question, frozenset(
        name for name, number in TRAITS.items() if number in traits), resentment), why


def _told(view, talk: Talk, question: str, why: int) -> str:
    """The set of answers that is true for them. If the save does not say, they hold back."""
    if question == "about":
        subject, = view.conn.execute("SELECT subject FROM encounter WHERE id = ?",
                                     (talk.seen.encounter_id,)).fetchone()
        name = lines.SUBJECTS[subject or 0]
        return name if name in answers.ABOUT else "hold"
    return {encounters.OWN_FAULT: "me", encounters.THEIR_FAULT: "other", encounters.ACCEPTED: "yes",
            encounters.NOT_ACCEPTED: "no"}.get(encounters.why(why)[1], "hold")
