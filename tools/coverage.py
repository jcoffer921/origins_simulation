"""Line coverage of src/origin while the tests run, using only the standard library.

Usage: py -3.14 tools/coverage.py
"""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "origin"
TOOL = sys.monitoring.COVERAGE_ID


def executable_lines(path: pathlib.Path) -> set[int]:
    pending, lines = [compile(path.read_text(encoding="utf-8"), str(path), "exec")], set()
    while pending:
        code = pending.pop()
        lines.update(line for _, _, line in code.co_lines() if line)
        pending.extend(c for c in code.co_consts if hasattr(c, "co_lines"))
    return lines


def main() -> int:
    seen: dict[str, set[int]] = {}

    def line(code, number):
        seen.setdefault(code.co_filename, set()).add(number)
        return sys.monitoring.DISABLE

    sys.monitoring.use_tool_id(TOOL, "coverage")
    sys.monitoring.register_callback(TOOL, sys.monitoring.events.LINE, line)
    sys.monitoring.set_events(TOOL, sys.monitoring.events.LINE)
    sys.path.insert(0, str(ROOT))
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT))
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    sys.monitoring.set_events(TOOL, 0)

    hit_by_path = {pathlib.Path(name).resolve(): lines for name, lines in seen.items()}
    total_hit = total = 0
    print(f"{'file':34} {'lines':>5} {'covered':>8}  missed")
    for path in sorted(SOURCE.rglob("*.py")):
        lines = executable_lines(path)
        if not lines:
            continue
        hit = lines & hit_by_path.get(path.resolve(), set())
        total, total_hit = total + len(lines), total_hit + len(hit)
        missed = ", ".join(map(str, sorted(lines - hit)))
        print(f"{path.relative_to(SOURCE).as_posix():34} {len(lines):5} "
              f"{len(hit) / len(lines):8.0%}  {missed}")
    print(f"{'total':34} {total:5} {total_hit / total:8.0%}")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
