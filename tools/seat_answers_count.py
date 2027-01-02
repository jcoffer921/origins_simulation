"""The count for the third version of the seat (tools/seat_answers.py): does every move get an answer, and do the ways differ?
Marked EXAMPLE, outside the game.

Usage: py -3.14 tools/seat_answers_count.py [PROCESSES]        the count
       py -3.14 tools/seat_answers_count.py lines [PROCESSES]  how many different lines each situation would need

What every word means and when to stop was written down before anything was counted (docs/benchmarks/
stage1a-seat-answers-count.md, section 2).
"""
import collections
import concurrent.futures
import functools
import statistics
import sys

import seat_answers as seat
from origin.engine.rng import draw

COUNTED, CHECKED, LINES = (1, 300), (2_000_000, 1500), (3_000_000, 900)  # first seed, how many
EVENINGS = seat.V["evenings"]
ANSWERED = 0.95
TOO_SURE, TOO_FEW = 0.75, 20
CLOSE, ALWAYS_RIGHT = 5, 0.50
ALIKE_WAYS, ALIKE_TIMES = 0.50, 0.25
MOVES_EVENINGS, MOVES_PAIR = 0.50, 2 / 3
PAIR = (seat.ONE, seat.TWO)
ALWAYS = tuple((way, None) for way in seat.WAYS if way != "encourage") + (("encourage", "to speak"), ("encourage", "to wait"))


def mixed(circle: seat.Circle, turn: int) -> seat.Move | None:
    """Does anything that is offered, by lot: first which way, then with whom, so that the rare ways are used too."""
    moves = [move for who in range(seat.SIZE) for move in circle.options(who)]
    ways = sorted({move.way for move in moves})
    if not ways:
        return None
    way = ways[int(draw(circle.seed, turn, "player way", circle.at) * len(ways))]
    moves = [move for move in moves if move.way == way]
    return moves[int(draw(circle.seed, turn, "player whom", circle.at) * len(moves))]


def always(way: str, about: str | None, circle: seat.Circle, turn: int) -> seat.Move | None:
    """Does one thing wherever it is offered, with the two first, and nothing else."""
    return next((move for who in range(seat.SIZE) for move in circle.options(who)
                 if move.way == way and about in (None, move.about)), None)


def play(seed: int, player=None, script: list | None = None, until: int = EVENINGS) -> tuple[seat.Circle, list, list]:
    """(the circle at the end, its evenings, what the player did and what came back)."""
    circle, seen, did = seat.Circle(seed), [], []
    for at in range(1, until + 1):
        seen.append(circle.evening())
        if at == until and until < EVENINGS:
            break
        for turn in range(seat.V["talks"]):
            if script is None:
                move = player(circle, turn) if player else None
            else:
                move = next((m for when, t, m in script if (when, t) == (at, turn)), None)
                move = move if move and move in circle.options(move.who) else None
            if move:
                did.append((at, turn, move, circle.voices[move.who], circle.act(move)))
        circle.close()
    return circle, seen, did


def result(circle: seat.Circle) -> tuple:
    return circle.state, tuple(circle.worry_state), circle.end()["hurt"]


def kind(seen: list) -> tuple:
    """What sort of time it was, coarsely, only from what anybody could see."""
    facts = [fact for evening in seen for fact in evening.facts]
    last = next(fact.key for fact in seen[-1].facts if fact.kind == "scene")
    return ("they talked" if any(f.key == "talked" for f in facts) else "nobody saw them talk",
            "near at the end" if last in ("together", "comes over", "group") else "with a third" if last == "brings" else "apart at the end",
            "blamed the player" if any(f.kind == "mark" and f.who in PAIR and f.key in COOL for f in facts) else "no blame")


COOL = {*seat.V["marks"]["cool"], *seat.V["marks"]["cool seat"], "word of warning"}


def tokens(seen: list, did: list) -> set[str]:
    """Everything a player can see or hear that has to do with the two."""
    found, said = set(), False
    for evening in seen:
        said |= any(f.key == "talked" for f in evening.facts)
        for f in evening.facts:
            if f.kind == "scene":
                found.add(f"{'after' if said else 'before'} a talk: {f.key}")
            elif f.kind in ("event", "touched"):
                found.add(f"{f.kind}: {f.key}")
            elif f.kind == "mark" and f.who in PAIR:
                found.add(f"{('who confided', 'the friend')[f.who]}: {f.key}")
    for _, _, move, _, answer in did:
        if move.way == "ask" and answer[0] != "worry":
            found.add(f"asked, {answer[0]}: {answer[1]}")
        elif move.who == seat.TWO and move.way != "ask":
            found.add(f"the friend takes it {answer[1]}: {move.way}")
    return found


