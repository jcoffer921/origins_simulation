"""What arguments are about (docs/superpowers/specs/2026-12-28-argument-subjects-plan.md)."""
import collections
import dataclasses
import json
import sqlite3
from unittest import mock

from origin.config import default_config
from origin.engine import social
from origin.engine.clock import YEAR
from origin.engine.scheduler import advance
from origin.knowledge import developer, player
from origin.store import encounters
from origin.store.db import open_save
from origin.world import lines
from origin.world.region import create_world
from tests import test_social
from tests.helpers import StoreCase

SCENES = "SELECT id, at, act, answer, tie, follows, mishap FROM encounter ORDER BY id"


def changed(**rules):
    return dataclasses.replace(default_config(), social=default_config().social | rules)


class Subjects(test_social.Lived):
    def arguments(self):
        return [row for row in self.rows if row["act"] == "argue"]

    def out_of_work(self, npc_id, at):
        if self.job(npc_id, at) is not None:
            return False
        last = self.find("SELECT ended, why FROM job WHERE npc_id = ? AND ended < ? ORDER BY ended"
                         " DESC LIMIT 1", (npc_id, at)).fetchone()
        return bool(last and last[0] >= at - YEAR and last[1] in (2, 3) and not self.find(
            "SELECT 1 FROM retirement WHERE npc_id = ? AND retired_at >= ? AND retired_at < ?",
            (npc_id, last[0], at)).fetchone())

    def possible(self, row):
        """The table of the plan, worked out from the records alone."""
        one, two = row["people"]
        ages, at = [self.age(npc_id, row["at"]) for npc_id in (one, two)], row["at"]
        work = self.job(one, at)
        together = work is not None and work == self.job(two, at)
        home = self.people[one][2] == self.people[two][2]
        found = {"whose turn", "noise or space"}
        if max(ages) < 18 or min(ages) >= 18 and not together:
            found.add("a game")
        if together or min(ages) >= 13:
            found.add("how to do a job")
        if home:
            found.add("chores")
        if home and min(ages) >= 18 and any(self.out_of_work(npc_id, at) for npc_id in (one, two)):
            found.add("being out of work")
        return found

    def quarrel_before(self, row):
        """The open quarrel that whoever starts this one still has with the other."""
        before = self.by_id[row["follows"]] if row["follows"] else None
        return before if before and before["act"] == "argue" else None

    def test_every_argument_has_one_and_nothing_else_does(self):
        for row in self.rows:
            self.assertEqual(bool(row["subject"]), row["act"] == "argue")
        self.assertLessEqual(set(lines.SUBJECTS[1:-1]), {row["subject"] for row in self.arguments()})

    def test_each_was_possible_on_its_date(self):
        new = [row for row in self.arguments() if not self.quarrel_before(row)]
        self.assertGreater(len(new), 500)
        for row in new:
            self.assertIn(row["subject"], self.possible(row))

    def test_an_open_quarrel_keeps_its_subject(self):
        kept = [row for row in self.arguments() if self.quarrel_before(row)]
        self.assertGreater(len(kept), 200)
        for row in kept:
            self.assertEqual(row["subject"], self.quarrel_before(row)["subject"])

    def test_chores_and_being_out_of_work_are_never_seen(self):
        private = [row for row in self.arguments() if row["subject"] in lines.PRIVATE]
        self.assertGreater(len(private), 50)
        self.assertEqual({row["place"] for row in private}, {None})

    def test_every_line_is_for_that_subject(self):
        seen = collections.Counter()
        for row in self.rows:
            line = self.names.get(row["line"])
            if line is None or not line.subject or row["mishap"]:
                continue
            about = row if row["act"] == "argue" else self.by_id[row["follows"]]
            self.assertIsNotNone(about["place"])  # words never tell of what nobody saw
            self.assertEqual(about["subject"], line.subject)
            seen[row["act"]] += 1
        self.assertGreater(seen["argue"], 100)
        self.assertGreater(seen["apologize"], 1)


