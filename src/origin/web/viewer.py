"""What the player chose about how the game looks, and the world they last looked at.

Kept in one file beside the worlds, never in one. Whatever is wrong with it, the game still opens.
"""
import json
import pathlib

CHOICES = {"theme": {"auto": "Same as this computer", "light": "Light", "dark": "Dark"},
           "text": {"normal": "Normal", "large": "Large"}}


class Viewer:
    def __init__(self, folder: pathlib.Path):
        self._file = pathlib.Path(folder) / "settings.json"

    def read(self) -> dict:
        try:
            kept = json.loads(self._file.read_text("utf-8"))
        except (OSError, ValueError):
            kept = {}
        kept = kept if isinstance(kept, dict) else {}
        found = {name: next((value for value in values if value == kept.get(name)), next(iter(values)))
                 for name, values in CHOICES.items()}
        return found | {"last": kept["last"] if isinstance(kept.get("last"), str) else None}

    def change(self, **values) -> None:
        for name, value in values.items():
            if name in CHOICES and value not in CHOICES[name]:
                raise ValueError(name)
        before = self.read()
        if before | values != before:
            self._file.write_text(json.dumps(before | values), "utf-8")