def one_circle(seed: int) -> dict:
    circle, seen, did = play(seed, mixed)
    script = [what[:3] for what in did]
    found = {"truth": circle.truth, "tokens": tokens(seen, did), "kind": kind(seen), "uses": []}
    for at, turn, move, _, answer in did:
        if at == EVENINGS:
            continue
        _, before, _ = play(seed, None, [s for s in script if s[:2] != (at, turn)], at + 1)
        end, _, _ = play(seed, None, [s for s in script if s[:2] != (at, turn)])
        now, then = seen[at], before[at]
        between = ([f for f in now.facts if f.kind != "mark"] != [f for f in then.facts if f.kind != "mark"]
                   or any(a != b for i, (a, b) in enumerate(zip(now.place, then.place)) if i != move.who))
        found["uses"].append((move.way, now != then or move.way == "ask", between, result(circle) != result(end), answer[1] == "asks you back"))
    alone, by_itself, _ = play(seed)
    found["by itself"] = [any(f.kind in ("event", "touched") or f.kind == "worry" and f.key != "sign 0" for f in evening.facts)
                          for evening in by_itself[1:]]
    found["the two"] = any(f.kind == "event" for evening in by_itself for f in evening.facts)
    found["alone"] = alone.state
    found["ends"] = {"nothing": alone.end()} | {name(way): play(seed, functools.partial(always, *way))[0].end() for way in ALWAYS}
    return found


def name(way: tuple) -> str:
    return " ".join(filter(None, way))


def share(values) -> float:
    return statistics.fmean(map(bool, values)) if (values := list(values)) else 0.0


def as_good(one: dict, two: dict) -> bool:
    """At least as good in each of the three figures."""
    return one["closeness"] > two["closeness"] - CLOSE and one["hurt"] <= two["hurt"] and one["honest"] >= two["honest"]


def like_nothing(ends: dict) -> float:
    """How many of the ways end like doing nothing, in the three figures and in how the others fare. Asking may not change anything."""
    nothing = ends["nothing"]
    return share(as_good(end, nothing) and as_good(nothing, end) and end["worries"] == nothing["worries"]
                 for way, end in ends.items() if way not in ("nothing", "ask"))


def all_alike(ends: dict) -> bool:
    return all(as_good(one, two) for one in ends.values() for two in ends.values())


def gives_away(after: dict[str, float], usual: dict[str, float], cases: int) -> bool:
    """One truth is nearly sure, or nearly ruled out."""
    return cases >= TOO_FEW and any(after[t] >= TOO_SURE or after[t] <= usual[t] / 4 for t in usual)


def report(title: str, found: list[dict]) -> None:
    print(f"\n=== {title}: {len(found)} circles")
    usual = {t: share(c["truth"] == t for c in found) for t in seat.TRUTHS}
    print("TRUTH", {t: f"{v:.0%}" for t, v in usual.items()})

    print("EACH KIND OF MOVE: uses, answered by the next evening, something between the others is different, something is different in the end")
    silent = []
    for way in seat.WAYS:
        uses = [use[1:] for c in found for use in c["uses"] if use[0] == way]
        figures = [share(use[i] for use in uses) for i in range(3)]
        silent += [way] * (figures[0] < ANSWERED)
        print(f"  {way}: {len(uses)}, " + ", ".join(f"{f:.1%}" for f in figures))
    print(f"  asked about the two or a worry, and only asked back: {share(use[4] for c in found for use in c['uses'] if use[0] == 'ask'):.0%}")

    print("AFTER EACH ANSWER AND SIGN: circles with it, how often each truth after it, how often the same without it")
    away = []
    for token in sorted({token for c in found for token in c["tokens"]}):
        has = [c for c in found if token in c["tokens"]]
        after = {t: share(c["truth"] == t for c in has) for t in seat.TRUTHS}
        flag = gives_away(after, usual, len(has))
        away += [token] * flag
        print(f"  {token}: {len(has)}, " + ", ".join(f"{v:.0%}" for v in after.values())
              + f", {share(c['truth'] == 'the same' for c in found if token not in c['tokens']):.0%}{'  GIVES IT AWAY' if flag else ''}")

    differ = [c for c in found if not all_alike(c["ends"])]
    print(f"WAYS: closeness, hurt, honest, (worries that ended well, of five; both still trust the player), as good as every other way in the "
          f"{len(differ)} circles in which they do not all end alike")
    right = {}
    for way in found[0]["ends"]:
        ends = [c["ends"][way] for c in found]
        right[way] = share(all(as_good(c["ends"][way], other) for other in c["ends"].values()) for c in differ)
        print(f"  {way}: {statistics.fmean(e['closeness'] for e in ends):.1f}, {share(e['hurt'] for e in ends):.0%}, {share(e['honest'] for e in ends):.0%}, "
              f"({statistics.fmean(e['worries'] for e in ends):.1f}; {share(e['trusted'] for e in ends):.0%}), {right[way]:.0%}")
    always_right = [way for way, part in right.items() if part > ALWAYS_RIGHT]

    alike = statistics.fmean(like_nothing(c["ends"]) for c in found)
    kinds = collections.Counter(c["kind"] for c in found).most_common()
    print(f"ALIKE: {alike:.0%} of the ways end like doing nothing. {len(kinds)} kinds of times:", [(k, f"{n / len(found):.0%}") for k, n in kinds])
    evenings, pair = share(e for c in found for e in c["by itself"]), share(c["the two"] for c in found)
    print(f"BY ITSELF: something new on {evenings:.0%} of evenings 2 to 6, something between the two in {pair:.0%} of circles; they end",
          {k: f"{n / len(found):.0%}" for k, n in collections.Counter(c["alone"] for c in found).items()})

    for reason, met in ((f"1. a move without an answer: {silent}", bool(silent)),
                        (f"2. an answer or sign gives the truth away: {away}", bool(away)),
                        (f"3. a way that is almost always right: {always_right}", bool(always_right)),
                        ("4a. the ways end alike", alike > ALIKE_WAYS),
                        ("4b. the times are too alike", kinds[0][1] / len(found) > ALIKE_TIMES),
                        ("5. nothing moves by itself", evenings < MOVES_EVENINGS or pair < MOVES_PAIR)):
        print("MET        " if met else "not met    ", reason)


