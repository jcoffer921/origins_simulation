"""The heads drawn for the walking figure (tools/walking_heads.py)."""
import importlib.util
import pathlib
import unittest

from origin.knowledge import looks

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("walking_heads", ROOT / "tools" / "walking_heads.py")
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TheHeads(unittest.TestCase):
    def test_every_hairstyle_and_face_of_the_portraits_is_there(self):
        worn = {style for styles in looks.STYLES.values() for style in styles}
        self.assertEqual(set(tool.STYLES), worn)
        self.assertEqual(set(tool.FACES), set(looks.FACES))
        self.assertEqual(set(tool.HAIR_COLORS), {*looks.COLORS, "gray", "white"})

    def test_the_first_head_is_jays_dot_for_dot(self):
        for view in tool.VIEWS:
            self.assertEqual(tool.drawn("low fade", view), tool.read(tool.JAYS[view]), view)

    def test_nothing_is_cut_off_and_no_two_look_the_same(self):
        for view in tool.VIEWS:
            seen = set()
            for style in tool.STYLES:
                dots = tool.drawn(style, view)
                for x, y in dots:
                    self.assertTrue(0 <= x + tool.LEFT < tool.WIDE and 0 <= y + tool.ABOVE < tool.HIGH, (style, view, x, y))
                seen.add(frozenset(dots.items()))
            self.assertEqual(len(seen), len(tool.STYLES))

    def test_the_sheets(self):
        made, again = tool.sheets(), tool.sheets()
        self.assertEqual(made, again)
        self.assertEqual({name: (len(sheet[0]), len(sheet)) for name, sheet in made.items()},
                         {"heads": (320, 192), "hair": (1200, 192), "hair-worn": (1200, 192), "skin-tones": (480, 192), "hair-colors": (560, 64)})


if __name__ == "__main__":
    unittest.main()
