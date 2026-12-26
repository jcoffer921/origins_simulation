"""Builds the Rust part of the engine and checks it. Usage: py -3.14 tools/build_rust.py

Needs Rust and, on Windows, Microsoft's C++ build tools: see rust/README.md. Nothing outside
rust/target and src/origin/engine changes, except cargo's own download cache.
"""
import importlib.machinery
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from origin.engine import versions  # noqa: E402

BUILT = {"win32": "origin_rust.dll", "darwin": "liborigin_rust.dylib"}.get(
    sys.platform, "liborigin_rust.so")
TARGET = ROOT / "src/origin/engine" / f"origin_rust{importlib.machinery.EXTENSION_SUFFIXES[0]}"


def main() -> None:
    cargo = shutil.which("cargo") or shutil.which("cargo", path=pathlib.Path.home() / ".cargo/bin")
    if not cargo:
        raise SystemExit("Rust was not found. See rust/README.md.")
    folder = ROOT / "rust" / "target"
    done = subprocess.run(
        [cargo, "build", "--release", "--locked"], cwd=ROOT / "rust",
        env=os.environ | {"ORIGIN_SOURCE": versions.source_mark(), "PYO3_PYTHON": sys.executable,
                          "CARGO_TARGET_DIR": str(folder)})
    if done.returncode:
        raise SystemExit("The build failed. The game still runs in Python.")
    fresh = TARGET.with_suffix(".new")
    shutil.copyfile(folder / "release" / BUILT, fresh)
    try:
        fresh.replace(TARGET)
    except PermissionError:
        fresh.unlink()
        raise SystemExit("The old part is in use. Close Origin and build again.") from None
    check = "from origin.engine import versions; print(versions.start())"
    done = subprocess.run([sys.executable, "-c", check], env=os.environ | {
        "ORIGIN_ENGINE": "rust", "PYTHONPATH": str(ROOT / "src")})
    raise SystemExit(done.returncode)


if __name__ == "__main__":
    main()
