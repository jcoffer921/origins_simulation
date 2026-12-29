"""What people say when they are asked about a public moment they were part of.

answers.toml beside this file holds the words, all approved by Jay. It is checked whenever it is
read. To check it after a change:

    py -3.14 -m origin.world.answers

Who tells, holds back or refuses is decided in knowledge/asking.py, before any words are chosen.
"""
import collections
import pathlib
import re
import tomllib

from origin.world import lines

FILE = pathlib.Path(__file__).with_name("answers.toml")
ABOUT = tuple(subject for subject in lines.SUBJECTS if subject and subject not in lines.PRIVATE)
SETS = (*ABOUT, "me", "other", "yes", "no", "hold", "refuse")
_MARK = re.compile(r"\{B(\.(he|him|his|He|Him|His))?\}")


class AnswersError(Exception):
    """Everything wrong with the file, one fault on each line, for whoever edits it."""


def read(path: pathlib.Path | None = None) -> dict[str, tuple[str, ...]]:
    """The answers of each of SETS, or AnswersError with everything that is wrong."""
    path = path or FILE
    try:
        data = tomllib.loads(path.read_text("utf-8-sig"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise AnswersError(f"{path.name} cannot be read: {error}") from error
    wrong = [f"[{name}] is not one of the sets" for name in data if name not in SETS]
    found = {}
    for name in SETS:
        given = data.get(name)
        if not isinstance(given, dict) or not given:
            wrong.append(f"[{name}] has no answers")
            continue
        for code, text in given.items():
            wrong += [f"{code}: {fault}" for fault in _faults(text)]
        found[name] = tuple(given.values())
    words = collections.Counter(text for texts in found.values() for text in texts
                                if isinstance(text, str))
    wrong += [f"the same words twice: {text}" for text, times in words.items() if times > 1]
    if wrong:
        raise AnswersError("\n".join(wrong))
    return found


def _faults(text) -> list[str]:
    if not isinstance(text, str) or not text.strip():
        return ["it has no words"]
    faults = [f"{mark} is not something an answer can use"
              for mark in re.findall(r"\{[^}]*\}?|\}", _MARK.sub("", text))]
    if re.search('[“”"]', text):
        faults.append("the game adds the quotation marks")
    if re.search(r"\bagain\b", text, re.I):
        faults.append("it says “again”, which tells of something earlier")
    return faults


def say(text: str, speaker: lines.Person, other: lines.Person) -> str:
    """The words, with the other person's name as the speaker would say it."""
    pieces, _ = lines.fill(text, speaker, other, "", other.id)
    return "".join(piece if isinstance(piece, str) else piece[1] for piece in pieces)


if __name__ == "__main__":
    try:
        kept = read()
    except AnswersError as problem:
        raise SystemExit(f"The answers cannot be used:\n{problem}")
    print(f"The answers are good: {sum(map(len, kept.values()))} in {len(kept)} sets.")
