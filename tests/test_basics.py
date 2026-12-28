import ast
import json
import pathlib
import unittest

from origin.config import CONFIG_PATH, load_config
from origin.engine.rng import UNIT, draw, draw_int, draw_many, draw_raw

SRC = pathlib.Path(__file__).resolve().parents[1] / "src" / "origin"


def files_importing(names):
    hits = []
    for package in ("engine", "store", "world"):
        for path in (SRC / package).glob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Import):
                    found = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    found = [node.module or ""]
                else:
                    continue
                hits += [path.name for name in found if name.split(".")[0] in names]
    return hits


class Basics(unittest.TestCase):
    def test_draw_is_pinned(self):
        self.assertEqual(draw(42, 7, "trait", 0), 0.6716854883736022)

    def test_draw_varies_by_every_key(self):
        base = draw(42, 7, "trait", 0)
        for other in (draw(43, 7, "trait", 0), draw(42, 8, "trait", 0),
                      draw(42, 7, "need", 0), draw(42, 7, "trait", 1)):
            self.assertNotEqual(base, other)

    def test_draw_many_is_keyed_and_in_range(self):
        values = draw_many(42, 7, "review", 3, 8)
        self.assertEqual(values, draw_many(42, 7, "review", 3, 8))
        self.assertNotEqual(values, draw_many(42, 7, "review", 4, 8))
        self.assertEqual(len(set(values)), 8)
        self.assertTrue(all(0 <= value < 1 for value in values))

    def test_the_numbers_behind_several_draws(self):
        for count in range(1, 9):
            numbers = draw_raw(42, 7, "review", 3, count)
            self.assertEqual([(number >> 11) * UNIT for number in numbers],
                             draw_many(42, 7, "review", 3, count))
        self.assertEqual(draw_many(42, 7, "trait", 0, 1), [draw(42, 7, "trait", 0)])
        self.assertEqual(draw_many(42, 7, "review", 3, 8)[0].hex(), "0x1.e8b99ea155840p-2")

    def test_draw_many_refuses_more_than_eight(self):
        for count in (0, 9):
            with self.assertRaises(ValueError):
                draw_many(1, 1, "review", 0, count)

    def test_draw_int_in_range(self):
        values = {draw_int(1, 1, "x", i, 5) for i in range(200)}
        self.assertEqual(values, {0, 1, 2, 3, 4})

    def test_prototype_config_is_labelled(self):
        self.assertEqual(json.loads(CONFIG_PATH.read_text(encoding="utf-8"))["status"], "PROTOTYPE")
        self.assertEqual(load_config().review_interval_seconds["background"], 7_776_000)

    def test_no_nondeterministic_imports(self):
        self.assertEqual(files_importing({"random", "secrets", "time"}), [])
