"""What a player reads when two people do something small where others can see it (M3, part 1).

lines.toml beside this file holds the words and what each line needs to be true. Jay edits it, and
its notes explain it. It is checked whenever it is read. To check it after a change:

    py -3.14 -m origin.world.lines

People decide first, for reasons of their own. Only then is a line chosen, from those that are true
of what happened. So a line never changes a choice, a feeling or an outcome, and whether one fits
depends only on what a player can see as well. Each world keeps a copy of the lines it was made
with, so a change to the file is for new worlds only.
"""
import collections
import dataclasses
import functools
import json
import pathlib
import re
import sqlite3
import tomllib

FILE = pathlib.Path(__file__).with_name("lines.toml")
# act -> the answers that others can see or hear. "none": nobody could see one. Two people who both
# raise their voices have "answered".
OUTCOMES = {"play": ("accepted", "refused"), "join": ("none", "accepted", "refused"),
            "help": ("accepted", "refused"), "argue": ("answered", "none"), "apologize": ("none",),
            "compete": ("accepted",), "protect": ("none",)}
# What others never see by itself, so it has no line (engine/friends.py). Numbers are saved: new ones go at the end.
UNSEEN = ("invite", "meet", "ask why")
ACTS, ANSWERS = (*OUTCOMES, *UNSEEN), ("none", "accepted", "refused", "answered", "put off")
# What an argument is about: decided by the facts of that moment, before any line is looked for
# (engine/social.py). Saved by number, so new ones only go at the end.
SUBJECTS = ("", "a game", "whose turn", "how to do a job", "noise or space", "chores",
            "being out of work")
PRIVATE = frozenset(SUBJECTS[5:])  # CONFIRMED: others never see a quarrel about these
TABLES = {"C": "Children", "T": "Teens", "W": "Coworkers", "N": "Neighbors", "F": "Family"}
_ACT_OF = {"P": "play", "J": "join", "H": "help", "A": "argue", "X": "apologize",
           "S": "protect", "R": "compete"}
# What a line shows if it does not say. Only those of MORE may say something else.
_SHOWN = {"play": "accepted", "help": "accepted", "argue": "answered", "apologize": "none",
          "protect": "none", "compete": "accepted"}
MORE = ("play", "join", "help", "argue")
# place -> (sector of the workplace, whether inside). None: any.
PLACES = {"Trading": ("Business", True), "Kitchen": ("Hospitality", True),
          "Outside school": ("Education", False), "Outside shop": ("Business", False),
          "Outside restaurant": ("Hospitality", False), "Outside depot": ("Transportation", False),
          "Outside workshop": ("Skilled trades", False), "Any exterior": (None, False)}
_WINTER, _SPRING, _SUMMER, _FALL = (12, 1, 2), (3, 4, 5), (6, 7, 8), (9, 10, 11)
SEASONS = {"Winter": _WINTER, "Spring": _SPRING, "Summer": _SUMMER, "Fall": _FALL,
           "Not winter": _SPRING + _SUMMER + _FALL}
WHO = ("family", "coworkers", "schoolmates", "others")
ANY_ARGUMENT = "any argument"
PLAIN_APOLOGIES = 1 / 3  # CONFIRMED: this often a plain line even where another fits. Never else
_NOT_USED = ("NH08", "NA08", "NX08")  # CONFIRMED: neighbors do not meet at a school
_ID = re.compile(r"([CTWNF])([PJHAXSR])(\d{2,})")
_AGES = re.compile(r"(\d+)(?:-(\d+)|\+)")
_MARK = re.compile(r"\{([AB])(?:\.([Hh]e|[Hh]im|[Hh]is))?\}|\{place\}")
_WORDS = {"f": {"he": "she", "him": "her", "his": "her"},
          "m": {"he": "he", "him": "him", "his": "his"}}
_THEY = {"he": "they", "him": "them", "his": "their"}
_KEYS = {"text": str, "ages": str, "place": str, "season": str, "who": list, "answer": str,
         "after": str, "swapped": bool, "mishap": bool, "subject": str, "approved": bool}


