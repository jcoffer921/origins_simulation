"""Which version of the engine runs: Python, or the same with the Rust part.

Python is complete and is the reference. The Rust part (rust/, built by tools/build_rust.py)
gives the same world faster, and is used whenever it is built and fits. ORIGIN_ENGINE chooses:
"auto", "python", or "rust", which refuses to run without it.

Worlds depend on random draws and timer waits being equal on every computer, so both versions
are checked against known ones before anything moves.
"""
import functools
import hashlib
import importlib
import os
import pathlib

from origin.engine.rng import draw as python_draw
from origin.store.db import RULES_VERSION

_RUST = pathlib.Path(__file__).resolve().parents[3] / "rust"
_BUILD = "py -3.14 tools/build_rust.py"

DRAWS = (  # seed, person, purpose, occurrence, the draw
    (1, 1, "work", 1, "0x1.60567a9409b8dp-1"),
    (2026, 54321, "want", "812:3", "0x1.603ab317796e5p-1"),
    (4611686018427387904, 99, "rank", 0, "0x1.44a1713bde2c2p-1"),
    (7, 1, "timer:chance:1", 9000, "0x1.c523b5ba214e2p-2"),
)
# Seconds, from the age rates in config/prototype-values.json. Waits are whole seconds, so a
# logarithm that differs only in its last bit, as Linux's does from Windows', changes none here.
AVERAGES = (10_368_000, 15_552_000, 20_736_000, 25_228_800, 28_669_091, 31_104_000, 31_536_000)
WAITS = (  # seed, person, timer, occurrence, average, the wait in seconds
    (1, 1, "initiative", 1, 15552000, 9428659),
    (1, 1, "chance", 1, 31536000, 13554535),
    (2026, 99999, "initiative", 40, 10368000, 4848284),
    (2028, 5, "chance", 123, 31536000, 67163092),
)
MANY = "37dabfd7795d80108848f1c75ebb9492"


class EngineError(Exception):
    """The engine cannot run here, or stopped. The message is safe to show."""


def source_mark() -> str | None:
    """A mark of the Rust sources, or None where only the built part was shipped."""
    if not _RUST.is_dir():
        return None
    mark = hashlib.blake2b(digest_size=8)
    for path in sorted([_RUST / "Cargo.toml", _RUST / "Cargo.lock", *_RUST.glob("src/**/*.rs")]):
        mark.update(path.relative_to(_RUST).as_posix().encode() + b"\0"
                    + path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return mark.hexdigest()


def _import():
    return importlib.import_module("origin.engine.origin_rust")


@functools.cache
def part() -> tuple:
    """(the Rust part, "") or (None, why it is not used)."""
    try:
        module = _import()
    except ModuleNotFoundError:
        return None, f"The Rust part is not built ({_BUILD})."
    except ImportError as error:  # another Python, or a computer that blocks unsigned programs
        return None, f"The Rust part could not be loaded: {error}."
    if module.RULES != RULES_VERSION or source_mark() not in (None, module.SOURCE):
        return None, f"The Rust part is out of date. Build it again ({_BUILD})."
    return module, ""


def _wanted() -> str:
    wanted = os.environ.get("ORIGIN_ENGINE") or "auto"
    if wanted not in ("auto", "python", "rust"):
        raise EngineError(f"ORIGIN_ENGINE is {wanted!r}. Use auto, python or rust.")
    return wanted


def chosen() -> str:
    wanted = _wanted()
    if wanted == "rust" and not part()[0]:
        raise EngineError(part()[1])
    return "rust" if wanted != "python" and part()[0] else "python"


def describe() -> str:
    if chosen() == "rust":
        return "Engine: Python with the Rust part (fast)."
    why = "ORIGIN_ENGINE asks for it." if _wanted() == "python" else part()[1]
    return f"Engine: Python only. The same world, but slower. {why}"


def _many(draw, wait) -> str:
    """A mark of 2,000 draws and 2,000 waits, at averages that timers really use."""
    mark = hashlib.blake2b(digest_size=16)
    for n in range(2_000):
        value = draw(n * 7919, n * 104_729 + 1, ("work", "want", "rank")[n % 3], n)
        due = wait(n * 31, n * 1009 + 1, ("initiative", "chance")[n % 2], n + 1,
                   AVERAGES[n % len(AVERAGES)])
        mark.update(f"{value.hex()} {due}\n".encode())
    return mark.hexdigest()


def check(draw, wait, name: str) -> None:
    """Refuses a computer whose draws or waits are not the known ones."""
    if (any(draw(*key).hex() != known for *key, known in DRAWS)
            or any(wait(*key) != known for *key, known in WAITS) or _many(draw, wait) != MANY):
        raise EngineError(
            f"This computer calculates differently: {name}'s random draws or timer waits are not"
            " the known ones. Worlds would go differently here, so Origin does not run.")


@functools.cache
def _checked(version: str) -> None:
    from origin.engine import processes  # it schedules through the scheduler, which asks here

    check(python_draw, processes.wait, "Python")
    if version == "rust":
        check(part()[0].draw, part()[0].wait, "the Rust part")


def start() -> str:
    """Call before anything moves. Says which version runs, or raises EngineError."""
    _checked(chosen())
    return describe()


def forget() -> None:
    """Look again for the Rust part, and check again."""
    part.cache_clear()
    _checked.cache_clear()
