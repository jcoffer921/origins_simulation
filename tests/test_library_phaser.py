"""The library on Phaser (tools/library_phaser.py). It must do all that the hand-made page does, so it runs the same tests."""
import base64
import hashlib
import http.client
import pathlib
import unittest

from tests import test_library_room as first

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "src" / "origin" / "web" / "assets" / "library"
tool = first.module("library_phaser")


class TheFiles(unittest.TestCase):
    def setUp(self):
        serving = first.served(tool)
        self.addCleanup(serving.server_close)
        self.addCleanup(serving.shutdown)
        self.port = serving.server_address[1]

    ask = first.TheTrial.ask

    def test_only_its_own_files_are_served(self):
        self.assertIn("EXAMPLE", self.ask("/")[1].decode())
        for path in tool.Handler.files:
            self.assertEqual(self.ask(path)[0], 200, path)
        for path in ("/room.js", "/library", "/library/library.toml", "/../library_phaser.py"):
            self.assertEqual(self.ask(path)[0], 404, path)
        self.assertEqual(self.ask("/", Host="example.com")[0], 403)
        self.assertEqual(self.ask("/", how="POST")[0], 501)

    def test_phaser_is_the_published_file_with_its_license(self):
        """Version 4.3.0, as npm and jsDelivr publish it."""
        self.assertEqual(base64.b64encode(hashlib.sha256((HERE / "phaser.min.js").read_bytes()).digest()).decode(), "awJY2+PKrieBNOQ7CNaYIKlyOrGugsSsNl2bg5rTExw=")
        self.assertIn("MIT License", (HERE / "phaser-LICENSE.md").read_text("utf-8"))

    def test_it_stands_apart_and_works_offline(self):
        for file in (ROOT / "tools" / "library_phaser.py", ROOT / "tools" / "library_world.py", *HERE.glob("[!p]*.js")):
            text = file.read_text("utf-8")
            self.assertNotRegex(text, r"case\.toml|SOLUTION|_case|pottery", file)
            self.assertNotRegex(text.replace("http://127.0.0.1", "").replace("http://localhost", ""), r"https?://", file)


class OnPhaser(first.InTheBrowser):
    tool = tool

    def test_it_really_runs_on_phaser(self):
        self.assertEqual(self.page.js("[Phaser.VERSION, trial.game.renderer.type === Phaser.WEBGL]"), ["4.3.0", True])

    def test_nothing_is_fetched_from_elsewhere(self):
        asked = [e["params"]["request"]["url"] for e in self.page.tools.events if e.get("method") == "Network.requestWillBeSent"]
        self.assertTrue(asked)
        self.assertEqual([url for url in asked if not url.startswith((f"http://127.0.0.1:{self.serving.server_address[1]}/", "blob:", "data:"))], [])


if __name__ == "__main__":
    unittest.main()