class LinesError(Exception):
    """Everything wrong with the file, one fault on each line, for whoever edits it."""


@dataclasses.dataclass(frozen=True)
class Line:
    code: str  # never shown to a player
    act: str
    answer: str
    text: str
    ages: tuple = ()  # one (youngest, oldest) for both, or one for each of the two
    place: str = ""
    season: str = ""
    who: tuple = WHO
    after: str = ""
    swapped: bool = False
    mishap: bool = False
    approved: bool = True
    subject: str = ""  # of SUBJECTS. Empty if it would suit any

    @property
    def plain(self) -> bool:
        return not self.place


@dataclasses.dataclass(frozen=True)
class Moment:
    """What others could see of one act, which is all that a line may depend on."""
    act: str
    answer: str
    ages: tuple[int, int]  # of whoever acted, and of the other
    ties: frozenset  # of WHO, by what both their pages show. "others" if they show no tie
    sector: str
    inside: bool
    month: int
    mishap: bool = False
    # For an apology: (the line of the public argument it is for, whether they were A in it).
    about: tuple[str, bool] | None = None
    # Of an argument, or of the public argument that an apology is for.
    subject: str = ""
    before: frozenset = frozenset()  # lines of what these two did together in public before


@dataclasses.dataclass(frozen=True)
class Person:
    id: int
    given: str
    family: str
    sex: str = ""

    def called(self, own: int | None = None) -> str:
        """The full name, or only the first on the page of the person with the ID `own`."""
        return self.given if self.id == own else f"{self.given} {self.family}".strip()


@dataclasses.dataclass(frozen=True)
class Lines:
    """Those that may be used, plain wording included, and those waiting for Jay."""
    lines: tuple[Line, ...]
    waiting: tuple[Line, ...] = ()

    @functools.cached_property
    def _plain(self) -> dict[tuple[str, str], Line]:
        return {(line.act, line.answer): line for line in reversed(self.lines) if line.plain}

    def plain(self, act: str, answer: str) -> Line:
        return self._plain[act, answer]

    @functools.cached_property
    def _details(self) -> dict[tuple, list[Line]]:
        """By what was done and how it was answered, so that fewer have to be tried."""
        found: dict[tuple, list[Line]] = {}
        for line in self.lines:
            if not line.plain:
                found.setdefault((line.act, line.answer, PLACES[line.place][1]), []).append(line)
        return found

    def fitting(self, moment: Moment) -> list[Line]:
        """Every detail line that is true of this."""
        key = (moment.act, moment.answer, moment.inside, moment.sector, moment.month, moment.ties,
               moment.mishap, moment.subject)
        found = self._scenes.get(key)
        if found is None:
            found = self._scenes[key] = [
                (line, *line.ages[0], *line.ages[-1])
                for line in self._details.get(key[:3], ()) if _suits_scene(line, moment)]
        (one, two), school = moment.ages, "schoolmates" in moment.ties
        # The ages here are the first question of _suits_ages, and rule out most lines at once.
        return [line for line, a, b, c, d in found
                if (a <= one <= b and c <= two <= d or c <= one <= d and a <= two <= b
                    or school and _suits_ages(line, moment))
                and (not line.after or _suits_people(line, moment))]

    @functools.cached_property
    def _scenes(self) -> dict[tuple, list[tuple]]:
        """Those that suit a kind of moment, whoever it is between, each with its ages. Filled as
        they are met."""
        return {}

    def choose(self, moment: Moment, first: float, second: float) -> Line:
        """The line for a public act, from two keyed draws in [0, 1). There always is one."""
        found = self.fitting(moment)
        if not found or moment.act == "apologize" and first < PLAIN_APOLOGIES:
            return self.plain(moment.act, moment.answer)
        # An apology for a public argument takes the line written for that very argument.
        own = moment.about[0] if moment.about else None
        found = [line for line in found if own and line.after == own] or found
        return found[int(second * len(found))]


def _within(age: int, limits: tuple[int, int]) -> bool:
    return limits[0] <= age <= limits[1]


