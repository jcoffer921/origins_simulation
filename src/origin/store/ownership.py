"""One owner at a time for each save, from the start of an operation to its end.

SQLite's own lock is dropped at every commit, and a long run commits many times. This one
is a lock the operating system holds on a file beside the save. It goes when its process
ends, however that happens, so a killed run never leaves a world locked. The file itself
means nothing and is left in place: deleting it could let two owners hold different files.
"""
import contextlib
import os
import pathlib
import threading

try:
    import msvcrt
except ImportError:
    import fcntl

    def _lock(file: int) -> None:
        fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def _unlock(file: int) -> None:
        fcntl.flock(file, fcntl.LOCK_UN)
else:
    def _lock(file: int) -> None:
        os.lseek(file, 0, os.SEEK_SET)
        msvcrt.locking(file, msvcrt.LK_NBLCK, 1)

    def _unlock(file: int) -> None:
        os.lseek(file, 0, os.SEEK_SET)
        msvcrt.locking(file, msvcrt.LK_UNLCK, 1)

SUFFIX = ".lock"
# Long enough to outlast someone's look at the lock or one short command, no more.
PATIENCE, GLANCE = 100, 10  # attempts
_BETWEEN = 0.005  # seconds


class Ownership:
    def __init__(self, save: pathlib.Path):
        self._path = save.with_name(save.name + SUFFIX)
        self._file: int | None = None
        self._depth = 0

    def _take(self, attempts: int) -> bool:
        if self._file is None:
            self._file = os.open(self._path, os.O_RDWR | os.O_CREAT)
        for _ in range(attempts):
            try:
                _lock(self._file)
                return True
            except OSError:
                threading.Event().wait(_BETWEEN)
        return False

    @contextlib.contextmanager
    def held(self, refusal: Exception):
        """Raises `refusal` if someone else owns the save. Nests within one owner."""
        if not self._depth and not self._take(PATIENCE):
            raise refusal
        self._depth += 1
        try:
            yield
        finally:
            self._depth -= 1
            if not self._depth:
                _unlock(self._file)

    def elsewhere(self) -> bool:
        """Whether someone else owns the save now."""
        if self._depth or not self._path.exists():
            return False
        if not self._take(GLANCE):
            return True
        _unlock(self._file)
        return False

    def close(self) -> None:
        if self._file is not None:
            os.close(self._file)
            self._file = None
