"""Does this write-ahead log continue this save?

SQLite replays whatever log lies beside a save, page by page, without asking whose it is.
A copy made by hand has the same identity as its original, so a log from one would join the
other and quietly mix two histories. Every commit therefore writes a random mark into
save_identity and names the mark before it. A log fits only if the save, read without it,
stands at one of the log's own commits or exactly where the log began.

The marks are read from the files themselves: asking SQLite would show the two combined.
"""
import pathlib
import re
import struct
import threading

_HEADER, _FRAME = 32, 24
_MAGIC = (0x377F0682, 0x377F0683)
_MARKS = re.compile(rb"[0-9a-f]{64}")
_TRIES, _SURE, _BETWEEN = 60, 5, 0.005


def _marks(page: bytes) -> tuple[bytes, bytes] | None:
    """(previous, mark) from the one row of save_identity: the last 64 bytes of its cell."""
    if len(page) < 12 or page[0] != 0x0D or page[3:5] != b"\x00\x01":  # a leaf with one row
        return None
    cell = int.from_bytes(page[8:10], "big")
    size = page[cell]
    if size >= 0x80 or page[cell + 1] >= 0x80:  # both numbers are one byte in our row
        return None
    text = page[cell + 2:cell + 2 + size][-64:]
    return (text[:32], text[32:]) if _MARKS.fullmatch(text) else None


def _saved(path: pathlib.Path, root: int) -> tuple[bytes, bytes] | None:
    with open(path, "rb") as file:
        size = int.from_bytes(file.read(18)[16:18], "big")
        size = 65536 if size == 1 else size
        file.seek((root - 1) * size)
        return _marks(file.read(size))


def _logged(log: pathlib.Path, root: int) -> tuple[bytes, bool, set[bytes]]:
    """(header, whether anything was committed, every mark the save could stand at)."""
    known: set[bytes] = set()
    committed, waiting = False, None
    with open(log, "rb") as file:
        header = file.read(_HEADER)
        if len(header) < _HEADER or struct.unpack(">I", header[:4])[0] not in _MAGIC:
            return header, False, known  # SQLite ignores such a log too
        size = int.from_bytes(header[8:12], "big")
        while len(frame := file.read(_FRAME)) == _FRAME and frame[8:16] == header[16:24]:
            number, finished = struct.unpack(">II", frame[:8])
            if number == root:
                waiting = _marks(file.read(size))
            else:
                file.seek(size, 1)
            if finished:
                committed = True
                if waiting:
                    if not known:
                        known.add(waiting[0])
                    known.add(waiting[1])
                waiting = None
    return header, committed, known


def continues(path: pathlib.Path, log: pathlib.Path, root: int) -> bool:
    """`root` is the page save_identity lives on. Someone may be writing meanwhile, so a
    misfit counts only once several looks agree, with neither file moving on meanwhile."""
    misfits = 0
    for _ in range(_TRIES):
        try:
            before = _saved(path, root)
            header, committed, known = _logged(log, root)
            after, again = _saved(path, root), _header(log)
        except FileNotFoundError:
            return True  # its owner closed it, which folds the log in
        if not committed or (before is not None and before[1] in known):
            return True
        misfits = misfits + 1 if before == after and header == again else 0
        if misfits == _SURE:
            break
        threading.Event().wait(_BETWEEN)
    return False


def _header(log: pathlib.Path) -> bytes:
    with open(log, "rb") as file:
        return file.read(_HEADER)
