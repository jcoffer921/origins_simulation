"""A third written story, as plain text: between two people. Marked EXAMPLE, outside the game.

Usage: py -3.14 tools/talk_friends.py                     play it
       py -3.14 tools/talk_friends.py check [SPOILERFILE] follow every path: lines, endings, contradictions

The lines are in tools/talk/friends.py. Jay judges them by playing and does not read them first.
"""
import collections
import functools
import pathlib
import re
import sys

import talk_written
from talk import friends as story
from talk_story import remember

Seen = frozenset
START = "joan"


def fits(marks, kept: Seen) -> bool:
    return all((mark[1:] in kept) == (mark[0] == "?") for mark in marks if mark[0] in "?!")


def offered(place: str, kept: Seen) -> list[tuple]:
    return [choice for choice in story.PLACES[place] if fits(choice[3:], kept)]


def lead(place: str, kept: Seen) -> str:
    """Where a place really leads. Some lead on by themselves."""
    return next(to for marks, to in story.ROUTE[place] if fits(marks, kept)) if place in story.ROUTE else place


def opening(place: str, kept: Seen) -> list[str]:
    """The paragraphs shown on coming to a place."""
    return versions_of(story.OPEN.get(place, ()), kept)


def versions_of(paragraphs, kept: Seen) -> list[str]:
    found = (next((text for marks, text in versions if fits(marks, kept)), None) for versions in paragraphs)
    return [text for text in found if text]


def ending(kept: Seen, end: str) -> str:
    """How it ends, with what the player brought about on the way."""
    return "\n\n".join((story.ENDS[end], *versions_of(story.MORE.get(end, ()), kept)))


def after(kept: Seen, end: str) -> str:
    followed = [text for marks, text in story.FOLLOWED if fits(marks, kept)] + [story.LEFT[end]]
    return f"{ending(kept, end)}\n\n=== What was fixed before you began\n{story.FIXED}\n\n=== What followed from you\n" + "\n".join("  - " + text for text in followed)


def play(read=input) -> list[str]:
    talk, kept, place = [], Seen(), START

    def show(text: str) -> None:
        talk.append(text)
        print(f"\n{text}\n")

    print("EXAMPLE. A test outside the game.")
    while not place.startswith("end:"):
        if first := opening(place, kept):
            show("\n\n".join(first))
        choice = talk_written.choose(offered(place, kept), read)
        talk.append("You: " + choice[0])
        show(choice[1])
        kept = remember(kept, choice)
        place = lead(choice[2], kept)
    show(after(kept, place[4:]))
    return talk


# ---- Following every path

# A player may only say these words once somebody has said them, and the telling may only use a name that somebody has said.
WORDS = {"Joan": r"\bjoan\b", "Wes": r"\bwes\b", "glove": r"\bgloves?\b", "bag": r"\bbag\b", "splitter": r"\b(splitter|lever)\b", "thermos": r"\bthermos\b",
         "eleven years": r"\beleven years\b", "hospital": r"\bhospital\b", "parking lot": r"\bparking lot\b", "Oakridge": r"\boakridge\b", "toast": r"\btoast\b",
         "go": r"'go[.']", "firewood": r"\b(firewood|wood)\b", "ten dollars": r"\bten[- ]dollars?\b", "pastor": r"\bpastor\b", "green": r"\bgreen\b"}
NAMES = Seen({"Joan", "Wes"})


@functools.cache
def words(text: str) -> Seen:
    low = text.lower()
    return Seen(word for word, form in WORDS.items() if re.search(form, low))


@functools.cache
def told(text: str) -> Seen:
    """Names that the telling uses, and that nobody says in the same text."""
    return (words(re.sub(r'"[^"]*"', " ", text)) & NAMES) - words(" ".join(re.findall(r'"[^"]*"', text)))


def unknown(text: str, heard: Seen) -> Seen:
    """Names the telling uses before anybody has said them."""
    return told(text) - heard


def follow() -> dict:
    """Every path, counted by walking all states once: (place, remembered, words heard, choices so far) -> how many ways lead there."""
    ends, lengths, wrong, places, shown, used, combined = collections.Counter(), collections.Counter(), set(), {}, set(), set(), set()
    states = collections.Counter({(START, Seen(), Seen(), 0): 1})
    while states:
        coming = collections.Counter()
        for (place, kept, heard, steps), ways in states.items():
            for text in opening(place, kept):
                shown.add(text)
                wrong |= {(place, f"the telling says {name!r} before anybody has", text) for name in unknown(text, heard)}
                heard |= words(text)
            choices = offered(place, kept)
            places.setdefault(place, set()).add((len(choices), any("hard" in choice for choice in choices)))
            for choice in choices:
                used.add(choice)
                shown.add(choice[1])
                wrong |= {(place, f"the player says {word!r} before hearing it", choice[0]) for word in words(choice[0]) - heard}
                known = heard | words(choice[0])
                wrong |= {(place, f"the telling says {name!r} before anybody has", choice[1]) for name in unknown(choice[1], known)}
                now = remember(kept, choice)
                to = lead(choice[2], now)
                if to.startswith("end:"):
                    ends[to[4:]] += ways
                    lengths[steps + 1] += ways
                    combined.add((now, to[4:]))
                else:
                    coming[to, now, known | words(choice[1]), steps + 1] += ways
        states = coming
    return {"ends": ends, "lengths": lengths, "wrong": wrong, "places": places, "shown": shown, "used": used, "combined": combined}


def count() -> dict[str, int]:
    choices = [choice for place in story.PLACES.values() for choice in place]
    openings = {text for place in (*story.OPEN.values(), *story.MORE.values()) for versions in place for _, text in versions}
    return {"replies": len({choice[1] for choice in choices}), "openings": len(openings), "what the player can say": len({choice[0] for choice in choices}),
            "endings": len(story.ENDS), "what followed": len(story.FOLLOWED) + len(story.LEFT) + 1}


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
    talk_written.ask_four("story-3", play())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nStopped. Nothing was kept.")