def _suits_ages(line: Line, moment: Moment) -> bool:
    one, two = moment.ages
    first, last = line.ages[0], line.ages[-1]
    if (first[0] <= one <= first[1] and last[0] <= two <= last[1]
            or last[0] <= one <= last[1] and first[0] <= two <= first[1]):
        return True
    if "schoolmates" not in moment.ties:
        return False
    # CONFIRMED: classmates of 12 and 13 use either school table, and those of 17 and 18 the teens'.
    pair = tuple(sorted(moment.ages))
    return (
        pair == (12, 13) and line.code[0] in "CT" and any(_within(a, first) for a in pair)
        or pair == (17, 18) and line.code[0] == "T" and _within(17, first))


def fits(line: Line, moment: Moment) -> bool:
    """Whether a detail line is true of this. Nothing private is looked at."""
    return _suits_scene(line, moment) and _suits_people(line, moment)


def _suits_scene(line: Line, moment: Moment) -> bool:
    sector, inside = PLACES[line.place]
    return ((line.act, line.answer) == (moment.act, moment.answer) and inside == moment.inside
            and sector in (None, moment.sector) and bool(moment.ties.intersection(line.who))
            and (not line.season or moment.month in SEASONS[line.season])
            and (moment.mishap or not line.mishap)
            and (not line.subject or line.subject == moment.subject or moment.mishap))


def _suits_people(line: Line, moment: Moment) -> bool:
    """Their ages, and what they did before."""
    if not _suits_ages(line, moment):
        return False
    if not line.after:
        return True
    if line.act != "apologize":
        return line.after in moment.before
    if moment.about is None:
        return False
    argument, was_first = moment.about
    return line.after == ANY_ARGUMENT or (argument == line.after and was_first != line.swapped)


def fill(text: str, a: Person, b: Person, place: str,
         own: int | None = None) -> tuple[list, list[Person]]:
    """(the line in pieces, whoever it does not name in full). A piece is a str, or a (Person, name)
    where someone is first named: by full name, and afterwards by first name. Inside a quotation
    only the first name is spoken. Whoever has the ID `own`, whose page it is, always goes by first
    name. If the two share a first name, the full one is always used."""
    pieces, named, spoken, at = [], [], False, 0
    both = {"A": a, "B": b}

    def add(words: str) -> None:
        if pieces and isinstance(pieces[-1], str):
            pieces[-1] += words
        elif words:
            pieces.append(words)

    for mark in _MARK.finditer(text):
        between = text[at:mark.start()]
        add(between)
        for quote in re.findall("[“”]", between):
            spoken = quote == "“"
        at = mark.end()
        if mark[0] == "{place}":
            add(place)
            continue
        person = both[mark[1]]
        if mark[2]:
            word = _WORDS.get(person.sex, _THEY)[mark[2].lower()]
            add(word.capitalize() if mark[2][0].isupper() else word)
        elif spoken:
            add(person.given)
        elif person not in named:
            named.append(person)
            pieces.append((person, person.called(own if a.given != b.given else None)))
        else:
            add(f"{person.given} {person.family}".strip() if a.given == b.given else person.given)
    add(text[at:])
    return pieces, [person for person in (a, b) if person not in named]


# Reading and checking the file

def _read_ages(text: str) -> tuple | None:
    found = []
    for part in text.split(" and "):
        match = _AGES.fullmatch(part)
        if not match:
            return None
        found.append((int(match[1]), int(match[2] or 200)))
    return tuple(found) if len(found) <= 2 and all(6 <= a <= b for a, b in found) else None


def _wording(text: str, *, plain: bool) -> list[str]:
    """What is wrong with the words themselves."""
    wrong = []
    rest = _MARK.sub("", text)
    if "{" in rest or "}" in rest:
        wrong.append("it has a marker that is not {A}, {B}, {A.he}, {A.him}, {A.his} or the like")
    if '"' in text:
        wrong.append("use curly quotes, “ and ”")
    if [q for q in text if q in "“”"] != ["“", "”"] * text.count("“"):
        wrong.append("its quotes do not open and close in pairs")
    wrong += [f"it does not name {{{who}}}" for who in "AB" if f"{{{who}}}" not in text]
    if ("{place}" in text) != plain:
        wrong.append("it does not say {place}" if plain else "the game adds {place} itself")
    if text != " ".join(text.split()) or not text.endswith((".", "!", "?", "”")):
        wrong.append("it has stray spaces, or no full stop at the end")
    return wrong


