"""The questions of step K2 (tools/diner_follow.py), and choosing its three cases (tools/diner_questions.py)."""
import concurrent.futures
import contextlib
import dataclasses
import hashlib
import itertools
import json
import pathlib
import random
import re
import shutil
import sqlite3
import sys
import tempfile
import tomllib
import unittest

from origin.config import before_friends
from origin.engine import theft, theft_proof
from origin.engine.clock import YEAR
from origin.engine.scheduler import advance
from origin.knowledge.player import open_read
from origin.store.db import open_save
from origin.world.region import create_world

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import diner_follow as follow  # noqa: E402
import diner_questions as tool  # noqa: E402
import diner_told as told  # noqa: E402

SEEDS = range(601, 621)
ROOMS = ("Front", "Kitchen", "Storeroom", "Office", "Out back")
AT = ("out front", "in the kitchen", "in the storeroom", "in the office", "out back")
OUT = ROOMS.index("Out back")


def lived(job) -> None:
    """Many more thefts and harmless lies than any world of the game has."""
    path, seed = job
    config = before_friends()
    rules = config.work["theft"]
    often = rules | {"chance": 1.0, "lies": rules["lies"] | {"harmless": 0.9}}
    create_world(path, seed=seed, config=dataclasses.replace(config, work=config.work | {"theft": often}))
    with contextlib.closing(open_save(path)) as store:
        advance(store, config, 3 * YEAR)


def holds(view: dict):
    """Every pair of statements that the player can choose, with the quarter."""
    rows = [row for row in view["notebook"] if row["cells"]]
    for mine, theirs, quarter in itertools.product(rows, rows, range(4)):
        if mine["id"] != theirs["id"] and mine["changed"] in (None, quarter) and theirs["changed"] in (None, quarter):
            yield mine["row"], theirs["row"], quarter


def everything(session, chance: random.Random | None = None) -> dict:
    """Asks all there is to ask, in any order, and gives every answer."""
    got = {}
    while True:
        view = session.view()
        left = [(who, one["key"]) for who, those in view["questions"].items() for one in those["general"] + those["follow"] if (who, one["key"]) not in got]
        left += [one for one in holds(view) if one not in got]
        if not left:
            return got
        if chance:
            chance.shuffle(left)
            left = left[:1 + chance.randrange(len(left))]
        for one in left:
            got[one] = session.ask(*one) if len(one) == 2 else session.hold(*one)