class OutOfWork(Subjects):
    """The same where it is the subject whenever it can be, for it seldom can: in about 7 arguments
    a year among 2,000 people. There is more arguing than usual, since friends take some of the free moments."""

    config = changed(acts=default_config().social["acts"] | {"argue": 30}, subjects=default_config().social["subjects"] | {
        "being out of work": [0, 0, 100_000, 100_000]})

    def test_it_comes_up_whenever_it_can_and_only_then(self):
        new = [row for row in self.arguments() if not self.quarrel_before(row) and row["place"] is None]
        about = [row for row in new if row["subject"] == "being out of work"]
        self.assertGreater(len(about), 5)
        self.assertEqual(about, [row for row in new if "being out of work" in self.possible(row)])

    def test_it_is_kept_when_it_could_no_longer_start(self):
        kept = [row for row in self.arguments() if self.quarrel_before(row)]
        self.assertTrue([row for row in kept if row["subject"] not in self.possible(row)])


class TheSameWorld(test_social.Worlds):
    def test_with_and_without_subjects(self):
        """Who argues, when, and what they feel stay as they are. A quarrel may be kept private that
        was not, and nothing private becomes public."""
        rates = dict(default_config().social)
        del rates["subjects"]
        path = self.directory / "without.save"
        create_world(path, seed=test_social.SEED,
                     config=dataclasses.replace(default_config(), social=rates))
        without, store = self.track(open_save(path)), self.world("whole.save")
        advance(without, default_config(), test_social.END)
        for sql in (SCENES, "SELECT * FROM encounter_side ORDER BY 1, 2",
                    "SELECT * FROM feeling ORDER BY 1, 2", "SELECT * FROM meeting_due ORDER BY 1, 2, 3",
                    "SELECT * FROM job ORDER BY 1, 2", "SELECT * FROM event ORDER BY 1"):
            self.assertEqual(*(each.conn.execute(sql).fetchall() for each in (store, without)), sql)
        places = [each.conn.execute("SELECT id, place, inside FROM encounter ORDER BY 1").fetchall()
                  for each in (store, without)]
        moved = [one[0] for one, other in zip(*places) if one != other]
        for number in moved:
            self.assertEqual(places[0][number - 1][1:], (None, None))
        self.assertLess(len(moved), 0.03 * len(places[0]))

    def test_a_private_subject_never_reaches_a_page(self):
        """Two worlds that differ only in what private arguments are about. The second is lived with
        another subject for each of those, wherever the rules leave the choice."""
        store = self.world("whole.save")
        path = store.path
        people = [i for i, in store.conn.execute(
            "SELECT DISTINCT s.npc_id FROM encounter e JOIN encounter_side s ON s.encounter_id = e.id"
            " WHERE e.act = 3 ORDER BY 1 LIMIT 400")]
        store.close()

        def pages(where):
            conn = player.open_read(where)
            view = player.PlayerView(conn)
            found = json.dumps([[view.small_moments(i), view.profile(i)] for i in people])
            conn.close()
            return found

        before = pages(path)
        conn = sqlite3.connect(path)
        conn.execute("DROP TRIGGER encounter_no_update")
        done = conn.execute("UPDATE encounter SET subject = 1 + subject % 6 WHERE place IS NULL"
                            " AND subject IS NOT NULL").rowcount
        conn.commit()
        conn.close()
        self.assertGreater(done, 500)
        self.assertEqual(pages(path), before)

    def test_words_for_an_apology_never_depend_on_a_private_subject(self):
        """The choice itself: of a quarrel nobody saw, whatever it was about, the line is the same."""
        store = self.world("whole.save")
        them = social.Social(store, default_config(), store.sim_time)
        them._read_facts(store.sim_time - YEAR, store.sim_time)
        place, = store.conn.execute("SELECT MIN(id) FROM workplace WHERE sector = 'Business'").fetchone()
        quarrel, one, two = store.conn.execute(
            "SELECT e.id, a.npc_id, b.npc_id FROM encounter e JOIN encounter_side a ON a.encounter_id"
            " = e.id AND a.role = 0 JOIN encounter_side b ON b.encounter_id = e.id AND b.role = 1"
            " JOIN npc x ON x.id = a.npc_id JOIN npc y ON y.id = b.npc_id WHERE e.act = 3 AND e.place"
            " IS NULL AND e.tie = 0 AND max(x.birth_time, y.birth_time) < ? LIMIT 1", (-20 * YEAR,)).fetchone()
        found = collections.defaultdict(set)
        for subject in range(1, 7):
            them.quarrels[quarrel] = (*them._quarrel(quarrel)[:6], subject)
            for which in range(40):
                found[which].add(them._line(store.sim_time, one, two, "apologize", "none",
                                            (place, True), False, quarrel, "turn", one, which, 0))
        self.assertEqual({len(codes) for codes in found.values()}, {1})
        self.assertGreater(len(set().union(*found.values())), 1)


