"""A second written story, as plain text. Marked EXAMPLE, outside the game.

Usage: py -3.14 tools/talk_story.py                     play it
       py -3.14 tools/talk_story.py check [SPOILERFILE] follow every path: lines, endings, contradictions

The lines are in tools/talk/thanksgiving.py. Jay judges them by playing and does not read them first.
"""
import collections
import pathlib
import re
import sys

import talk_written
from talk import thanksgiving as story

Seen = frozenset


def offered(part: dict, place: str, kept: Seen) -> list[tuple]:
    """The choices at a place, for somebody who remembers this."""
    knows = "truth" in kept
    if place == "choose":
        choices = story.CHOOSE[next(key[6:] for key in kept if key.startswith("event:")), knows]
    elif place == "last word":
        choices = story.LAST[knows]
    else:
        choices = part[place]
    return [choice for choice in choices
            if all(mark[1:] in kept for mark in choice[3:] if mark[0] == "?") and not any(mark[1:] in kept for mark in choice[3:] if mark[0] == "!")]


def remember(kept: Seen, choice: tuple) -> Seen:
    found = set(kept)
    for mark in choice[3:]:
        if mark[0] == "+":
            group = mark[1:].split(":")[0] + ":"
            found = {key for key in found if ":" not in mark or not key.startswith(group)} | {mark[1:]}
    return Seen(found)


def value(kept: Seen, group: str) -> str | None:
    return next((key.split(":", 1)[1] for key in kept if key.startswith(group + ":")), None)


def last(kept: Seen) -> str:
    """What she comes back to. Two things stay with her whatever came after them."""
    return "the pie" if "pie" in kept else "the other part" if "pushed" in kept else value(kept, "last")


def scene(meeting: int, kept: Seen) -> tuple[dict, str, str]:
    """(where its choices are, what is shown first, the first place)"""
    if meeting < 2:
        return ((story.ONE, story.FIRST, "start"), (story.TWO, story.NORA, "start"))[meeting]
    event = value(kept, "event")
    text, place = story.EVENT[event]
    before = story.BROKEN[value(kept, "word")] if event == "shouting" else story.REMEMBERS[last(kept)]
    return story.THREE, "\n\n".join((story.AGAIN, *(() if event == "shouting" else (story.DISH,)), before, text)), place


def after(kept: Seen, end: str) -> str:
    followed = "\n".join("  - " + text for key, text in (*story.FOLLOWED, ("", story.LEFT[end])) if not key or key in kept)
    return f"{story.ENDS[end]}\n\n=== What was fixed before you began\n{story.FIXED}\n\n=== What followed from you\n{followed}"


def play(read=input) -> list[str]:
    talk, kept = [], Seen()

    def show(text: str) -> None:
        talk.append(text)
        print(f"\n{text}\n")

    print("EXAMPLE. A test outside the game.")
    for meeting in range(3):
        part, first, place = scene(meeting, kept)
        show(first)
        while place and not place.startswith("end:"):
            choice = talk_written.choose(offered(part, place, kept), read)
            talk.append("You: " + choice[0])
            show(choice[1])
            kept, place = remember(kept, choice), choice[2]
    show(after(kept, place[4:]))
    return talk


# ---- Following every path

# A player may only say these words once somebody has said them, and nobody may speak of them to somebody who can't know.
WORDS = {"Hattie": r"\bhattie\b", "Nora": r"\bnora\b", "Cal": r"\bcal\b", "Arne": r"\barne\b", "Edna": r"\bedna\b", "dish": r"\bdish\b", "coast": r"\bcoast\b", "job": r"\b(job|work on the coast|offer)\b",
         "Friday": r"\bfriday\b", "Thanksgiving": r"\bthanksgiving\b", "ill": r"\bill\b", "Christmas": r"\bchristmas\b", "peas": r"\bpeas\b", "tree": r"\b(tree|actress)\b",
         "daughter": r"\bdaughter\b", "grandson": r"\bgrandson\b", "family": r"\b(family|daughter|nora)\b", "gravy": r"\bgravy\b"}


def words(text: str) -> Seen:
    low = text.lower()
    return Seen(word for word, form in WORDS.items() if re.search(form, low))


NAMES = Seen({"Hattie", "Nora", "Cal", "Arne", "Edna"})


def unknown(text: str, heard: Seen) -> Seen:
    """Names the telling uses before anybody has said them. Somebody may say one in the same text."""
    said = " ".join(re.findall(r'"[^"]*"', text))
    return (words(re.sub(r'"[^"]*"', " ", text)) & NAMES) - heard - words(said)