def solved(data: dict, first_only: bool = False) -> set[int]:
    """Everybody who could be the thief, by trying every way of standing about. Only from what the browser was given."""
    staff, rows, now = [one["id"] for one in data["people"]], {}, {}
    who = {row["short"]: row["id"] for row in [*data["notebook"], *data["again"]]}
    buyers = [one["id"] for one in data["callers"]]
    for row in data["notebook"]:
        cells = row["cells"] and [(ROOMS.index(cell["room"]), frozenset(who.get(name, name) for name in cell["with"])) for cell in row["cells"]]
        if row["changed"] is None:
            rows[row["id"]] = cells
        elif not first_only:
            now[row["id"]] = row["changed"], cells[row["changed"]]
    if not first_only:
        for note in data["told"]:
            if note["asked"] == "Who did you get it from?":
                named = {one["id"] for one in data["people"] if one["name"] in " ".join(note["said"])}  # both names, if two share the first
                return named or {one["id"] for one in data["people"] if re.search(rf"\b{re.escape(one['name'].split()[0])}\b", " ".join(note["said"]))}
    kept = next(n for n, at in enumerate(AT) if at in data["facts"][1])
    times = [told.quarter_of(re.search(r"\d+:\d\d [AP]M", fact)[0], data["hours"]) for fact in data["facts"][2:4]]
    talk, within = [one for one in staff if rows.get(one)], lambda quarter: times[0] < quarter < times[1]

    def stand(quarter: int, thief, liar) -> bool:
        said = {one: rows[one][quarter] for one in talk if one not in (thief, liar)}
        if liar in now and now[liar][0] == quarter:
            said[liar] = now[liar][1]
        at = {one: part for one, (part, _) in said.items()}
        if liar:
            at[liar] = OUT
        if thief:
            if thief in talk and rows[thief][quarter][0] == kept:
                return False
            at[thief] = kept
        rest = [one for one in staff if one not in at]
        for parts in itertools.product(range(5), repeat=len(rest)):
            stood = at | dict(zip(rest, parts))
            if (not thief or list(stood.values()).count(kept) == 1) and all(
                    those == {other for other in stood if other != one and stood[other] == part} for one, (part, those) in said.items()):
                return True
        return False

    def brought(thief: int) -> bool:
        row = next((row for row in data["again"] if row["id"] == thief), None)
        if first_only or not data["back"]:
            return True
        short = next(row["short"] for row in [*data["notebook"], *data["again"]] if row["id"] == thief)
        if row and row["why"] == "Was not working":
            return False
        empty, found = (told.quarter_of(re.search(r"(\d+:\d\d [AP]M)\.", fact)[1], data["back"]["hours"]) for fact in data["back"]["facts"][1:3])
        for quarter in range(max(0, empty + 1), min(4, found)):
            cells = {one["id"]: one["cells"][quarter] for one in data["again"] if one["cells"]}
            if thief in cells:
                if ROOMS.index(cells[thief]["room"]) == kept and not cells[thief]["with"]:
                    return True
            elif not any(ROOMS.index(cell["room"]) == kept or short in cell["with"] for cell in cells.values()):
                return True
        return False

    can, stands = set(), {}

    def fits(*one) -> bool:
        if one not in stands:
            stands[one] = stand(*one)
        return stands[one]

    for thief in filter(brought, staff):
        for when in filter(within, range(4)):
            for liar, then in [(None, None), *((one, quarter) for one in talk if one != thief for quarter in range(4))]:
                if any((one, quarter) not in ((thief, when), (liar, then)) for one, (quarter, _) in now.items()):
                    continue
                if liar and within(then) and not any(rows[one][then][0] == OUT and liar in rows[one][then][1] for one in talk if one != liar and (one, then) != (thief, when)):
                    continue
                if all(fits(quarter, thief if quarter == when else None, liar if quarter == then else None) for quarter in range(4)):
                    can.add(thief)
    assert not set(buyers) & can
    return can


def shortest(case) -> tuple[int, set[int]]:
    """How many questions are enough, and who could be the thief after them."""
    session, number = follow.Questions(case), 0
    used = theft_proof.judge(case.case).used
    if used and used[0][0] == "buyer":
        session.ask(case.number[used[0][1]], "hour")
        session.ask(case.number[case.buyer], "from")
        return 2, solved(session.view())
    for one in case.people:
        session.ask(one["id"], "hour")
        number += 1
    for what, npc_id in used:
        who = case.number[npc_id]
        if what == "return":
            session.ask(who, "back")
            number += 1
            continue
        for one in holds(session.view()):
            if one[0] == str(who) and case.clash(*one) and session.hold(*one)["changes"]:
                session.ask(who, "why")
                number += 2
                break
    return number, solved(session.view())


