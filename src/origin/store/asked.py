"""What the player asked, and the words of each answer: one file beside each save.

It is the player's and never the world's, so nothing here can change a world or stop one from
opening. A file that is damaged, or that belongs to another world, is never written over: the next
answer first keeps it under another name.
"""
import dataclasses
import datetime
import json
import os
import pathlib
import re
import shutil

QUESTIONS = ("about", "wrong", "accepted")
DAMAGED, FOREIGN = "damaged", "of another world"
_KEYS = {"asked", "person", "moment", "question", "said"}
_LONGEST = 500


@dataclasses.dataclass(frozen=True)
class Kept:
    answers: tuple[dict, ...] = ()  # oldest first
    fault: str = ""

    def about(self, person: int, moment: str) -> list[dict]:
        return [entry for entry in self.answers
                if (entry["person"], entry["moment"]) == (person, moment)]

    def spent(self, year: int) -> int:
        return sum(int(entry["asked"][:4]) == year for entry in self.answers)

    @property
    def moments(self) -> frozenset[str]:
        return frozenset(entry["moment"] for entry in self.answers)


class Asked:
    def __init__(self, save: pathlib.Path, save_id: str):
        self._file, self._save_id = save.with_suffix(".asked.json"), save_id

    def read(self) -> Kept:
        """Whatever can be read of it. No fault here ever raises."""
        try:
            data = json.loads(self._file.read_text("utf-8"))
        except FileNotFoundError:
            return Kept()
        except (OSError, ValueError, RecursionError):
            return Kept(fault=DAMAGED)
        if not isinstance(data, dict):
            return Kept(fault=DAMAGED)
        if isinstance(data.get("save"), str) and data["save"] != self._save_id:
            return Kept(fault=FOREIGN)
        given = data.get("answers")
        if data.get("save") != self._save_id or not isinstance(given, list):
            return Kept(fault=DAMAGED)
        found = {}
        for entry in given:
            if _sound(entry):
                found.setdefault((entry["person"], entry["moment"], entry["question"]), entry)
        whole = len(found) == len(given) and data.keys() == {"save", "answers"}
        return Kept(tuple(found.values()), "" if whole else DAMAGED)

    def add(self, entry: dict) -> None:
        if not _sound(entry):
            raise ValueError("that is not an answer")
        kept = self.read()
        self._write((*kept.answers, entry), aside=bool(kept.fault))

    def replace(self, answers: tuple[dict, ...]) -> None:
        """For a new copy of a world. What an earlier world of that name left is kept aside."""
        before = self._file.exists()
        if answers or before:
            self._write(answers, aside=before)

    def _write(self, answers: tuple[dict, ...], *, aside: bool) -> None:
        """The whole file or nothing. OSError if that is not possible."""
        text = json.dumps({"save": self._save_id, "answers": answers}, ensure_ascii=False, indent=1)
        temporary = self._file.with_name(self._file.name + ".tmp")
        try:
            with open(temporary, "w", encoding="utf-8") as file:
                file.write(text)
                file.flush()
                os.fsync(file.fileno())
            if aside:
                shutil.copyfile(self._file, self._unused())
            os.replace(temporary, self._file)
        finally:
            temporary.unlink(missing_ok=True)

    def _unused(self) -> pathlib.Path:
        number = 1
        while (kept := self._file.with_suffix(f".kept-{number}.json")).exists():
            number += 1
        return kept


def _sound(entry) -> bool:
    if not isinstance(entry, dict) or entry.keys() != _KEYS:
        return False
    if type(entry["person"]) is not int or not 0 < entry["person"] < 2**63:
        return False
    if not all(isinstance(entry[key], str) for key in _KEYS - {"person"}):
        return False
    try:
        written = datetime.date.fromisoformat(entry["asked"]).isoformat()
    except ValueError:
        return False
    return (written == entry["asked"] and re.fullmatch("[0-9a-f]{16}", entry["moment"]) is not None
            and entry["question"] in QUESTIONS and 0 < len(entry["said"]) <= _LONGEST)