# How many lines

SPEAKS = ("asks after you", "one word", "sends word", "word of warning")


def spoken(seed: int, player) -> collections.Counter:
    """How often somebody with each voice speaks in each situation, in one circle."""
    circle, seen, did = play(seed, player)
    found = collections.Counter({("confides in the player", circle.voices[seat.ONE]): 1})
    for evening in seen:
        if evening.question:
            who, what = evening.question
            found[f"asks the player: {what}", circle.voices[who]] += 1
            found[f"tells a worry: {circle.worry[who]}", circle.voices[who]] += what == "needs you"
        for f in evening.facts:
            if f.kind == "mark" and f.key in SPEAKS:
                found[f"unasked: {f.key}", circle.voices[f.who if f.key in SPEAKS[:2] else f.other]] += 1
    for _, _, move, voice, answer in did:
        if answer[0] == "worry":
            found[f"tells a worry: {answer[1]}", voice] += 1
        else:
            found[f"{'about the two, ' if move.way == 'ask' else 'takes it '}{answer[0]}: {answer[1]}", voice] += 1
            for worry in answer[2:]:
                found[f"tells a worry: {worry}", voice] += 1
    return found


def three(job: tuple) -> list[collections.Counter]:
    """Three circles in a row: once by lot, and once for each player who always does the same."""
    players = [mixed] + [functools.partial(always, *way) for way in ALWAYS]
    return [sum((spoken(job + i, player) for i in range(3)), collections.Counter()) for player in players]


def lines(pool) -> None:
    first, wanted = LINES
    found = list(pool.map(three, range(first, first + wanted, 3), chunksize=5))
    situations = sorted({key[0] for job in found for counted in job for key in counted})
    total = [0, 0]
    print(f"{len(situations)} situations; for each voice: lines for a player who does a bit of everything / for one who always does the same")
    for situation in situations:
        row = []
        for voice in seat.VOICES:
            needs = [sorted(job[p][situation, voice] for job in found)[int(len(found) * 0.95)] for p in range(len(ALWAYS) + 1)]
            row.append((max(1, needs[0]), max(1, *needs)))
        total = [total[i] + sum(pair[i] for pair in row) for i in range(2)]
        print(f"  {situation}: " + ", ".join(f"{voice} {a}/{b}" for voice, (a, b) in zip(seat.VOICES, row)))
    print("TOTAL", total)


def count(pool, sets=((COUNTED, "THE COUNT"), (CHECKED, "only to show chance"))) -> None:
    for (first, wanted), title in sets:
        report(title, list(pool.map(one_circle, range(first, first + wanted), chunksize=10)))


if __name__ == "__main__":
    wants_lines = sys.argv[1:2] == ["lines"]
    numbers = [int(word) for word in sys.argv[1:] if word.isdecimal()]
    with concurrent.futures.ProcessPoolExecutor(numbers[0] if numbers else 8) as workers:
        (lines if wants_lines else count)(workers)