class Worlds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(temp.cleanup)
        cls.folder = pathlib.Path(temp.name)
        cls.paths = [cls.folder / f"{seed}.save" for seed in SEEDS]
        with concurrent.futures.ProcessPoolExecutor(4) as pool:
            list(pool.map(lived, zip(cls.paths, SEEDS)))
        cls.cases, cls.all = [], []
        for path in cls.paths:
            conn = open_read(path)
            cls.addClassCleanup(conn.close)
            cls.cases += [follow.Followed(conn, number).ready() for number in told.playable(conn)]
        for case in cls.cases:
            session = follow.Questions(case)
            cls.all.append((case, everything(session), session.view()))

    def rows(self, case, sql: str) -> list[tuple]:
        return case.conn.execute(sql, (case.theft,)).fetchall()

    def test_there_are_enough_of_every_kind(self):
        self.assertGreater(len(self.cases), 60)
        self.assertGreater(sum(case.back is not None for case in self.cases), 10)
        self.assertGreater(sum(len(case.case.stories) > 1 for case in self.cases), 10)
        kinds = {one[1].split(":")[0] for _, got, _ in self.all for one in got if len(one) == 2}
        self.assertEqual(kinds, {"hour", "back", "from", "why", "talk", "put", "sold"})

    def test_every_order_gives_the_same_answers(self):
        for n, (case, got, view) in enumerate(self.all):
            for turn in range(3):
                session = follow.Questions(case)
                self.assertEqual(everything(session, random.Random(f"{n} {turn}")), got)
                again = session.view()
                for key in ("notebook", "again", "facts", "people"):
                    self.assertEqual(again[key], view[key])
                self.assertCountEqual(again["told"], view["told"])

    def test_what_they_say_about_the_hour_is_true_except_for_the_lies(self):
        lies = 0
        for case, _, view in self.all:
            paths = {one[0]: one[1:5] for one in self.rows(case, "SELECT npc_id, first, second, third, fourth FROM theft_there WHERE theft_id = ?")}
            silent = {one for one, in self.rows(case, "SELECT npc_id FROM theft_there WHERE talks AND theft_id = ?")}
            stories = {one[0]: one[1:] for one in self.rows(case, "SELECT npc_id, quarter, claimed, hides, admits, said_with FROM theft_story WHERE theft_id = ?")}
            for row in view["notebook"]:
                npc_id = case.whose[row["id"]]
                if npc_id in silent:
                    self.assertIsNone(row["cells"])
                    continue
                quarter, claimed, hides, admits, named = stories.get(npc_id, (None,) * 5)
                for n, cell in enumerate(row["cells"]):
                    part = paths[npc_id][n]
                    those = [case.short[one] for one in paths if one != npc_id and paths[one][n] == part]
                    if n == quarter and row["changed"] is None:
                        part, those = claimed, []
                        lies += 1
                    elif n == quarter and hides is None:  # the thief, who has given in
                        part, those = OUT, [case.short[named]] if named else []
                    self.assertEqual(cell, {"room": ROOMS[part], "with": sorted(those)})
                if row["changed"] is not None:
                    self.assertEqual((row["changed"], admits), (quarter, 1))
        self.assertGreater(lies, len(self.cases))

    def test_what_they_say_about_the_return_is_true(self):
        seen = set()
        for case, got, view in self.all:
            paths = {one[0]: one[1:] for one in self.rows(case, "SELECT npc_id, first, second, third, fourth, talks FROM theft_return_there WHERE theft_id = ?")}
            silent = {one for one, in self.rows(case, "SELECT npc_id FROM theft_there WHERE talks AND theft_id = ?")}
            self.assertEqual(len(view["again"]), len({*paths, *case.case.paths}) if case.back else 0)
            for row in view["again"]:
                npc_id, text = case.whose[row["id"]], got[row["id"], "back"]["said"][0]
                *path, talks = paths.get(npc_id, (None,))
                why = "Did not say" if npc_id in silent or talks == theft.SAYS_NOTHING else "Was not working" if npc_id not in paths else "Left it out" if talks else ""
                self.assertEqual(row["why"], why)
                seen.add(why)
                if why:
                    self.assertIsNone(row["cells"])
                    continue
                self.assertEqual(row["cells"], [{"room": ROOMS[part], "with": sorted(case.short[one] for one in paths if one != npc_id and paths[one][n] == part)}
                                                for n, part in enumerate(path)])
                moves = [path[0], *(new for old, new in zip(path, path[1:]) if new != old)]
                said = [AT.index(at) for at in re.findall("|".join(AT), text.lower())]
                self.assertEqual(said, moves, text)
        self.assertEqual(len(seen), 4)

    def test_every_follow_up_answer_matches_the_save(self):
        lines, seen = follow.lines(), {}

        def among(text, pool):
            return any(re.fullmatch(re.sub(r"\\\{\w+( \w+)?\\\}", ".+", re.escape(line)), text) for line in pool)

        for case, got, view in self.all:
            stories = {one[0]: one[1:] for one in self.rows(case, "SELECT npc_id, quarter, hides, excuse, with_id, said_with FROM theft_story WHERE theft_id = ?")}
            names = {row["row"]: row for row in view["notebook"] if row["row"]}
            for one, answer in got.items():
                said, voice = " ".join(answer["said"]), case.voices[case.whose[answer["id"]]]
                self.assertNotRegex(said + answer["asked"], r"[{}]|None")
                if len(one) == 3:
                    mine, theirs, at = names[one[0]], names[one[1]], one[2]
                    a, b = mine["cells"][at], theirs["cells"][at]
                    clash = (a["room"] == b["room"]) != (mine["short"] in b["with"]) or (a["room"] == b["room"]) != (theirs["short"] in a["with"])
                    story = stories.get(case.whose[mine["id"]])
                    gives = clash and mine["changed"] is None and f"{mine['row']}+" in names and story[0] == at
                    what = "changes" if gives else "stands" if clash else "fits"
                    self.assertTrue(among(said, lines[what][voice]), (what, said))
                    now = names[f"{mine['row']}+"]["cells"][at] if gives else a
                    for at_ in AT:
                        if at_ in said.lower():
                            self.assertEqual(ROOMS[AT.index(at_)], now["room"])
                    seen[what] = seen.get(what, 0) + 1
                    continue
                kind, _, by = one[1].partition(":")
                npc_id = case.whose[one[0]]
                silent = npc_id in case.case.silent
                if kind == "why":
                    _, hides, excuse, *_ = stories[npc_id]
                    self.assertIn(hides, (None, excuse))
                    self.assertTrue(among(said, lines["why"][follow.CHANGED[excuse]][voice]), said)
                elif kind in ("talk", "put", "sold") and silent:
                    self.assertEqual(answer["said"], [case._quiet(npc_id)])
                elif kind == "talk":
                    quarter, hides, _, other, named = stories[case.whose[int(by)]]
                    self.assertEqual(npc_id, named if hides is None else other)
                    cell = names[str(one[0])]["cells"][quarter]
                    with_them = cell["room"] == "Out back" and case.short[case.whose[int(by)]] in cell["with"]
                    self.assertTrue(with_them or hides is None or npc_id in stories)
                    self.assertTrue(among(said, lines["talk"]["true" if with_them else "false"][voice]), said)
                    seen[f"talk {with_them}"] = 1
                elif kind in ("put", "sold"):
                    self.assertTrue(among(said, lines[kind][voice]), said)
                elif kind == "from":
                    self.assertIn(case.short[case.thief], said)
        self.assertEqual(set(seen), {"fits", "stands", "changes", "talk True", "talk False"})

    def test_people_with_the_same_voice_do_not_repeat_each_other(self):
        for case, got, _ in self.all:
            used = {}
            for one, answer in got.items():
                kind = one[1].split(":")[0] if len(one) == 2 else case._reacts(*one)
                if kind in ("put", "why", "fits", "stands", "changes") and case.whose[answer["id"]] not in case.case.silent:
                    used.setdefault((kind, case.voices[case.whose[answer["id"]]]), {}).setdefault(answer["id"], set()).update(answer["said"])
            for (kind, voice), those in used.items():
                size = len(follow.lines()[kind][voice]) if kind != "why" else 1
                if kind != "why" and len(those) <= size:
                    for one, other in itertools.combinations(those.values(), 2):
                        self.assertFalse(one & other, (kind, voice, those))

    def test_every_case_is_solved_from_the_notebook_alone_in_twelve_questions(self):
        for case, _, view in self.all:
            number, could = shortest(case)
            self.assertEqual(could, {case.number[case.thief]})
            self.assertLessEqual(number, 12)
            self.assertIn(case.number[case.thief], solved(view))

    def test_which_cases_need_more_than_the_first_question(self):
        """The tool asks the engine's checker. This counts the same from the notebook."""
        harder = 0
        for case, _, view in self.all:
            alone = solved(view, first_only=True) == {case.number[case.thief]}
            self.assertEqual(follow.solved_by_first_answers(case.case), alone)
            harder += not alone
        self.assertTrue(0 < harder < len(self.all))

    def test_nothing_comes_before_it_was_asked(self):
        """Neither an answer, nor a name, nor a question that follows from it."""
        keys = {"place", "date", "hours", "today", "facts", "times", "people", "callers", "notebook", "recap", "rules", "back", "again", "told", "questions"}
        for n, (case, got, _) in enumerate(self.all):
            chance, session = random.Random(n), follow.Questions(case)
            first = session.view()
            self.assertEqual(set(first), keys)
            self.assertEqual((first["notebook"], first["again"], first["told"], first["recap"]), ([], [], [], None))
            self.assertEqual([one["name"] for one in first["callers"]], sorted(one["name"] for one in first["callers"]))
            self.assertTrue(all(not one["follow"] for one in first["questions"].values()))
            self.assertEqual(len({tuple(q["key"] for q in one["general"]) for who, one in first["questions"].items() if who <= len(case.people)}), 1)
            if case.buyer:
                self.assertNotIn(case.full[case.buyer], json.dumps(first))
            bare = json.dumps(first | {which: [{key: value for key, value in one.items() if key != "portrait"} for one in first[which]] for which in ("people", "callers")})
            self.assertNotRegex(bare, r"thief|silent|clash|admits|claimed|buyer|witness|liar")
            heard = set()
            for _ in range(8):
                view = session.view()
                offered = [(who, one["key"]) for who, those in view["questions"].items() for one in those["general"] + those["follow"] if not one["asked"]]
                for one in set(got) - set(offered) - heard - set(holds(view)):
                    with self.assertRaises(told.NotThere):
                        session.ask(*one) if len(one) == 2 else session.hold(*one)
                for who, key in offered:
                    kind, _, by = key.partition(":")
                    if by:  # somebody has just said it
                        self.assertIn((int(by), "hour" if kind == "put" else "why"), heard)
                    if kind == "sold":
                        self.assertIn((case.number[case.buyer], "from"), heard)
                    if kind == "why":
                        self.assertIn(f"{who}+", [row["row"] for row in view["notebook"]])
                self.assertEqual({row["id"] for row in view["notebook"]}, {who for who, key in (one for one in heard if len(one) == 2) if key == "hour"})
                self.assertEqual({row["id"] for row in view["again"]}, {who for who, key in (one for one in heard if len(one) == 2) if key == "back"})
                self.assertEqual({row["row"] for row in view["notebook"] if row["changed"] is not None}, {f"{one[0]}+" for one in heard if len(one) == 3 and got[one]["changes"]})
                left = offered + [one for one in holds(view) if one not in heard]
                if not left:
                    break
                one = chance.choice(left)
                heard.add(one)
                session.ask(*one) if len(one) == 2 else session.hold(*one)

    def test_follow_ups_come_newest_first(self):
        most = 0
        for n, (case, *_) in enumerate(self.all):
            chance, session, order = random.Random(n), follow.Questions(case), {}
            for one in sorted(case.people, key=lambda _: chance.random()):
                before = session.view()["questions"]
                session.ask(one["id"], "hour")
                for who, those in session.view()["questions"].items():
                    was = [q["key"] for q in before.get(who, {"follow": []})["follow"]]
                    now = [q["key"] for q in those["follow"]]
                    self.assertEqual(now[len(now) - len(was):], was)
                    most = max(most, len(now))
        self.assertGreater(most, 0)

    def test_another_thief_changes_no_question_until_an_answer_differs(self):
        same = steps = 0
        for path in self.paths[:10]:
            copy = self.folder / "swap.save"
            shutil.copyfile(path, copy)
            with contextlib.closing(open_read(path)) as conn, contextlib.closing(sqlite3.connect(copy)) as other:
                for number in told.playable(conn):
                    case = theft_proof.load(conn, number)
                    for who in case.paths:
                        if who in case.stories or who in case.silent:
                            continue
                        self.swap(other, number, case.thief, who)
                        true, false = (follow.Questions(follow.Followed(one, number)) for one in (conn, other))
                        chance = random.Random(number)
                        while True:
                            view = true.view()
                            self.assertEqual(json.dumps(false.view()), json.dumps(view))
                            same += 1
                            left = [(npc, one["key"]) for npc, those in view["questions"].items() for one in those["general"] + those["follow"] if not one["asked"]]
                            left += [one for one in holds(view) if one not in true._asked]
                            if not left:
                                break
                            one = chance.choice(left)
                            a, b = (s.ask(*one) if len(one) == 2 else s.hold(*one) for s in (true, false))
                            if a != b or true.view()["notebook"] != false.view()["notebook"] or true.view()["again"] != false.view()["again"]:
                                break
                            steps += 1
                            if steps % 7 == 0:
                                break
                        other.rollback()
        self.assertGreater(same, 100)
        self.assertGreater(steps, 30)

    @staticmethod
    def swap(conn, number: int, thief: int, who: int) -> None:
        """Gives everything that is saved about the one to the other."""
        conn.execute("UPDATE theft SET thief_id = ? WHERE id = ?", (who, number))
        for table, columns in {"theft_there": ("npc_id",), "theft_return_there": ("npc_id",), "theft_story": ("npc_id", "with_id", "said_with"),
                               "theft_fate": ("witness_id",), "theft_stored": ("npc_id", "witness_id")}.items():
            for column in columns:
                for old, new in ((thief, -1), (who, thief), (-1, who)):
                    conn.execute(f"UPDATE {table} SET {column} = ? WHERE theft_id = ? AND {column} = ?", (new, number, old))

    def test_any_statement_can_be_held_against_any_other(self):
        """Also one that fits. The player gets no list of those that do not."""
        fitting = 0
        for case, got, view in self.all:
            rows = [row for row in view["notebook"] if row["cells"] and row["changed"] is None]
            for mine, theirs in itertools.permutations(rows, 2):
                for quarter in range(4):
                    fitting += not case.clash(mine["row"], theirs["row"], quarter)
                    self.assertIn((mine["row"], theirs["row"], quarter), got)
            session = follow.Questions(case)
            with self.assertRaises(told.NotThere):
                session.hold(rows[0]["row"], rows[1]["row"], 0)  # before either was asked
        self.assertGreater(fitting, 1000)

    def test_the_recap_tells_of_every_lie_and_of_what_settles_it(self):
        for case, _, view in self.all:
            for guess in (case.number[case.thief], next(one["id"] for one in case.people if one["id"] != case.number[case.thief])):
                session = follow.Questions(case)
                session.name(guess)
                recap = session.view()["recap"]
                facts = dict(recap["facts"])
                self.assertEqual(recap["right"], guess == case.number[case.thief])
                self.assertNotRegex(json.dumps(recap), r"None|\{\w|  ")
                self.assertEqual("The harmless lie" in facts, len(case.case.stories) > 1)
                self.assertEqual("The thief’s second lie" in facts, case.case.stories[case.thief].admits)
                for what in ("What was taken", "When", "Why", "The thief’s lie", "What became of it", "What settles it"):
                    self.assertTrue(facts[what], what)
                if case.back:
                    self.assertIn(view["back"]["date"], facts["What became of it"])
                for do in (lambda: session.ask(1, "hour"), lambda: session.hold("1", "2", 0), lambda: session.name(1)):
                    with self.assertRaises(told.Done):
                        do()

    def test_the_reason_for_a_harmless_lie_is_the_one_that_was_saved(self):
        seen = set()
        for case, _, _ in self.all:
            for npc_id, hides, source, other in self.rows(case, "SELECT npc_id, hides, source, with_id FROM theft_story WHERE hides IS NOT NULL AND theft_id = ?"):
                text = dict(case.lies)["The harmless lie"]
                self.assertTrue(text.startswith(f"{case.short[npc_id]} claimed"))
                if hides == theft.TALK:
                    self.assertIn(f"a private talk with {case.short[other]}", text)
                elif hides == theft.CALL:
                    name, = case.conn.execute("SELECT w.name FROM vacancy v JOIN post p ON p.id = v.post_id JOIN workplace w ON w.id = p.workplace_id WHERE v.id = ?", (source,)).fetchone()
                    self.assertIn(name, text)
                else:
                    self.assertIn("a break", text)
                seen.add(hides)
        self.assertEqual(seen, {theft.CALL, theft.TALK, theft.BREAK})

    def test_a_returned_thing_is_told_at_the_start(self):
        for case, _, _ in self.all:
            view = follow.Questions(case).view()
            self.assertEqual(view["rules"][0], "An innocent person may lie about something harmless. If that lie is about the time the thing could have been taken, "
                                               "somebody else can place them.")
            row = self.rows(case, "SELECT hour, gone_at, back_at FROM theft_return WHERE theft_id = ?")
            self.assertEqual(view["back"] is not None, bool(row))
            if row:
                (hour, gone, found), = row
                facts = view["back"]["facts"]
                self.assertIn(f"{told.on_the_clock(hour)} to {told.on_the_clock(hour + 4)}", facts[0])
                self.assertIn(f"last seen empty at {told.on_the_clock(gone)}", facts[1])
                self.assertIn(f"found there at {told.on_the_clock(found)}", facts[2])

    def test_playing_changes_nothing_in_the_world(self):
        path = self.paths[0]
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        with contextlib.closing(open_read(path)) as conn:
            for number in told.playable(conn):
                session = follow.Questions(follow.Followed(conn, number))
                everything(session)
                session.name(1)
                session.view()
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)


