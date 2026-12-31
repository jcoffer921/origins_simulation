"""The still picture of real residents in the library (tools/library_residents.py)."""
import csv
import dataclasses
import hashlib
import importlib.util
import pathlib
import tempfile
import unittest

from origin.knowledge import looks
from origin.knowledge.player import PlayerView, open_read
from origin.engine.commands import Saves

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("library_residents", ROOT / "tools" / "library_residents.py")
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


def files(folder):
    return {f.name: (hashlib.sha256(f.read_bytes()).hexdigest(), f.stat().st_mtime_ns) for f in folder.iterdir()}


def look(**changes):
    return dataclasses.asdict(looks.Look(skin=9, face="oval", eyes="classic", brows="fine", color="brown", hair="low fade",
                                         beard=None, grey=0, top="hoodie", cloth=5, stage="adult")) | changes


class WhoVisits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(cls.temp.cleanup)
        cls.folder = pathlib.Path(cls.temp.name)
        cls.save = make(cls.folder)

    def test_the_world_is_only_read_and_the_lot_is_steady(self):
        before = files(self.folder)
        first, again = tool.visitors(self.save, 12), tool.visitors(self.save, 12)
        self.assertEqual(first, again)
        self.assertEqual(files(self.folder), before)
        self.assertEqual(tool.visitors(self.save, 4)["people"], first["people"][:4])

    def test_the_same_world_made_again_has_the_same_visitors(self):
        """Public numbers belong to one save, so the lot must not go by them."""
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            again = make(pathlib.Path(temp))
            told = [[(one["name"], one["age"], one["trousers"]) for one in tool.visitors(save, 12)["people"]] for save in (self.save, again)]
        self.assertEqual(*told)

    def test_they_are_different_adults_of_the_town_with_what_their_page_shows(self):
        found = tool.visitors(self.save, 12)["people"]
        self.assertEqual(len({one["id"] for one in found}), 12)
        conn = open_read(self.save)
        self.addCleanup(conn.close)
        view = PlayerView(conn)
        for one in found:
            page = view.profile(view.numbers.whose(one["id"]))
            self.assertGreaterEqual(page["age"], 18)
            self.assertEqual(page["settlement"], tool.TOWN)
            self.assertEqual({key: one[key] for key in ("name", "age", "look")}, {key: page[key] for key in ("name", "age", "look")})
            self.assertIn(one["does"], (page["job"], page["school"]))


class HowTheyLook(unittest.TestCase):
    def test_every_hairstyle_beard_and_color_of_a_portrait_has_a_place(self):
        for styles in looks.STYLES.values():
            for hair in styles:
                put = tool.outfit(look(hair=hair), 0.5)
                self.assertEqual(put["own"], hair in ("waves", "bob", "high pony"), hair)
                self.assertIn(put["hair"], range(15))
        self.assertEqual(set(tool.BEARDS), set(looks.BEARDS))
        self.assertEqual(tool.outfit(look(), 0.5)["beard"], 0)
        self.assertEqual(tool.outfit(look(beard="chin strap"), 0.5)["beard"], tool.outfit(look(beard="light stubble"), 0.5)["beard"])
        self.assertTrue(all(tool.outfit(look(beard=beard), 0.5)["beard"] in (1, 2, 3, 4) for beard in looks.BEARDS))

    def test_the_skin_is_the_preset_of_the_first_set(self):
        rows = list(csv.reader((tool.SKIN_COLORS).read_text("utf-8").splitlines()))
        self.assertEqual(len(rows), 19)
        for skin in range(18):
            colors = tool.outfit(look(skin=skin), 0.5)["colors"]
            self.assertEqual({key: colors[key] for key in rows[0][1:]}, dict(zip(rows[0][1:], rows[skin + 1][1:])))

    def test_gray_hair_follows_the_portrait(self):
        shades = [tool.outfit(look(grey=grey), 0.5) for grey in range(4)]
        self.assertEqual(shades[0]["colors"], shades[1]["colors"])
        self.assertTrue(shades[1]["temples"] and not shades[0]["temples"] and not shades[2]["temples"])
        self.assertEqual(len({s["colors"]["322035"] for s in shades}), 3)
        natural, temples, gray, white = (s["stubble"] for s in shades)  # above and below the mouth
        self.assertEqual((natural, temples[0]), ([None, None], None))
        self.assertEqual(gray, [temples[1]] * 2)
        self.assertTrue(white[0] == white[1] != gray[0])


class ThePicture(unittest.TestCase):
    def test_everyone_is_drawn_like_the_player(self):
        """One routine for all: undressed of every choice, it gives the player's own dots."""
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            folder = pathlib.Path(temp)
            save, out = make(folder), folder / "pictures"
            seen = tool.pictures(save, out)
            if seen is None:
                self.skipTest("needs Edge or Chrome")
            self.assertEqual(seen["player differs"], 0)
            self.assertEqual(seen["closed places"], [])
            self.assertEqual(seen["left over"], 0)  # none of the original skin, hair or jacket on anybody else
            self.assertEqual(sorted(f.name for f in out.iterdir()), ["library.png", "twelve.png"])


def make(folder):
    Saves(folder).new_world("test", seed=5)
    return next(folder.glob("test*.save"))


if __name__ == "__main__":
    unittest.main()
