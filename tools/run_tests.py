"""All tests, several files at a time. Usage: py -3.14 tools/run_tests.py [PROCESSES]

Runs exactly what `python -m unittest discover -s tests -t .` runs, one process per file.
"""
import concurrent.futures
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def run(name: str) -> tuple[str, int, int, str]:
    done = subprocess.run([sys.executable, "-m", "unittest", f"tests.{name}"], cwd=ROOT,
                          env=os.environ | {"PYTHONPATH": str(ROOT / "src")},
                          capture_output=True, text=True)
    found = re.search(r"^Ran (\d+) tests? in", done.stderr, re.M)
    return name, int(found[1]) if found else 0, done.returncode, done.stderr


def main(processes: int) -> None:
    files = sorted((ROOT / "tests").glob("test_*.py"), key=lambda p: -p.stat().st_size)
    with concurrent.futures.ThreadPoolExecutor(processes) as pool:
        results = list(pool.map(run, [file.stem for file in files]))
    failed = [result for result in results if result[2]]
    for name, _, _, output in failed:
        print(f"=== {name}\n{output}")
    print(f"{sum(result[1] for result in results)} tests in {len(files)} files, "
          f"{len(failed)} files failed")
    raise SystemExit(bool(failed))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
