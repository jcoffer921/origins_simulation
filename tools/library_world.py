"""A copy of a saved world for tools/library_phaser.py, in a folder of its own, so the player's save and the answers beside
it are never touched. Who visits and what they say is the game's own (origin.web.library)."""
import contextlib
import pathlib
import secrets
import shutil
import tempfile

from origin.engine.commands import Saves
from origin.knowledge.player import PlayerView, open_read
from origin.web import library


class World:
    def __init__(self, save: pathlib.Path):
        self._temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        folder, self.name, self.token = pathlib.Path(self._temp.name), save.stem, secrets.token_hex(16)
        for file in (save, save.with_name(save.name + "-wal"), save.with_suffix(".asked.json")):
            if file.exists():
                shutil.copyfile(file, folder / file.name)
        self.saves = Saves(folder)
        with self._view() as view:
            self.lot = library.world(view)

    @contextlib.contextmanager
    def _view(self):
        with contextlib.closing(open_read(self.saves.path(self.name))) as conn:
            yield PlayerView(conn)

    def close(self) -> None:
        self._temp.cleanup()

    def talk(self, number: int) -> dict:
        """Everything in the panel. asking.NotThere if nobody has this number."""
        with self._view() as view:
            return library.talk(view, number, self.saves.asked(self.name))

    def ask(self, given: dict) -> dict:
        """One question. CommandError or asking.NotThere if it cannot be put."""
        who = int(given["who"])
        self.saves.ask(self.name, int(given["person"]), given["moment"], who, given["question"], int(given["year"]))
        return self.talk(who)
