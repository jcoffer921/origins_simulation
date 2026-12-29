"""Standing up for a brother or sister (C-08), in a world where it happens often. How it goes in an
ordinary world is in test_social.py."""
import dataclasses

from origin.config import Config, default_config
from origin.engine import calendar
from origin.engine.clock import DAY
from origin.knowledge import player
from origin.store import encounters
from origin.world import lines
from tests import test_social


def often() -> Config:
    """The same rules in a world where pupils are mostly outside their school, and a brother or
    sister is always there."""
    config = default_config()
    return dataclasses.replace(config, social=config.social | {
        "sibling": config.social["sibling"] | {"there": 1.0},
        "public": config.social["public"] | {"schoolmates": 0.9}, "at_school": 1.0})


class ABrotherOrSister(test_social.WhatHappens):
    """C-08, in a world where they are always there, so that it happens often enough to look at."""

    config = often()

    def quarrel(self, row):
        return self.by_id[row["follows"]]

    def test_three_sides_and_never_without_a_real_quarrel_or_refusal(self):
        found, reasons = [row for row in self.rows if row["act"] == "protect"], set()
        self.assertGreater(len(found), 8)
        for row in found:
            quarrel, (first, child, third) = self.quarrel(row), row["people"]
            self.assertEqual({child, third}, set(quarrel["people"]))
            self.assertTrue(quarrel["act"] == "argue" or (
                quarrel["act"], quarrel["answer"]) == ("join", "refused"))
            self.assertEqual((quarrel["at"], quarrel["place"], quarrel["inside"]),
                             (row["at"], row["place"], 0))
            self.assertEqual(self.find("SELECT sector FROM workplace WHERE id = ?",
                                       (row["place"],)).fetchone(), ("Education",))
            for npc_id in row["people"]:
                self.assertTrue(self.pupil(npc_id, row["at"]))
            self.assertTrue(self.siblings(first, child))
            self.assertFalse(self.siblings(first, third) or self.siblings(child, third))
            self.assertEqual(self.people[first][2], self.people[child][2])
            line = self.names[row["line"]]
            self.assertEqual((line.act, line.answer), ("protect", "none"))
            states = [encounters.why(side[2])[1] for side in self.sides[row["id"]]]
            glad = states[1] == encounters.GLAD
            self.assertEqual(states[0], encounters.WELCOME if glad else encounters.MISREAD)
            self.assertIn(states[1], (encounters.GLAD, encounters.ALONE))
            self.assertIn(states[2], (encounters.BACKED_DOWN, encounters.ANSWERED_BACK))
            reasons.add((quarrel["act"], glad))
        self.assertGreater(len(reasons), 1)
        numbers = [row["follows"] for row in found]
        self.assertEqual(len(numbers), len(set(numbers)))  # one of them at most

    def test_the_elder_is_asked_first(self):
        for row in self.rows:
            if row["act"] != "protect":
                continue
            first, child, third = row["people"]
            for elder, *_ in self.find(
                    "SELECT id FROM npc WHERE birth_time < ? AND household_id = ? AND id != ?",
                    (self.people[first][0], self.people[first][2], child)):
                if self.pupil(elder, row["at"]) and self.siblings(elder, child):
                    # They were there, so they chose to stand back.
                    self.assertFalse(self.find(
                        "SELECT 1 FROM encounter e JOIN encounter_side s ON s.encounter_id = e.id"
                        " WHERE e.follows = ? AND s.npc_id = ? AND s.role = 0",
                        (row["follows"], elder)).fetchone())

    def test_some_ask_in_private_the_same_day_and_some_stand_back(self):
        asked = [row for row in self.rows if row["act"] == "help" and row["follows"]]
        self.assertGreater(len(asked), 5)
        for row in asked:
            quarrel, (first, child) = self.quarrel(row), row["people"]
            self.assertIsNone(row["place"])
            self.assertTrue(0 < row["at"] - quarrel["at"] <= DAY)
            self.assertIn(child, quarrel["people"])
            self.assertNotIn(first, quarrel["people"])
            self.assertTrue(self.siblings(first, child))
        could = self.could()
        self.assertGreater(could, len(asked) + sum(row["act"] == "protect" for row in self.rows))

    def could(self):
        """Quarrels and refusals outside a school at which a brother or sister might be."""
        number = 0
        for row in self.rows:
            if row["place"] is None or row["inside"] or not (
                    row["act"] == "argue" or (row["act"], row["answer"]) == ("join", "refused")):
                continue
            sector, = self.find("SELECT sector FROM workplace WHERE id = ?", (row["place"],)).fetchone()
            one, two = row["people"]
            if sector != "Education" or not all(self.pupil(i, row["at"]) for i in (one, two)) or (
                    self.siblings(one, two)):
                continue
            number += any(
                i not in (one, two) and self.pupil(i, row["at"]) and self.siblings(i, child)
                and self.people[i][2] == self.people[child][2]
                and self.age(i, row["at"]) >= 6
                for child in (one, two) for i, in self.find(
                    "SELECT id FROM npc WHERE household_id = ?", (self.people[child][2],)))
        return number

    def test_only_the_two_siblings_pages_show_it(self):
        row = next(row for row in self.rows if row["act"] == "protect")
        conn = player.open_read(self.store.path)
        self.addCleanup(conn.close)
        view, seen, line = player.PlayerView(conn), [], self.names[row["line"]]
        name, = self.find("SELECT name FROM workplace WHERE id = ?", (row["place"],)).fetchone()
        first, child = (view._person(npc_id) for npc_id in row["people"][:2])
        for npc_id in row["people"]:
            texts = ["".join(p if isinstance(p, str) else p["name"] for p in item["pieces"])
                     for item in view.small_moments(npc_id)
                     if item["date"] == calendar.to_date(row["at"]).isoformat()]
            pieces, _ = lines.fill(line.text, first, child, f"outside {name}", npc_id)
            told = "".join(p if isinstance(p, str) else p[1] for p in pieces)
            seen.append((texts.count(told), len(texts)))
        self.assertEqual(seen, [(1, 1), (1, 2), (0, 1)])


class OneWorldWithSiblings(test_social.OneWorld):
    """Every way of computing a world, where C-08 and asking in private happen often."""

    config = often()
