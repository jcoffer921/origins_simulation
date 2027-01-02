"""One conversation, version A: every line written by hand. Marked EXAMPLE, outside the game.

Usage: py -3.14 tools/talk_written.py           play it, as plain text
       py -3.14 tools/talk_written.py count     how many lines it took

The lines are in tools/talk/written.py. Jay judges them by playing and does not read them first.
"""
import json
import pathlib
import sys
import time

from talk import written

KEPT = pathlib.Path(__file__).resolve().parents[1] / "bench-results" / "talk"
QUESTIONS = ("Did they take in what you said?", "Did you want to know more about them?",
             "Was there a reply that broke it? Which one?", "Would you talk to them again?")


def offered(place: str, second: bool, told: bool) -> list[tuple]:
    hidden = "unless told" if told else "if told"
    return [choice for choice in (written.TWO if second else written.ONE)[place] if hidden not in choice[3:]]


def ask_four(version: str, talk: list[str], read=input) -> pathlib.Path:
    """The four questions, and the talk itself so that a reply can be found again. Kept on this computer only."""
    print("\n=== Four questions")
    answers = {question: read(f"{question}\n> ").strip() for question in QUESTIONS}
    KEPT.mkdir(parents=True, exist_ok=True)
    path = KEPT / f"{version}-{time.strftime('%Y%m%d-%H%M%S')}.json"
    with path.open("x", encoding="utf-8") as file:  # never over an older one
        json.dump({"version": version, "answers": answers, "talk": talk}, file, ensure_ascii=False, indent=1)
    print(f"\nYour answers and the conversation are kept in {path}. Nothing is sent anywhere.")
    return path


def choose(choices: list[tuple], read=input) -> tuple:
    for number, choice in enumerate(choices, 1):
        print(f"  {number}  {choice[0]}")
    while True:
        said = read("> ").strip()
        if said.isdecimal() and 1 <= int(said) <= len(choices):
            return choices[int(said) - 1]
        print(f"Type a number from 1 to {len(choices)}.")


def play(read=input) -> list[str]:
    talk, told = [], False

    def show(text: str) -> None:
        talk.append(text)
        print(f"\n{text}\n")

    def meeting(place, second: bool):
        nonlocal told
        while isinstance(place, str):
            choice = choose(offered(place, second, told), read)
            talk.append("You: " + choice[0])
            show(choice[1])
            place, told = choice[2], told or "told" in choice[3:]
        return place

    print("EXAMPLE, version A. A test outside the game.")
    show(written.FIRST)
    remembered, supper = meeting("start", False)
    show(written.AGAIN + "\n\n" + written.REMEMBERS[remembered] + "\n\n" + written.SUPPER[supper][0])
    meeting(written.SUPPER[supper][1], True)
    return talk


def count() -> dict[str, int]:
    choices = [choice for meeting in (written.ONE, written.TWO) for place in meeting.values() for choice in place]
    return {"replies": len({choice[1] for choice in choices}) + len(written.REMEMBERS) + len(written.SUPPER),
            "what the player can say": len({choice[0] for choice in choices}),
            "scenes": 2}


def main() -> None:
    if sys.argv[1:] == ["count"]:
        found = count()
        print("EXAMPLE. " + ", ".join(f"{name}: {number}" for name, number in found.items()) + f". In all: {sum(found.values())}")
        print(f"20 people written the same way: about {20 * sum(found.values()):,}")
        return
    ask_four("A", play())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nStopped. Nothing was kept.")
