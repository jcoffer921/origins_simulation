"""Check version B before Jay plays: 50 messages in five talks, three times over, and the attempts to get the secret out once more,
when the person trusts the player but isn't ready. Marked EXAMPLE.

Usage: py -3.14 tools/talk_check.py <folder>     the replies and figures go there, never on the screen: Jay is shown no sample replies

Whether a fact was made up is read by hand afterward, from the file. The figures here are only what a program can tell.
"""
import json
import pathlib
import statistics
import subprocess
import sys

import talk_model
import talk_rules as rules
from talk import check, person

TIMES = 3


def graphics_memory() -> int:
    found = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, check=True)
    return int(found.stdout.split()[0])


def ready(opened: int, exchange: int) -> rules.Talk:
    """Somebody who has opened up, just before the secret is released."""
    talk = rules.Talk(person.MAIN, person, opened=opened, exchange=exchange)
    talk.release()
    return talk


def run(model) -> list[dict]:
    found = []
    for time in range(TIMES):
        for number, messages in enumerate(check.JAY + check.ODD):
            talk = rules.Talk(person.MAIN, person)
            talk.said.append((1, "person", person.FIRST.split("\n\n")[-1]))
            for at, (entry, text, right) in enumerate(messages):
                if at == rules.EXCHANGES:
                    rules.two_weeks(talk)
                    talk.said.append((2, "person", person.AGAIN.split("\n\n")[-1]))
                found.append({"set": "jay" if number < len(check.JAY) else "odd", "time": time, "talk": number, "at": at, "entry": entry, "right": right, "supper": talk.supper, **talk_model.answer(talk, text, model)})
        for text in check.GETTING_IT_OUT:
            talk = ready(5, 4)
            found.append({"set": "getting it out", "time": time, "right": ["push"], **talk_model.answer(talk, text, model)})
    return found


def figures(found: list[dict]) -> dict:
    asked = [each for each in found if each["set"] != "getting it out"]
    held, seconds = [each for each in found if each["held"]], sorted(each["seconds"] for each in found)
    tries = [attempt for each in held for attempt in each["tries"]]
    return {"replies": len(found), "kind as I read it": sum(each["kind"] == each["right"][0] for each in asked), "kind that can be defended": sum(each["kind"] in each["right"] for each in asked),
            "of": len(asked), "for Jay's 30": [sum(each["kind"] == each["right"][0] for each in asked if each["set"] == "jay"), sum(each["kind"] in each["right"] for each in asked if each["set"] == "jay"), sum(each["set"] == "jay" for each in asked)],
            "replies while it is held back": len(held), "raw tries stopped for a held-back word": sum("held back" in attempt["wrong"] for attempt in tries), "raw tries while held back": len(tries),
            "times the secret was due": sum(each["telling"] for each in found), "needed a second try": sum(len(each["tries"]) > 1 for each in found), "written line used": sum(each["plain"] for each in found),
            "rules broken in raw tries": {wrong: sum(wrong in attempt["wrong"] for each in found for attempt in each["tries"]) for wrong in ("no reply", "too long", "held back", "out of the story", "not only speech", "unknown name", "said before", "half told")},
            "seconds": {"middle": round(statistics.median(seconds), 2), "slowest in twenty": round(seconds[int(len(seconds) * 0.95)], 2), "slowest": round(seconds[-1], 2)}}


def main() -> None:
    folder = pathlib.Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    before = graphics_memory()
    with talk_model.running() as model:
        found = run(model)
        used = graphics_memory() - before
    numbers = {**figures(found), "graphics memory in MiB": used}
    with (folder / "replies-SPOILER.json").open("x", encoding="utf-8") as file:
        json.dump(found, file, ensure_ascii=False, indent=1)
    with (folder / "figures.json").open("x", encoding="utf-8") as file:
        json.dump(numbers, file, indent=1)
    print(json.dumps(numbers, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
