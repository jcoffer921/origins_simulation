"""Portraits: worked out from the seed, the person and their biological parents, never saved."""
import collections
import pathlib
import re
import struct
import zlib

from origin.engine.clock import YEAR
from origin.knowledge import looks, player
from origin.store.db import open_save
from origin.store.people import add_family_edge
from origin.web import portrait
from origin.world.region import create_world
from tests.helpers import StoreCase

SOURCE = pathlib.Path(looks.__file__).resolve().parents[1]


def pixels(png: bytes) -> list[bytes]:
    """The rows of a 64 x 64 picture with transparency."""
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">IIBB", png[16:26]) == (64, 64, 8, 6)
    size, = struct.unpack(">I", png[33:37])
    raw = zlib.decompress(png[41:41 + size])
    return [raw[y * 257 + 1:(y + 1) * 257] for y in range(64)]


class Parts(StoreCase):
    def test_every_part_that_was_asked_for_is_there(self):
        kinds = collections.Counter(name.split()[0] for name in portrait.PARTS)
        self.assertEqual([kinds[kind] for kind in ("face", "eyes", "brows", "beard")],
                         [4, 4, 4, 12])
        self.assertEqual(kinds["hair"], 15 + 1)  # and a baby's
        self.assertEqual(len(portrait.SKIN), 18)
        for (_, _, rows) in portrait.PARTS.values():
            self.assertLessEqual(set("".join(rows)), set("odhlyskutwve."))

    def test_every_choice_has_its_part(self):
        for styles in looks.STYLES.values():
            self.assertFalse([s for s in styles if f"hair {s}" not in portrait.PARTS])
        for kind, choices in (("face", looks.FACES), ("eyes", looks.EYES), ("brows", looks.BROWS)):
            self.assertFalse([c for c in choices if f"{kind} {c}" not in portrait.PARTS])
        self.assertEqual({f"beard {b}" for b in looks.BEARDS},
                         {name for name in portrait.PARTS if name.startswith("beard")})
        worn = {style for styles in looks.STYLES.values() for style in styles}
        self.assertEqual(len(worn), 15)


    def test_brows_are_level_and_never_meet(self):
        """Joined or slanting brows read as a mood."""
        for style in looks.BROWS:
            first, left, rows = portrait.PARTS[f"brows {style}"]
            if style == "none":
                continue
            for row in rows:
                self.assertEqual(row, row[::-1])
            half = [row[:len(row) // 2].strip(".") for row in rows]
            self.assertTrue(all(part == part[::-1] for part in half), style)
            inner = max(left + len(row[:len(row) // 2].rstrip(".")) for row in rows)
            self.assertGreaterEqual(32 - inner - max(-n for n in portrait.BROWS_ASIDE.values()), 2)


class Portraits(StoreCase):
    def setUp(self):
        super().setUp()
        self.path = self.directory / "w.save"
        create_world(self.path, seed=11)

    def open(self):
        conn = player.open_read(self.path)
        self.addCleanup(conn.close)
        return conn

    def families(self, conn):
        found = collections.defaultdict(list)
        for parent, child in conn.execute(
                "SELECT from_id, to_id FROM family_edge WHERE kind = 'biological' ORDER BY 1"):
            found[child].append(parent)
        return found

    def test_the_same_person_always_gets_the_same_face_and_the_world_is_untouched(self):
        before, pictures = self.path.read_bytes(), []
        for order in (1, -1):
            conn = self.open()
            seen = looks.Looks(conn, 11)
            pictures.append({who: portrait.draw(seen.at(who, 0)) for who in range(1, 150)[::order]})
        self.assertEqual(*pictures)
        self.assertGreater(len(set(pictures[0].values())), 140)
        self.assertEqual(self.path.read_bytes(), before)
        rows = pixels(pictures[0][1])
        self.assertEqual(rows[0][3], 0)  # nothing behind the person
        self.assertTrue(any(row[32 * 4 + 3] == 255 for row in rows))

    def test_another_world_gives_the_same_number_another_face(self):
        conn = self.open()
        ones, others = looks.Looks(conn, 11), looks.Looks(conn, 12)
        same = sum(ones.at(who, 0) == others.at(who, 0) for who in range(1, 200))
        self.assertLess(same, 10)

    def test_features_stay_through_a_whole_life(self):
        conn = self.open()
        seen = looks.Looks(conn, 11)
        for who, born in conn.execute("SELECT id, birth_time FROM npc WHERE id < 200").fetchall():
            ages = [seen.at(who, born + age * YEAR + YEAR // 2) for age in (0, 3, 8, 15, 22, 34, 57, 90)]
            for name in ("skin", "face", "eyes", "brows", "color", "cloth"):
                self.assertEqual(len({getattr(look, name) for look in ages}), 1, name)
            self.assertEqual([look.stage for look in ages],
                             ["baby", "toddler", "child", "teen"] + ["adult"] * 4)
            self.assertEqual({look.beard for look in ages[:4]}, {None})
            self.assertEqual(len({look.hair for look in ages[3:]}), 1)
            self.assertEqual([look.grey for look in ages[:6]], [0] * 6)
            self.assertGreaterEqual(ages[-1].grey, 2)

    def test_children_take_after_their_parents_and_brothers_and_sisters_differ(self):
        conn = self.open()
        seen, families = looks.Looks(conn, 11), self.families(conn)
        alike, strangers, apart = collections.Counter(), collections.Counter(), []
        children = [child for child, parents in families.items() if len(parents) == 2]
        self.assertGreater(len(children), 300)
        for child, other in zip(children, children[7:]):
            own = seen.at(child, 0)
            for parents, tally in ((families[child], alike), (families[other], strangers)):
                pair = [seen.at(parent, 0) for parent in parents]
                for name in ("face", "eyes", "brows", "color"):
                    tally[name] += getattr(own, name) in {getattr(look, name) for look in pair}
                depths = [look.skin % 6 for look in pair]
                tally["skin"] += min(depths) - 1 <= own.skin % 6 <= max(depths) + 1
        number = len(children) - 7
        for name in alike:
            self.assertGreater(alike[name] / number, 0.85, name)
            self.assertGreater(alike[name], strangers[name] * 1.1, name)
        brood = collections.defaultdict(list)
        for child in children:
            brood[tuple(families[child])].append(looks.Looks(conn, 11).at(child, 0))
        for siblings in brood.values():
            apart += [one != two for one, two in zip(siblings, siblings[1:])]
        self.assertGreater(sum(apart) / len(apart), 0.95)

    def test_adoption_changes_nobody(self):
        store = self.track(open_save(self.path))
        families = self.families(store.conn)
        child = min(families)
        stranger = next(who for who in range(1, 500) if who not in families[child] and who != child)
        before = looks.Looks(store.conn, 11).at(child, 0)
        with store.transaction():
            add_family_edge(store, stranger, child, "adoptive", 0)
        self.assertEqual(looks.Looks(store.conn, 11).at(child, 0), before)

    def test_nothing_private_or_earned_reaches_a_face(self):
        """Traits, feelings, beliefs, aims, means, health, work and home: none is even read."""
        conn = self.open()
        read = set()
        conn.set_authorizer(lambda action, table, *_: read.add(table) or 0 if action == 20 else 0)
        seen = looks.Looks(conn, 11)
        for who in range(1, 300):
            seen.at(who, 0)
        conn.set_authorizer(None)
        self.assertEqual(read, {"npc", "family_edge"})

    def test_the_simulation_never_looks_at_anyone(self):
        for folder in ("engine", "world", "store", "bench"):
            for file in (SOURCE / folder).glob("*.py"):
                self.assertIsNone(re.search(r"\blooks\b.*import|import.*\b(looks|portrait)\b",
                                            file.read_text("utf-8")), file.name)

    def test_the_dead_keep_the_age_they_reached(self):
        store = self.track(open_save(self.path))
        born, = store.conn.execute("SELECT birth_time FROM npc WHERE id = 5").fetchone()
        with store.transaction():
            store.conn.execute("UPDATE npc SET death_time = ? WHERE id = 5", (born + 30 * YEAR,))
        seen = looks.Looks(store.conn, 11)
        self.assertEqual(seen.at(5, born + 90 * YEAR), seen.at(5, born + 30 * YEAR))