def _line(code: str, given: dict) -> tuple[Line | None, list[str]]:
    match = _ID.fullmatch(code)
    if not match:
        return None, ["an ID is a table (C T W N F), an act (P J H A X S R) and a number, like CP16"]
    if code in _NOT_USED:
        return None, ["it was left out, because neighbors do not meet at a school"]
    act = _ACT_OF[match[2]]
    if unknown := given.keys() - _KEYS.keys():
        return None, [f"it has an unknown entry: {', '.join(sorted(unknown))}"]
    if wrong := [f"{key} has the wrong kind of value" for key, value in given.items()
                 if type(value) is not _KEYS[key]]:
        return None, wrong
    if missing := [key for key in ("text", "ages", "place") if key not in given]:
        return None, [f"it has no {key}" for key in missing]
    ages, wrong = _read_ages(given["ages"]), _wording(given["text"], plain=False)
    if ages is None:
        wrong.append(f"its ages, {given['ages']!r}, are not understood")
    elif act in ("play", "join", "compete") and all(oldest > 12 for _, oldest in ages):
        wrong.append("in Part 1 only children of 6 to 12 play, race or ask to join, or a brother "
                     "or sister with one of them")
    elif act == "protect" and any(oldest > 18 for _, oldest in ages):
        wrong.append("only pupils stand up for each other, so its ages end at 18 or before")
    if act == "protect" and given["place"] != "Outside school":
        wrong.append("somebody only stands up for another at \"Outside school\"")
    if act in ("protect", "compete") and given.get("who") != ["family"]:
        wrong.append("only brothers and sisters do this, so who must be [\"family\"]")
    for key, known in (("place", PLACES), ("season", SEASONS)):
        if key in given and given[key] not in known:
            wrong.append(f"its {key}, {given[key]!r}, is not one of: {', '.join(known)}")
    who = given.get("who", list(WHO))
    if not who or any(one not in WHO for one in who):
        wrong.append(f"who must be some of: {', '.join(WHO)}")
    answer = given.get("answer", _SHOWN.get(act))
    if answer is None:
        wrong.append("it does not say which answer it shows")
    elif answer not in (OUTCOMES[act] if act in MORE else (_SHOWN[act],)):
        wrong.append(f"its answer, {answer!r}, cannot be shown by a line of this kind")
    if given.get("mishap") and act != "apologize":
        wrong.append("only an apology can be for a mishap")
    subject = given.get("subject")
    if subject is not None and act not in ("argue", "apologize"):
        wrong.append("only an argument or an apology has a subject")
    elif subject is not None and (subject not in SUBJECTS[1:] or subject in PRIVATE):
        wrong.append(f"its subject, {subject!r}, is not one of: "
                     + ", ".join(one for one in SUBJECTS[1:] if one not in PRIVATE))
    if subject is not None and given.get("mishap"):
        wrong.append("a mishap has no subject")
    if given.get("swapped") and "after" not in given:
        wrong.append("swapped says nothing without after")
    if wrong:
        return None, wrong
    return Line(code, act, answer, given["text"], ages, given["place"], given.get("season", ""),
                tuple(who), given.get("after", ""), given.get("swapped", False),
                given.get("mishap", False), given.get("approved", False),
                given.get("subject", "")), []


