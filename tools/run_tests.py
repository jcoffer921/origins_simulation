"""All tests, several files at a time, on both versions of the engine.

Usage: py -3.14 tools/run_tests.py [PROCESSES] [python | rust]

Runs exactly what `python -m unittest discover -s tests -t .` runs, one process per file, first
in Python only and then with the Rust part. If that is not built, it says so.
"""
import concurrent.futures
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.engine import versions  # noqa: E402


def run(job: tuple[str, str]) -> tuple[str, int, int, str, int]:
    version, name = job
    done = subprocess.run([sys.executable, "-m", "unittest", f"tests.{name}"], cwd=ROOT,
                          env=os.environ | {"PYTHONPATH": str(ROOT / "src"),
                                            "ORIGIN_ENGINE": version},
                          capture_output=True, text=True)
    found = re.search(r"^Ran (\d+) tests? in", done.stderr, re.M)
    skipped = re.search(r"skipped=(\d+)", done.stderr)
    return (f"{version}: {name}", int(found[1]) if found else 0, done.returncode, done.stderr,
            int(skipped[1]) if skipped else 0)


def main(processes: int, wanted: list[str]) -> None:
    files = sorted((ROOT / "tests").glob("test_*.py"), key=lambda p: -p.stat().st_size)
    with concurrent.futures.ThreadPoolExecutor(processes) as pool:
        results = list(pool.map(run, [(version, file.stem) for version in wanted
                                      for file in files]))
    failed = [result for result in results if result[2]]
    for name, _, _, output, _ in failed:
        print(f"=== {name}\n{output}")
    for version in wanted:
        own = [result for result in results if result[0].startswith(version)]
        print(f"{version}: {sum(row[1] for row in own)} tests in {len(files)} files, "
              f"{sum(row[4] for row in own)} skipped, {sum(bool(row[2]) for row in own)} files failed")
    if "rust" not in wanted:
        print("The Rust part was NOT tested.", versions.part()[1])
    raise SystemExit(bool(failed))


if __name__ == "__main__":
    named = [word for word in sys.argv[1:] if word in ("python", "rust")]
    numbers = [int(word) for word in sys.argv[1:] if word not in named]
    main(numbers[0] if numbers else 4,
         named or ["python"] + ["rust"] * (versions.part()[0] is not None))