class ADeclinedRace(StoreCase):
    def test_it_is_saved_as_a_race_and_has_plain_wording_for_a_declined_game(self):
        """CONFIRMED: a line that names tag or marbles would be untrue for it."""
        config = changed(acts=default_config().social["acts"] | {"compete": 600, "play": 300},
                         public={tie: 0.9 for tie in default_config().social["public"]})
        path = self.directory / "races.save"
        create_world(path, seed=5, config=config)
        store = self.track(open_save(path))
        advance(store, config, YEAR)
        act, no = lines.ACTS.index("compete"), lines.ANSWERS.index("refused")
        races = store.conn.execute(
            "SELECT id, line FROM encounter WHERE act = ? AND answer = ?", (act, no)).fetchall()
        self.assertGreater(len(races), 5)
        names = lines.of_world(store.conn)
        self.assertEqual({names[line].code for _, line in races if line}, {"plain.play.refused"})
        # A game that was turned down is told in a line of its own.
        declined = {names[line].code for line, in store.conn.execute(
            "SELECT line FROM encounter WHERE act = ? AND answer = ? AND line IS NOT NULL",
            (lines.ACTS.index("play"), no))}
        self.assertTrue(any(code.startswith("CP") for code in declined), declined)
        # What it does to the two of them is what turning down any game does.
        rates = config.social["effects"]
        self.assertEqual(rates["compete"]["refused"], rates["play"]["refused"])


class OtherWorlds(StoreCase):
    def test_a_world_saved_in_the_format_before_goes_on_in_it(self):
        from origin.store import db
        path, rates = self.directory / "ten.save", dict(default_config().social)
        del rates["subjects"]
        with mock.patch.object(db, "MIGRATIONS", db.MIGRATIONS[:9]), \
                mock.patch.object(db, "SCHEMA_VERSION", 10):
            create_world(path, seed=3, config=dataclasses.replace(default_config(), social=rates), preset=14)
        store = self.track(open_save(path))
        advance(store, default_config(), YEAR // 2)
        self.assertEqual(store.conn.execute("PRAGMA user_version").fetchone(), (10,))
        self.assertGreater(store.conn.execute("SELECT COUNT(*) FROM encounter").fetchone()[0], 200)
        npc_id, = store.conn.execute("SELECT MIN(npc_id) FROM encounter_side").fetchone()
        self.assertTrue(developer.small_moments(store.conn, npc_id))

    def test_the_developer_sees_the_subject_and_a_wrong_one_cannot_be_saved(self):
        path = self.directory / "new.save"
        create_world(path, seed=3)
        store = self.track(open_save(path))
        sides = [encounters.Side(1, 1), encounters.Side(2, 1)]
        encounters.save(store, at=0, act="argue", answer="answered", tie="household", sides=sides,
                        subject="chores")
        self.assertEqual(developer.small_moments(store.conn, 1)[0]["subject"], "chores")
        for wrong in (dict(act="help", answer="accepted", subject="a game"),
                      dict(act="argue", answer="answered", subject="money"),
                      dict(act="argue", answer="answered", subject="chores", place=1,
                           line="plain.argue.answered")):
            with self.assertRaises(ValueError):
                encounters.save(store, at=0, tie="household", sides=sides, **wrong)
