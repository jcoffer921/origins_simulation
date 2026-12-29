"""The player's own small files beside a save: written whole or not at all, and never written over
when they hold something that could not be read."""
import os
import pathlib
import shutil


def write(file: pathlib.Path, text: str, *, aside: bool) -> None:
    """The whole file or nothing. With `aside`, what is there now is kept under another name.
    OSError if that is not possible."""
    temporary = file.with_name(file.name + ".tmp")
    try:
        with open(temporary, "w", encoding="utf-8") as opened:
            opened.write(text)
            opened.flush()
            os.fsync(opened.fileno())
        if aside:
            shutil.copyfile(file, _unused(file))
        os.replace(temporary, file)
    finally:
        temporary.unlink(missing_ok=True)


def _unused(file: pathlib.Path) -> pathlib.Path:
    number = 1
    while (kept := file.with_suffix(f".kept-{number}.json")).exists():
        number += 1
    return kept