def _after(line: Line, all_lines: dict[str, Line]) -> str | None:
    """What is wrong with the earlier act that a line needs."""
    wanted = {"apologize": "argue", "join": "play"}.get(line.act)
    if wanted is None:
        return "only an apology or asking to join can need something earlier"
    if line.after == ANY_ARGUMENT:
        return None if wanted == "argue" else f"it needs {line.after}, which only suits an apology"
    earlier = all_lines.get(line.after)
    if earlier is None or earlier.act != wanted:
        return f"it needs {line.after}, which is not a line for {wanted} in this file"
    if line.act == "join" and earlier.answer != "accepted":
        return f"it needs {line.after}, a game that was turned down"
    if line.approved and not earlier.approved:
        return f"it needs {line.after}, which is waiting for Jay"
    return None


def read(path: pathlib.Path | None = None) -> Lines:
    """The lines, or LinesError with everything that is wrong."""
    path = path or FILE
    try:
        data = tomllib.loads(path.read_text("utf-8-sig"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise LinesError(f"{path.name} cannot be read: {error}") from error
    wrong, plain, found = [], [], {}
    if data.keys() - {"plain", "lines"}:
        wrong.append(f"unknown part: {', '.join(sorted(data.keys() - {'plain', 'lines'}))}")
    given = {(act, answer): text for act, texts in data.get("plain", {}).items()
             for answer, text in texts.items()}
    for act, answers in OUTCOMES.items():
        for answer in answers:
            text = given.pop((act, answer), None)
            if not isinstance(text, str):
                wrong.append(f"plain.{act}: there is no wording for {answer!r}")
                continue
            wrong += [f"plain.{act}, {answer}: {what}" for what in _wording(text, plain=True)]
            plain.append(Line(f"plain.{act}.{answer}", act, answer, text))
    wrong += [f"plain.{act}: {answer!r} cannot happen" for act, answer in given]
    for code, entries in data.get("lines", {}).items():
        line, faults = _line(code, entries if isinstance(entries, dict) else {})
        wrong += [f"{code}: {fault}" for fault in faults]
        if line:
            found[code] = line
    for line in found.values():
        if line.after and (fault := _after(line, found)):
            wrong.append(f"{line.code}: {fault}")
    for text, times in collections.Counter(line.text for line in found.values()).items():
        if times > 1:
            same = [line.code for line in found.values() if line.text == text]
            wrong.append(f"{' and '.join(same)}: the same words twice")
    if wrong:
        raise LinesError("\n".join(wrong))
    return Lines((*plain, *(line for line in found.values() if line.approved)),
                 tuple(line for line in found.values() if not line.approved))


# A world's own copy

def copy_into(conn: sqlite3.Connection, lines: Lines) -> None:
    """Only what may be used. Afterwards the world never looks at the file again."""
    conn.executemany("INSERT INTO moment_line (number, code, line) VALUES (?, ?, ?)", (
        (number, line.code, json.dumps(dataclasses.asdict(line), ensure_ascii=False))
        for number, line in enumerate(lines.lines, 1)))


def _stored(text: str) -> Line:
    given = json.loads(text)
    return Line(**given | {"ages": tuple(map(tuple, given["ages"])), "who": tuple(given["who"])})


def of_world(conn: sqlite3.Connection) -> dict[int, Line]:
    """number -> the line, as the world was made with it."""
    return dict(_kept(conn)[0])


def to_choose_from(conn: sqlite3.Connection) -> Lines:
    """The same lines, to choose from."""
    return _kept(conn)[1]


def _kept(conn: sqlite3.Connection) -> tuple[dict[int, Line], Lines]:
    return _understood(tuple(conn.execute("SELECT number, line FROM moment_line ORDER BY number")))


@functools.lru_cache(maxsize=4)  # a world never changes its lines, and is moved forward many times
def _understood(rows: tuple[tuple[int, str], ...]) -> tuple[dict[int, Line], Lines]:
    numbered = {number: _stored(line) for number, line in rows}
    return numbered, Lines(tuple(numbered.values()))


if __name__ == "__main__":
    try:
        kept = read()
    except LinesError as problem:
        raise SystemExit(f"The lines cannot be used:\n{problem}")
    details = [line for line in kept.lines if not line.plain]
    print(f"The lines are good: {len(details)} approved, {len(kept.waiting)} waiting for Jay,",
          f"{len(kept.lines) - len(details)} plain.")
