"""What a player can learn in a theft case (tools/diner_told.py), and choosing the cases (tools/diner_cases.py)."""
import concurrent.futures
import contextlib
import dataclasses
import hashlib
import json
import pathlib
import re
import shutil
import sqlite3
import sys
import tempfile
import unittest

from origin.config import before_friends, with_thefts
from origin.engine import theft, theft_proof
from origin.engine.clock import DAY, YEAR
from origin.engine.scheduler import advance
from origin.knowledge.player import open_read
from origin.store.db import open_save
from origin.world.region import create_world

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import diner_told as told  # noqa: E402
from diner_cases import newest  # noqa: E402

SEEDS = range(301, 321)
ROOMS = ("Front", "Kitchen", "Storeroom", "Office", "Out back")
AT = ("out front", "in the kitchen", "in the storeroom", "in the office", "out back")


def lived(job) -> None:
    path, seed = job
    config = before_friends()
    create_world(path, seed=seed, config=dataclasses.replace(config, work=config.work | {"theft": told.settings() | {"chance": 1.0}}))
    with contextlib.closing(open_save(path)) as store:
        advance(store, config, 3 * YEAR)


class Worlds(unittest.TestCase):
    """Twenty worlds of three years with many thefts, and every case in a diner that could be given to a player."""

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(temp.cleanup)
        cls.folder = pathlib.Path(temp.name)
        cls.paths = [cls.folder / f"{seed}.save" for seed in SEEDS]
        with concurrent.futures.ProcessPoolExecutor(4) as pool:
            list(pool.map(lived, zip(cls.paths, SEEDS)))
        cls.cases = []
        for path in cls.paths:
            conn = open_read(path)
            cls.addClassCleanup(conn.close)
            cls.cases += [told.Told(conn, number) for number in told.playable(conn)]

    def test_there_are_enough(self):
        self.assertGreater(len(self.cases), 60)

    def test_every_cell_of_the_notebook_matches_the_save_except_the_one_lie(self):
        lies = 0
        for case in self.cases:
            row = dict(zip((c[0] for c in case.conn.execute("SELECT * FROM theft").description),
                           case.conn.execute("SELECT * FROM theft WHERE id = ?", (case.theft,)).fetchone()))
            there = {one[1]: one for one in case.conn.execute("SELECT * FROM theft_there WHERE theft_id = ?", (case.theft,))}
            names = {npc_id: case.short[npc_id] for npc_id in there}
            self.assertEqual(len(set(names.values())), len(names))
            for npc_id, one in there.items():
                answer = case.answer(case.number[npc_id])
                if one[7]:
                    self.assertIsNone(answer["cells"])
                    self.assertEqual(len(answer["said"]), 1)
                    continue
                for quarter, cell in enumerate(answer["cells"]):
                    lie = npc_id == row["thief_id"] and quarter == row["taken"]
                    part = one[6] if lie else one[2 + quarter]
                    others = [] if lie else [names[other] for other, its in there.items() if other != npc_id and its[2 + quarter] == part]
                    self.assertEqual(cell, {"room": ROOMS[part], "with": sorted(others)})
                    lies += lie
        self.assertEqual(lies, len(self.cases))

    def test_what_they_say_about_where_they_were_is_their_row(self):
        for case in self.cases:
            for one in case.people:
                answer = case.answer(one["id"])
                if answer["cells"] is None:
                    continue
                text, rooms = answer["said"][0], [AT[ROOMS.index(cell["room"])] for cell in answer["cells"]]
                if text.endswith(" the whole hour."):
                    self.assertEqual({text.removeprefix("I was ").removesuffix(" the whole hour.")}, set(rooms))
                    continue
                parts, heard, quarter = text.removeprefix("I was ").removesuffix(".").split(", then "), [], 0
                for part in parts[:-1]:
                    room, until = part.split(" until ")
                    hour, minutes = map(int, until.split(":"))
                    end = (minutes // 15) or 4
                    self.assertEqual(hour, (case.hour // 4 + (end == 4) - 1) % 12 + 1)
                    heard += [room] * (end - quarter)
                    quarter = end
                self.assertEqual(heard + [parts[-1]] * (4 - quarter), rooms)

    def test_the_other_facts_match_the_save(self):
        seen = {"hidden": 0, "last": 0, "missing": 0, "later": 0, "bought": 0}
        for case in self.cases:
            row = case.conn.execute("SELECT seen_by, missed_by, thief_id, owner_id, thing, day FROM theft WHERE id = ?", (case.theft,)).fetchone()
            silent = {who for who, talks in case.conn.execute("SELECT npc_id, talks FROM theft_there WHERE theft_id = ?", (case.theft,)) if talks}
            fates = case.conn.execute("SELECT what, witness_id, buyer_id, day, part FROM theft_fate WHERE theft_id = ?", (case.theft,)).fetchall()
            for npc_id, number in case.number.items():
                more = case.answer(number)["more"]
                expected = []
                for what, witness, buyer, day, part in fates:
                    if witness == npc_id and what == theft.HIDDEN:
                        expected.append(("hidden", case.short[row[2]], AT[part]))
                    if buyer == npc_id:
                        expected.append(("bought", case.short[row[2]], case.day(day)))
                if row[0] == npc_id:
                    expected.append(("last", case.time(case.seen), AT[case.kept]))
                if row[1] == npc_id:
                    expected.append(("missing", case.time(case.missed)))
                expected += [("later", case.short[buyer], case.day(day)) for what, witness, buyer, day, _ in fates if witness == npc_id and what == theft.SOLD]
                if npc_id in silent:
                    expected = []
                self.assertEqual(len(more), len(expected), (more, expected))
                for text, (kind, *parts) in zip(more, expected):
                    seen[kind] += 1
                    for part in parts:
                        self.assertIn(part, text)
                    self.assertNotRegex(text, r"[{}]")
        self.assertTrue(all(seen.values()), seen)

    def test_the_owner_always_talks_and_a_buyer_too(self):
        for case in self.cases:
            owner, = case.conn.execute("SELECT owner_id FROM theft WHERE id = ?", (case.theft,)).fetchone()
            for npc_id in filter(None, (owner, case.buyer)):
                self.assertNotIn(case.answer(case.number[npc_id])["said"][-1], case.lines["line"]["WILL NOT TALK"].values())

    def test_the_remark_fits_and_nobody_repeats_one(self):
        kinds = set()
        for case in self.cases:
            used = []
            for one in case.people:
                answer = case.answer(one["id"])
                if answer["cells"] is None:
                    continue
                remark, cells = answer["said"][1], answer["cells"]
                voice, kind = next((voice, kind) for voice, sets in case.lines["remark"].items() for kind, texts in sets.items() if remark in texts)
                kinds.add((voice, kind))
                rooms = {cell["room"] for cell in cells}
                self.assertTrue({"ANY": True, "STAYED": len(rooms) == 1, "MOVED": len(rooms) > 1, "ALONE": any(not cell["with"] for cell in cells)}[kind])
                used.append(remark)
            self.assertEqual(len(used), len(set(used)))
        self.assertEqual(len(kinds), 16)

    def test_every_case_is_solved_from_the_notebook_alone(self):
        """Nothing here reads the world: only what the browser is given after everybody has been asked."""
        traced = 0
        for case in self.cases:
            session = told.Session(case)
            for one in session.view()["people"]:
                session.ask(one["id"])
            for one in session.view()["callers"]:
                session.ask(one["id"])
            found, by_trace = solved(session.view())
            session.name(found)
            self.assertTrue(session.view()["recap"]["right"])
            traced += by_trace
        self.assertGreater(traced, 0)

    def test_the_browser_never_gets_more_than_was_learned(self):
        for case in self.cases[:40]:
            session = told.Session(case)
            first = session.view()
            self.assertEqual(set(first), {"place", "date", "hours", "today", "facts", "times", "people", "callers", "notebook", "recap"})
            self.assertEqual((first["notebook"], first["callers"], first["recap"]), ([], [], None))
            self.assertEqual({key for one in first["people"] for key in one}, {"id", "name", "age", "work", "portrait", "outfit", "x", "y", "way"})
            self.assertEqual([one["name"] for one in first["people"]], sorted(one["name"] for one in first["people"]))
            if case.buyer:
                self.assertNotIn(case.full[case.buyer], json.dumps(first))
                with self.assertRaises(told.NotThere):
                    session.ask(case.number[case.buyer])
            with self.assertRaises(told.NotThere):
                session.ask(99)
            one = first["people"][0]["id"]
            session.ask(one)
            second = session.view()
            self.assertEqual([row["id"] for row in second["notebook"]], [one])
            self.assertEqual({key: second[key] for key in ("facts", "people", "recap")}, {key: first[key] for key in ("facts", "people", "recap")})
            self.assertEqual(session.ask(one), session.ask(one))

    def test_a_buyer_can_be_asked_once_named(self):
        bought = 0
        for case in self.cases:
            session = told.Session(case)
            for one in case.people:
                before = session.view()["callers"]
                more = session.ask(one["id"])["more"]
                now = session.view()["callers"]
                if case.buyer and any(case.full[case.buyer] in text for text in more):
                    self.assertEqual((before, [one["name"] for one in now]), ([], [case.full[case.buyer]]))
                    self.assertIn(case.short[case.thief], session.ask(now[0]["id"])["said"][0])
                    bought += 1
                elif not before:
                    self.assertEqual(now, [])
        self.assertGreater(bought, 0)

    def test_another_thief_changes_nothing_before_anybody_is_asked(self):
        swapped = 0
        for path in self.paths:
            copy = self.folder / "swap.save"
            shutil.copyfile(path, copy)
            with contextlib.closing(open_read(path)) as conn, contextlib.closing(sqlite3.connect(copy)) as other:
                for number in told.playable(conn):
                    first = json.dumps(told.Session(told.Told(conn, number)).view())
                    case = theft_proof.load(conn, number)
                    owner, = conn.execute("SELECT owner_id FROM theft WHERE id = ?", (number,)).fetchone()
                    for who in case.paths:
                        if who in (case.thief, owner):
                            continue
                        other.execute("UPDATE theft SET thief_id = ? WHERE id = ?", (who, number))
                        rows = {one[1]: one[2:] for one in conn.execute("SELECT * FROM theft_there WHERE theft_id = ?", (number,))}
                        rows[who], rows[case.thief] = rows[case.thief], rows[who]
                        other.executemany("UPDATE theft_there SET first = ?, second = ?, third = ?, fourth = ?, claimed = ?, talks = ?, role = ?"
                                          " WHERE theft_id = ? AND npc_id = ?", [(*values, number, npc_id) for npc_id, values in rows.items()])
                        other.execute("UPDATE theft_fate SET witness_id = CASE witness_id WHEN ?1 THEN ?2 WHEN ?2 THEN ?1 END"
                                      " WHERE theft_id = ?3 AND witness_id IN (?1, ?2)", (who, case.thief, number))
                        if theft_proof.judge(theft_proof.load(other, number)).proven:
                            self.assertEqual(json.dumps(told.Session(told.Told(other, number)).view()), first)
                            swapped += 1
                        other.rollback()
        self.assertGreater(swapped, 50)

    def test_playing_changes_nothing_in_the_world(self):
        path = self.paths[0]
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        with contextlib.closing(open_read(path)) as conn:
            for number in told.playable(conn):
                session = told.Session(told.Told(conn, number))
                for one in session.view()["people"]:
                    session.ask(one["id"])
                session.name(1)
                session.view()
            with self.assertRaises(sqlite3.OperationalError):
                conn.execute("DELETE FROM theft")
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)

    def test_naming_is_one_guess_and_always_followed_by_the_recap(self):
        for case in self.cases[:40]:
            thief = case.number[case.thief]
            for guess in (thief, next(one["id"] for one in case.people if one["id"] != thief)):
                session = told.Session(case)
                with self.assertRaises(told.NotThere):
                    session.name(99)
                session.name(guess)
                recap = session.view()["recap"]
                self.assertEqual(recap["right"], guess == thief)
                self.assertEqual(recap["thief"], case.full[case.thief])
                self.assertEqual(set(recap), {"right", "named", "thief", "facts", "timeline"})
                self.assertEqual([name for name, _ in recap["facts"]], ["What was taken", "When", "Why", "The lie", "Who broke it", "What became of it"])
                self.assertNotRegex(json.dumps(recap), r"None|\{\w")
                with self.assertRaises(told.Done):
                    session.name(guess)
                with self.assertRaises(told.Done):
                    session.ask(1)

    def test_where_they_stand_comes_from_their_work_alone(self):
        used = set()
        for case in self.cases:
            spots = [(one["x"], one["y"]) for one in case.people]
            self.assertEqual(len(set(spots)), len(spots))
            self.assertEqual(told.stands([one["work"] for one in case.people]),
                             [{key: one[key] for key in ("x", "y", "way")} for one in case.people])
            used |= {(one["work"], told.part_of(one["work"])) for one in case.people}
        self.assertLessEqual({("Chef", "kitchen"), ("Food service worker", "front"), ("Restaurant manager", "office")}, used)

    def test_the_newest_provable_one_is_taken(self):
        for path in self.paths[:8]:
            with contextlib.closing(open_read(path)) as conn:
                found = conn.execute("SELECT t.id FROM theft t JOIN workplace_kind k USING (workplace_id) WHERE k.kind = 'diner' AND noticed IS NOT NULL"
                                     " ORDER BY day DESC, t.id DESC").fetchall()
                self.assertEqual(newest(conn), next((n for n, in found if theft_proof.judge(theft_proof.load(conn, n)).proven), None))


def solved(data: dict) -> tuple[int, bool]:
    """Whoever could have lied, by trying every way in which people who said nothing may have moved. From the page's own data."""
    rows, short = {row["id"]: row for row in data["notebook"]}, {row["id"]: row["short"] for row in data["notebook"]}
    who = {name: number for number, name in short.items()}
    staff = [one["id"] for one in data["people"]]
    kept = next(number for number, at in enumerate(AT) if at in data["facts"][1])
    clock = [data["times"].index(t) for t in data["times"]]
    window = [told.quarter_of(re.search(r"\d+:\d\d [AP]M", fact)[0], data["hours"]) for fact in data["facts"][2:4]]
    heard = {(one, q): (ROOMS.index(cell["room"]), frozenset(who[name] for name in cell["with"]))
             for one in staff if rows[one]["cells"] for q, cell in enumerate(rows[one]["cells"])}
    quiet = [one for one in staff if not rows[one]["cells"]]

    def fits(q: int, liar: int | None) -> bool:
        said = {one: heard[one, q] for one in staff if (one, q) in heard and one != liar}
        if liar is not None and (any(part == kept for part, _ in said.values()) or heard.get((liar, q), (None,))[0] == kept):
            return False
        free = [one for one in quiet if one != liar]
        stood = {one: part for one, (part, _) in said.items()} | ({liar: kept} if liar is not None else {})

        def each(left: list) -> bool:
            if not left:
                return all(those == frozenset(o for o in stood if o != one and stood[o] == part) for one, (part, those) in said.items())
            for part in range(5):
                if liar is not None and part == kept:
                    continue
                stood[left[0]] = part
                if each(left[1:]):
                    del stood[left[0]]
                    return True
                del stood[left[0]]
            return False
        return each(free)

    true = [fits(q, None) for q in clock]
    left = {one for one in staff if any(window[0] < q < window[1] and fits(q, one) and all(true[o] for o in clock if o != q) for q in clock)}
    texts = [text for row in rows.values() for text in row["more"]]
    callers = {row["name"] for row in rows.values() if row["id"] not in staff}
    traced = {number for number in staff for text in texts
              if re.search(rf"(saw|Saw|from) {re.escape(short[number])}\b", text) and ("put something away" in text or "ought" in text)}
    if traced:
        assert len(traced) == 1 and (callers or any("put something away" in text for text in texts))
        left &= traced
    assert len(left) == 1, (left, traced)
    return left.pop(), bool(traced)


class TheLines(unittest.TestCase):
    def test_they_are_the_approved_ones(self):
        text, lines = (ROOT / "docs/superpowers/specs/2026-12-31-theft-witness-lines.md").read_text("utf-8"), told.read()
        approved = {re.sub(r"\s\*$", "", row.split("|")[-2].strip()) for row in text.splitlines()
                    if re.match(r"\| ([A-Z ]+ \| )?(Chatty|Quiet|Careful|Blunt) \|", row)}
        ours = [one for voice in lines["remark"].values() for texts in voice.values() for one in texts]
        ours += [one for voices in lines["line"].values() for one in voices.values()]
        self.assertEqual((len(ours), set(ours)), (64, approved))
        for voice in lines["remark"].values():
            self.assertEqual({kind: len(texts) for kind, texts in voice.items()}, {"ANY": 4, "STAYED": 2, "MOVED": 2, "ALONE": 2})

    def test_every_blank_for_every_thing(self):
        things = with_thefts().work["theft"]["things"]
        for name, thing in things.items():
            for voice in told.VOICES.values():
                for what in told.read()["line"]:
                    mine = thing["whose"] != "the place"
                    text = told.fill(told.read()["line"][what][voice], thing=name, mine=mine, name="Nora", at="in the kitchen", time="7:30", day="on Tuesday")
                    self.assertNotRegex(text, r"[{}]")
                    bare = re.sub(r"^an? ", "", name)
                    if "THE THING" in told.read()["line"][what][voice]:
                        self.assertIn(f"my {bare}" if mine else f"the {bare}", text)
                    if "THAT THING" in told.read()["line"][what][voice]:
                        self.assertIn(f"that {bare}", text)
        self.assertEqual(told.fill("{THE THING} {THAT THING}", thing="a notebook of recipes", mine=True), "my notebook of recipes that notebook of recipes")

    def test_days_are_weekdays_for_six_days_and_dates_before(self):
        self.assertEqual(told.spoken_day(0, 6), "on Thursday")  # January 1, 1970
        self.assertEqual(told.spoken_day(0, 7), "on January 1")

    def test_the_voice_comes_from_the_traits(self):
        for trait, voice in told.VOICES.items():
            self.assertEqual(told.voice(1, 5, {trait, "Loyal"}), voice)
        self.assertIn(told.voice(1, 5, {"Outgoing", "Stubborn"}), ("Chatty", "Blunt"))
        self.assertEqual({told.voice(1, who, set()) for who in range(60)}, set(told.VOICES.values()))


if __name__ == "__main__":
    unittest.main()
