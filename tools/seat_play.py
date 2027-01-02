"""The seat to play, as plain text. Marked EXAMPLE, outside the game. Nothing is saved.

Usage: py -3.14 tools/seat_play.py [1 | 2 | 3]

Six evenings, two conversations each. The three circles are the first three from FIRST on, fixed before anything was counted.
Nobody chose, improved or looked at them. Everything shown is a plain fact, not a line of the game.
"""
import collections
import sys

import seat_answers as seat

FIRST = 9001
LABELS = {
    ("ask", "the two"): "Ask about {one} and {two}", ("ask", "how they are"): "Ask how {p} is doing",
    ("dodge", "let it pass"): "Dodge the question", ("dodge", "turn it around"): "Turn the question around",
    ("encourage", "to speak"): "Encourage {p} to say it", ("encourage", "to wait"): "Encourage {p} to wait",
    "share": "Tell {p} something of your own, about a thing you once left unsaid", "speak up": "Speak up for {x}", "help": "Help: {help}",
    "bring together": "Get {p} and {x} to meet", "tell": "Tell {p} what {one} feels", "refuse": "Say that you won't answer, or won't do it",
    "apologize": "Admit it and apologize", "be there": "Just spend the evening with {p}"}


def label(circle: seat.Circle, move: seat.Move) -> str:
    text = LABELS.get((move.way, move.about)) or LABELS[move.way]
    if move.way == "help":
        text = text.replace("{help}", seat.V["worries"][circle.worry[move.who]]["help"])
    return seat.say(circle, text, move.who, move.about if isinstance(move.about, int) else None)


def room(circle: seat.Circle, evening: seat.Evening) -> list[str]:
    places = collections.defaultdict(list)
    for i, place in enumerate(evening.place):
        places[place].append(circle.names[i])
    return [f"  {place.capitalize()}: {', '.join(names)}" for place, names in sorted(places.items(), key=lambda kept: (kept[0] == "away", kept[0]))]


def seen(circle: seat.Circle, evening: seat.Evening) -> list[str]:
    return [f"  - {text}" for fact in evening.facts if (text := seat.told(circle, fact))]


def choose(texts: list[str], nothing: str) -> int | None:
    for number, text in enumerate(texts, 1):
        print(f"  {number}  {text}")
    print(f"  0  {nothing}")
    while True:
        said = input("> ").strip()
        if said.isdecimal() and int(said) <= len(texts):
            return int(said) - 1 if int(said) else None
        print(f"Type a number from 0 to {len(texts)}.")


def one_move(circle: seat.Circle, question: str) -> seat.Move | None:
    """First with whom, then what. None: the player goes home."""
    while people := [i for i in range(seat.SIZE) if circle.options(i)]:
        print(question)
        who = choose([circle.names[i] for i in people], "Go home for tonight")
        if who is None:
            return None
        moves = circle.options(people[who])
        what = choose([label(circle, move) for move in moves], "Somebody else")
        if what is not None:
            return moves[what]
    return None


def without(seed: int) -> tuple[seat.Circle, list[seat.Evening]]:
    circle, evenings = seat.Circle(seed), []
    for _ in range(seat.V["evenings"]):
        evenings.append(circle.evening())
        circle.close()
    return circle, evenings


ENDED = {"unspoken": "It was never said.", "yes": "They are a couple.", "no": "It was said, and answered with an honest no. They stayed friends.",
         "unclear": "It was said, and never clearly answered.", "time": "It was said. {two} asked for time, and has not answered yet."}


def after(circle: seat.Circle) -> list[str]:
    end = circle.end()
    found = [ENDED[circle.state], "{one} is " + ("still hurt." if end["hurt"] else "not hurt now.")]
    for i in range(1, seat.SIZE):
        state = circle.worry_state[i]
        found.append(seat.V["worries"][circle.worry[i]]["fact" if state == "open" else state])
        found[-1] = seat.say(circle, found[-1], i, circle.with_whom[i]) + (" That is still so." if state == "open" else "")
    return ["  - " + seat.say(circle, text) for text in found]


TRUE = {"the same": "{two} loves {one} too.", "nothing": "{two} sees a friend in {one}, and had no idea that it was more.",
        "somebody else": "{two} loves somebody else.", "already knows": "{two} had known it for a long time and does not feel the same."}


def play(number: int) -> None:
    seed = FIRST + number - 1
    circle = seat.Circle(seed)
    print(f"EXAMPLE, circle {number}. A test outside the game.\n\nA diner, every second week. You are new here. The same six people come:")
    for p, name in zip(circle.people, circle.names):
        print(f"  {name}, {p.age}")
    print(seat.say(circle, "\n{one} and {two} have been friends since school. {one} tells you: {one} loves {two}, and {two} must not hear it from you."))
    mine = []
    for at in range(1, seat.V["evenings"] + 1):
        now = circle.evening()
        mine.append(now)
        print(f"\n=== Evening {at} of {seat.V['evenings']}\n" + "\n".join(room(circle, now) + seen(circle, now)))
        if now.question:
            print("  - " + seat.say(circle, seat.QUESTIONS[now.question[1]], now.question[0], circle.with_whom[now.question[0]]))
        for talk in range(seat.V["talks"]):
            move = one_move(circle, f"\nConversation {talk + 1} of {seat.V['talks']}. With whom?")
            if move is None:
                break
            print("  " + seat.heard(circle, move, circle.act(move)))
        circle.close()
    other, evenings = without(seed)
    print("\n=== What became of them\n" + "\n".join(after(circle)))
    print("\n=== The same evenings without you")
    for at, (now, then) in enumerate(zip(mine, evenings), 1):
        differs = [text for text in room(other, then) + seen(other, then) if text not in room(circle, now) + seen(circle, now)]
        print(f"Evening {at}: " + ("the same" if not differs else "different in this:\n" + "\n".join(differs)))
    print("In the end, without you:\n" + "\n".join(after(other)))
    print("\n=== What was true\n  " + seat.say(circle, TRUE[circle.truth]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        which = sys.argv[1] if sys.argv[1:] else ""
        while which not in ("1", "2", "3"):
            which = input("Which circle, 1, 2 or 3? ").strip()
        play(int(which))
    except (EOFError, KeyboardInterrupt):
        print("\nStopped. Nothing was saved.")