class TheLines(unittest.TestCase):
    def test_they_are_the_approved_ones(self):
        text = (ROOT / "docs/superpowers/specs/2027-01-01-theft-follow-up-lines.md").read_text("utf-8")
        approved = [re.sub(r"\s\*$", "", row.strip().strip("|").split("|")[-1].strip()) for row in text.splitlines()
                    if re.match(r"\| (.+ \| )?(Chatty|Quiet|Careful|Blunt|Q\d) \|", row)]
        ours = []

        def walk(one):
            for each in one.values() if isinstance(one, dict) else one if isinstance(one, list) else ():
                walk(each)
            if isinstance(one, str):
                ours.append(one)
        walk(tomllib.loads((ROOT / "tools/diner_case/follow.toml").read_text("utf-8")))
        self.assertEqual(len(ours), 92)
        self.assertCountEqual(ours, approved)


class TheThreeCases(unittest.TestCase):
    """The cases Jay plays. So a failure says which rule was broken, and nothing about a case."""

    def test_how_they_are_chosen_and_that_each_can_be_solved(self):
        self.assertEqual((tool.FIRST, tool.YEARS, tool.KINDS), (301, 10, ("liar", "returned", "any")))
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            got = tool.chosen(pathlib.Path(folder))
            wanted, used = [], set()
            worlds = sorted(pathlib.Path(folder).glob("*.save"))
            able = {}
            for path in worlds:
                with contextlib.closing(open_read(path)) as conn:
                    order = [n for n, in conn.execute("SELECT id FROM theft ORDER BY day DESC, id DESC")]
                    able[path] = []
                    for number in sorted(told.playable(conn), key=order.index):
                        case = follow.Followed(conn, number)
                        session = follow.Questions(case)
                        for one in case.people:
                            session.ask(one["id"], "hour")
                        view = session.view()
                        first = {row["id"]: row for row in view["notebook"] if row["cells"]}
                        harder = solved(view, first_only=True) != {case.number[case.thief]}
                        liar = conn.execute("SELECT npc_id, quarter FROM theft_story WHERE hides IS NOT NULL AND theft_id = ?", (number,)).fetchone()
                        against = liar and case.number[liar[0]] in first and any(
                            (a["room"] == b["room"]) != (case.short[liar[0]] in b["with"]) for one, row in first.items() if one != case.number[liar[0]]
                            for a, b in [(first[case.number[liar[0]]]["cells"][liar[1]], row["cells"][liar[1]])])
                        back = conn.execute("SELECT 1 FROM theft_return WHERE theft_id = ?", (number,)).fetchone()
                        able[path].append((number, {"any"} | ({"liar"} if harder and against else set()) | ({"returned"} if harder and back else set())))
            for kind in ("liar", "returned", "any"):
                path, number = next((path, number) for path in worlds if path not in used for number, kinds in able[path] if kind in kinds)
                used.add(path)
                wanted.append((str(path), number))
            self.assertTrue(len(got) == len({path for path, _ in got}) == 3, "three cases from three worlds")
            self.assertTrue(sorted(got) == sorted(wanted), "the newest that fits, in the first world that has one")
            self.assertTrue(got == tool.shuffled(wanted), "in the drawn order")
            for one in got:
                with contextlib.closing(open_read(pathlib.Path(one[0]))) as conn:
                    case = follow.Followed(conn, one[1])
                    number, could = shortest(case)
                    self.assertTrue(number <= 12, "no more than twelve questions")
                    self.assertTrue(could == {case.number[case.thief]}, "exactly one answer")


if __name__ == "__main__":
    unittest.main()
