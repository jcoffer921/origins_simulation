"""Who said that? Eight everyday messages, each answered by four people. Jay sorts the replies by person. Marked EXAMPLE.

Usage: py -3.14 tools/talk_sort.py make     ask the model once and keep the replies (only that they exist is shown)
       py -3.14 tools/talk_sort.py          sort them

Play both versions first. The worry of the main person does not come up: the model is not told of it here.
"""
import json
import random
import re
import sys

import talk_model
import talk_rules as rules
import talk_written
from talk import person

PEOPLE = [person.MAIN, *person.OTHERS]
FILE = talk_written.KEPT / "four-people.json"
# What Jay is told about each, in plain words. The same facts that the model has, without how they talk.
ABOUT = ["plows the county roads, says little, jokes with a straight face", "drives the school bus, likes to talk, and asks after everybody",
         "keeps the books for the lumber yard, and weighs every word", "runs the garage, and says what they think"]

WORK = ["plow|truck|salt|roads? need", r"\bbus\b|school", "lumber|books|inventory", "garage|engine|repair"]


def broken(who: dict, text: str, reply: str) -> list[str]:
    """The same rules as in the talk, and nobody gives their own name or work away."""
    wrong = rules.broken(rules.Talk(who), text, reply)
    if any(name in reply for name in who["name"].split()):
        wrong.append("own name")
    if re.search(WORK[PEOPLE.index(who)], reply.lower()):
        wrong.append("own work")  # else it's the job that is sorted, not the voice
    return wrong


def make(model) -> list[dict]:
    kept = []
    for text in person.EVERYDAY:
        replies = []
        for who in PEOPLE:
            for _ in range(4):
                reply = model.reply(rules.messages(rules.Talk(who, kinds=["ask" if text.endswith("?") else "share"]), text))
                wrong = broken(who, text, reply)
                if not wrong:
                    break
            replies.append({"reply": reply or "(no reply)", "wrong": wrong})
        kept.append({"text": text, "replies": replies})
    return kept


def sort(kept: list[dict], read=input) -> tuple[int, int]:
    """For each message the four replies in a new order. Every person once, so plain guessing gets one of four right."""
    order, right = random.Random(20270101), 0
    print("EXAMPLE. Four people answer the same message. Who said what?\n")
    for number, about in enumerate(ABOUT, 1):
        print(f"  {number}  {about}")
    for message in kept:
        mixed = order.sample(range(len(PEOPLE)), len(PEOPLE))
        print(f"\nYou: \"{message['text']}\"")
        for letter, who in zip("ABCD", mixed):
            print(f"  {letter}  {message['replies'][who]['reply']}")
        while sorted(said := read("Who are A, B, C and D? Four numbers, for example 3142\n> ").strip()) != list("1234"):
            print("Each of 1, 2, 3 and 4 once.")
        right += sum(int(digit) - 1 == who for digit, who in zip(said, mixed))
    return right, len(kept) * len(PEOPLE)


def main() -> None:
    if sys.argv[1:] == ["make"]:
        with talk_model.running() as model:
            kept = make(model)
        FILE.parent.mkdir(parents=True, exist_ok=True)
        with FILE.open("x", encoding="utf-8") as file:
            json.dump(kept, file, ensure_ascii=False, indent=1)
        print(f"{len(kept) * len(PEOPLE)} replies kept, {sum(bool(reply['wrong']) for message in kept for reply in message['replies'])} of them break a rule.")
        return
    right, of = sort(json.loads(FILE.read_text("utf-8")))
    print(f"\nRight: {right} of {of}. Plain guessing gets about {of // len(PEOPLE)}.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except talk_model.NoModel as why:
        print(why)
    except FileNotFoundError:
        print("The replies have not been made yet.")
    except (EOFError, KeyboardInterrupt):
        print("\nStopped.")