def follow() -> dict:
    """Every path, counted by walking all states once: (meeting, place, remembered, words heard) -> how many ways lead there."""
    ends, lengths, wrong, used, places = collections.Counter(), collections.Counter(), set(), collections.Counter(), {}
    combined, texts = set(), set()
    states = collections.Counter({(0, "start", Seen(), words(story.FIRST), 0): 1})
    while states:
        coming = collections.Counter()
        for (meeting, place, kept, heard, steps), ways in states.items():
            part = (story.ONE, story.TWO, story.THREE)[meeting]
            choices = offered(part, place, kept)
            spot = (meeting, place, value(kept, "event") if place == "choose" else None, "truth" in kept if place in ("choose", "last word") else None)
            places.setdefault(spot, []).append((len(choices), any("hard" in choice for choice in choices)))
            for choice in choices:
                used[choice[:2]] += ways
                for word in words(choice[0]) - heard:
                    wrong.add((place, f"the player says {word!r} before hearing it", choice[0]))
                for name in unknown(choice[1], heard | words(choice[0])):
                    wrong.add((place, f"the telling says {name!r} before anybody has", choice[1]))
                now, known, to = remember(kept, choice), heard | words(choice[0]) | words(choice[1]), choice[2]
                texts |= {choice[1]}
                if to and to.startswith("end:"):
                    for name in unknown(story.ENDS[to[4:]], known):
                        wrong.add((to, f"the telling says {name!r} before anybody has", story.ENDS[to[4:]]))
                    ends[to[4:]] += ways
                    lengths[steps + 1] += ways
                    combined.add((now, to[4:]))
                    continue
                if to is None:
                    _, opening, where = scene(meeting + 1, now)
                    event = value(now, "event")
                    for name in unknown(opening, known):
                        wrong.add((where, f"the telling says {name!r} before anybody has", opening))
                    if meeting == 1:
                        texts |= {story.EVENT[event][0], story.BROKEN[value(now, "word")] if event == "shouting" else story.REMEMBERS[last(now)]}
                    coming[meeting + 1, where, now, known | words(opening), steps + 1] += ways
                else:
                    coming[meeting, to, now, known, steps + 1] += ways
        states = coming
    return {"ends": ends, "lengths": lengths, "wrong": wrong, "used": used, "places": places, "shown": texts, "combined": combined}


def count() -> dict[str, int]:
    parts = [*story.ONE.values(), *story.TWO.values(), *story.THREE.values(), *story.CHOOSE.values(), *story.LAST.values()]
    choices = [choice for place in parts for choice in place]
    return {"replies": len({choice[1] for choice in choices}), "openings that depend on the past": len(story.REMEMBERS) + len(story.BROKEN) + len(story.EVENT),
            "what the player can say": len({choice[0] for choice in choices}), "scenes": 3, "endings": len(story.ENDS), "what followed": len(story.FOLLOWED) + len(story.LEFT) + 1}


def report(path: str | None) -> None:
    found, lines = follow(), count()
    ways, spots = sum(found["ends"].values()), found["places"]
    print("EXAMPLE. Lines: " + ", ".join(f"{name}: {number}" for name, number in lines.items()) + f". In all: {sum(lines.values())}")
    print(f"Paths: {ways:,}. Endings: {len(found['ends'])}. Choices in one play: {min(found['lengths'])} to {max(found['lengths'])}")
    print(f"Places with a choice: {len(spots)}, with one that isn't kind: {sum(all(hard for _, hard in seen) for seen in spots.values())}. Fewest choices at any: {min(number for seen in spots.values() for number, _ in seen)}")
    print(f"Contradictions found: {len(found['wrong'])}")
    if path:
        text = ["SPOILER. Every path of the story, by ending.", ""]
        text += [f"{end}: {number:,} paths, {number / ways:.1%}" for end, number in found["ends"].most_common()] + [""]
        text += [f"{number} choices in a play: {many:,} paths" for number, many in sorted(found["lengths"].items())] + [""]
        text += [str(each) for each in sorted(found["wrong"])]
        pathlib.Path(path).write_text("\n".join(text), encoding="utf-8")
        print(f"The paths to each ending are in {path}")


def main() -> None:
    if sys.argv[1:2] == ["check"]:
        report(sys.argv[2] if sys.argv[2:] else None)
        return
    talk_written.ask_four("story-2", play())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nStopped. Nothing was kept.")
