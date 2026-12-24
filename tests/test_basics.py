import ast
import json
import pathlib
import unittest

from origin.config import CONFIG_PATH, load_config
from origin.engine.rng import draw, draw_int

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

    def test_draw_int_in_range(self):
        values = {draw_int(1, 1, "x", i, 5) for i in range(200)}
        self.assertEqual(values, {0, 1, 2, 3, 4})

    def test_prototype_config_is_labelled(self):
        self.assertEqual(json.loads(CONFIG_PATH.read_text(encoding="utf-8"))["status"], "PROTOTYPE")
        self.assertEqual(load_config().review_interval_seconds["background"], 2_592_000)

    def test_no_nondeterministic_imports(self):
        self.assertEqual(files_importing({"random", "secrets", "time"}), [])
