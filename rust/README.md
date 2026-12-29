# The Rust part

A faster copy of the engine's page loop, timers, job search and hiring. The game runs without it: the same world, only slower. Python stays the complete reference.

**Status (2026-12-28): built, and every world compared so far matches Python** ([results](../docs/benchmarks/stage1a-m2b-measurements.md#the-rust-part-in-the-project)). It passes the time limits of the first step. Part 1 of step A is in it too: leaving and retiring change people whom it holds in memory, and doing that from Python would mean reading the whole job market again each time. School and training rules exist only in Python (`src/origin/engine/education.py`), and so do the reviews, closures and openings of workplaces since part 2 (`src/origin/engine/workplaces.py`). The Rust part asks for both, and itself does what touches a job or a vacancy. Since 2026-12-28 it also holds what the step between people remembers ([memory.rs](src/memory.rs), a copy of `src/origin/engine/social_memory.py`). Of the rules of that step it has three, approved by Jay that day: choosing whom to turn to, choosing what to do with what personality does to it ([choosing.rs](src/choosing.rs), a copy of `src/origin/engine/social_choice.py`), and what an act changes: feelings, whose fault it was, open quarrels and meeting again ([changing.rs](src/changing.rs), a copy of `src/origin/engine/social_changes.py`). Its other rules are only in Python, and none moves without his approval.

## Build it on Windows

1. Install [Rust](https://rustup.rs) for `x86_64-pc-windows-msvc`. Version 1.101.0 was used.
2. Install Microsoft's Build Tools for Visual Studio 2022 with "Desktop development with C++".
3. From the repository root, with Origin closed:

   ```powershell
   py -3.14 tools/build_rust.py
   ```

The first build downloads pyo3 0.30.1, blake2 0.11.0 and what they need, at the versions fixed in [Cargo.lock](Cargo.lock). The script puts the result in `src/origin/engine/` and checks it. Git ignores everything it builds.

**"An Application Control policy has blocked this file" (error 4551)** means Smart App Control refused a program that was just compiled and is not signed. The game still runs in Python. Smart App Control was turned off on the development computer to build this; that is the owner's choice for each computer.

## Which version is running

The runner, the page server and the foot of every page say so. `ORIGIN_ENGINE` chooses:

| Value | What happens |
|---|---|
| `auto`, or not set | The Rust part if it is built and fits, otherwise Python, with the reason |
| `python` | Python only |
| `rust` | The Rust part, or a refusal to start |

- A part built from other sources, or for another version of the rules, is never used.
- At the start, both versions are checked against known random draws and timer waits. A computer that gives any other draw, or a wait that differs by even a second, is refused, because worlds would go differently there. The waits are checked at the averages real timers use.

## Adding or changing a rule

1. Write it in Python, with its tests.
2. Copy it here only when a recorded benchmark shows it is a real cost. The table at the top of [world.rs](src/world.rs) says which file copies which there. The acts people may choose and their weights are data: `OPTIONS` in `social_choice.py` is handed to both versions, so changing a weight or adding an act of a known kind needs no Rust. The conditions both versions know are: the two are close, they meet again after a quarrel, it was this person's own fault, and they may play together (two children of 6 to 12, or brothers and sisters with one of them). An act with any other condition needs a change in both. Otherwise leave it in Python, as births and deaths are.
3. When `RULES_VERSION` changes, change `RULES` in [lib.rs](src/lib.rs) too.
4. Build, run `tools/run_tests.py`, then compare whole worlds with `tools/m2b_first_step.py same` and `killed`.

pyo3 and blake2 are the only approved additions. Any other needs the owner's approval.
