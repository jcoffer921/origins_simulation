"""Removing every private record from a world changes nothing that a player can read.

From the privacy audit of 2026-12-27, kept as a permanent test. Anything a player page starts to
read must be public, or this fails. When something new and private is saved, add it here.
"""
import json
import sqlite3
from unittest import mock

from origin.config import default_config
from origin.engine.clock import YEAR
from origin.engine.scheduler import advance
from origin.knowledge import player
from origin.store import encounters
from origin.store.db import open_save
from origin.store.encounters import Side
from origin.world import lines
from origin.world.region import create_world
from tests.helpers import StoreCase

YEARS = 4
# Whole tables that no player page may read.
PRIVATE = ("search", "application", "refusal", "refusal_mark", "exposure", "training_refusal",
           "applicant", "aspiration", "belief", "psychology", "needs", "trait", "proficiency",
           "household_means", "worker", "queue", "process", "course", "workplace_level",
           "workplace_need", "people_served", "relationship", "catastrophe", "pregnancy",
           "restoration_hold", "applied_command", "recent_change", "world_revision", "term",
           "known", "save_identity", "feeling", "meeting_due")
# What remains in a public row but is nobody's business: how a job was left, how a round ended,
# that a post was cut, and why anyone chose what they did.
HIDDEN = (
    "UPDATE job SET why = 3 WHERE why = 1",
    "UPDATE vacancy SET state = 3, ended_at = closes_at, holder_id = NULL, starts_at = NULL,"
    " cause_event_id = NULL",
    "UPDATE post SET holder_id = NULL, cut_at = NULL, cut_why = NULL, cut_event = NULL WHERE"
    " cut_event IS NULL OR cut_event NOT IN (SELECT id FROM event WHERE kind = 'closure')",
    "UPDATE event SET payload = '{}' WHERE kind NOT IN ('closure', 'workplace_opened')",
    "UPDATE event SET cause_event_id = NULL WHERE cause_event_id NOT IN (SELECT id FROM event)",
    # Of a small moment only the date, the place, the line and the two people are public.
    "UPDATE encounter SET follows = NULL, mishap = 0, tie = 0, act = 0, answer = 0",
    "UPDATE encounter_side SET why = 0, trust = 0, affection = 0, resentment = 0",
    "UPDATE moment_line SET code = number, line = json_object('text', json_extract(line, '$.text'))",
)


def stripped(source, dest) -> dict:
    """A copy with no private record. Returns how many private events there were, by kind."""
    known = player.RULES | player.SMALL_MOMENTS
    marks = ", ".join("?" * len(known))
    before, conn = sqlite3.connect(source), sqlite3.connect(dest)
    before.backup(conn)
    before.close()
    conn.execute("PRAGMA foreign_keys = OFF")
    for name, in conn.execute("SELECT name FROM sqlite_master WHERE type = 'trigger'").fetchall():
        conn.execute(f'DROP TRIGGER "{name}"')
    found = dict(conn.execute(f"SELECT kind, COUNT(*) FROM event WHERE kind NOT IN ({marks})"
                              " GROUP BY kind", list(known)))
    conn.execute("DELETE FROM event_participant WHERE event_id IN"
                 f" (SELECT id FROM event WHERE kind NOT IN ({marks}))", list(known))
    conn.execute(f"DELETE FROM event WHERE kind NOT IN ({marks})", list(known))
    for table in PRIVATE:
        conn.execute(f"DELETE FROM {table}")
    for change in HIDDEN:
        conn.execute(change)
    conn.commit()
    conn.close()
    return found


class PrivateRecords(StoreCase):
    def answers(self, path, at=None, people=None) -> dict:
        """Every answer the player's pages can ask for on one date."""
        conn = player.open_read(path)
        self.addCleanup(conn.close)
        view = player.PlayerView(conn, at)
        found = {"overview": view.overview(), "notices": view.notices(limit=10**5),
                 "news": view.recent(300), "advance": view.last_advance(),
                 "people": view.people(limit=10**5), "towns": view.settlements()}
        ids = people or [row[0] for row in conn.execute("SELECT id FROM npc")]
        found["marks"] = view.since_last_advance(ids[:200])
        for i in ids:
            found[i] = view.profile(i), view.timeline(i), view.small_moments(i)
        return {name: json.dumps(answer) for name, answer in found.items()}

    @staticmethod
    def moments(store):
        """Prepared small moments, public and private in turn, until people can act themselves."""
        kept = lines.read()
        encounters.begin(store, kept)
        place, = store.conn.execute("SELECT id FROM workplace WHERE sector = 'Business'").fetchone()
        people = [row[0] for row in store.conn.execute("SELECT id FROM npc ORDER BY id LIMIT 40")]
        first = None
        for number, (one, two) in enumerate(zip(people, people[1:])):
            line = ("FA03", "FX03", None)[number % 3]
            act, answer = (("argue", "answered"), ("apologize", "none"), ("help", "refused"))[number % 3]
            first = encounters.save(
                store, at=number * YEAR // 40, act=act, answer=answer, tie="neighbors", line=line,
                sides=[Side(one, number, 3, 4, 5), Side(two, 7, -6, 0, 1)], place=line and place,
                follows=first, mishap=act == "apologize")

    def test_without_its_private_records_a_world_reads_exactly_the_same(self):
        whole, bare = self.directory / "whole.save", self.directory / "bare.save"
        create_world(whole, seed=11)
        store = open_save(whole)
        self.moments(store)
        advance(store, default_config(), YEARS * YEAR)
        store.close()
        removed = stripped(whole, bare)
        for kind in ("promotion_declined", "post_cut", "level_change"):
            self.assertGreater(removed.get(kind, 0), 0, kind)
        for at in (None, 2 * YEAR):
            one, other = self.answers(whole, at), self.answers(bare, at)
            self.assertGreater(len(one), 1900)
            self.assertIn("I carried the last two", "".join(one.values()))
            self.assertEqual([name for name in one if one[name] != other[name]], [])
        # And it would notice: the same comparison, with one private kind let through.
        conn = sqlite3.connect(whole)
        who, = conn.execute("SELECT p.npc_id FROM event e JOIN event_participant p ON p.event_id ="
                            " e.id WHERE e.kind = 'promotion_declined' LIMIT 1").fetchone()
        conn.close()
        with mock.patch.dict(player.RULES, {"promotion_declined": None}), \
                mock.patch.dict(player.ROLES, {"promotion_declined": {"subject": "subject"}}):
            self.assertNotEqual(self.answers(whole, people=[who])[who],
                                self.answers(bare, people=[who])[who])

    def test_every_table_is_either_public_or_removed(self):
        """A new table has to be put on one side or the other."""
        public = {"world", "world_policy", "npc", "person_name", "region", "household", "family_edge",
                  "event", "event_participant", "event_link", "event_meta", "disclosure",
                  "disclosure_order", "command_record", "education", "job", "retirement",
                  "workplace", "post", "vacancy", "social_life", "moment_line", "encounter",
                  "encounter_side", "last_encounter"}
        create_world(self.directory / "w.save", seed=11)
        store = self.track(open_save(self.directory / "w.save"))
        tables = {row[0] for row in store.conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")}
        self.assertEqual(tables - public - set(PRIVATE), set())
