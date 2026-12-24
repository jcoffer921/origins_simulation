# Stage 0.5 Performance Optimization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make routine simulation fast enough to decide Gate B, without changing results by accident.

**Architecture:** Same headless Python core and SQLite save. First make review outcomes depend on elapsed time, so review frequency can change safely; then measure changed frequency and faster code separately.

**Tech Stack:** Python 3.14+, standard library only; SQLite.

**Spec:** [Phase 1 technical design](../specs/2026-12-24-phase1-technical-design.md), [Stage 0 report](../../benchmarks/stage0-report.md), and the owner's Stage 0.5 criteria, copied under Global Constraints.

**Starting point:** `a5e007d` (review fixes) and `97d43f5`; 74 tests pass. Gate B is open.

## Read before approving

The 12-second target may not be reachable in the workload below. At 100,000 people it has about 610,000 reviews a year, so 12 seconds needs about 51,000 reviews per second. Stage 0 measured about 15,600. The changes here might double that.

Three values are **PROPOSED** and need the owner's yes before Task 3:

| Value | Proposed | Why it matters |
|---|---|---|
| Steady mix | 99% quiet, 0.9% active, 0.1% high-impact | Each 1% high-impact adds about 365,000 reviews a year |
| Burst | 1% of people become high-impact at day 91 | A 10% burst adds about 1,000,000 reviews, more than the whole steady year |
| Pregnancy deadline | See Task 7 | No window is confirmed for a dead gestating parent |

## Global Constraints

- Targets at 100,000 living, per simulated year: Stage 0.5 target 12 s; stretch 6 s (not required to finish); previous trigger 60 s; current baseline 80 s.
- Quiet (background) NPCs: quarterly reviews. Active NPCs: more often, by simulation state. Significant events: immediate individual processing.
- Processing frequency never depends on hardware speed.
- Quiet NPCs keep individual autonomy, progression, relationships and historical significance. No cohorts.
- Stepping and skipping give equal outcomes under the same seed and configuration.
- Three comparable benchmark runs on an idle machine; report median and worst.
- Fixed-frequency benchmarks stay separate from adaptive ones.
- Zero failing tests; deterministic replay and save/load consistency; no regression in population invariants or history.
- End with a written Python or C# decision. If 12 s is missed, return for architectural review. Do not keep optimizing or migrate automatically.
- No C# prototype, new packages, Stage 1 work, AI providers or UI.
- Runtime code needs the owner's authorization before Task 1 (AGENTS.md).
- Work on branch `phase1/stage05-performance`, cut from `phase1/stage0-foundation`. Commit after each task; do not push.
- Test command: `py -3.14 -m unittest discover -s tests -t . -v`
- Benchmark command, with `$env:PYTHONPATH='src'`: `py -3.14 -m origin.bench --size 100000 --workload NAME --out bench-results/s05/<step> --disk "NVMe SSD"`, three times.
- Before any benchmark, confirm no other `python -m origin.bench` process is running.

## Review Focus

1. A save made before this change, with monthly reviews already queued, opened under quarterly settings: it advances, and the first review uses the real elapsed time.
2. A person escalated shortly before a routine review: chances and needs change only for the short time that passed.
3. A large demand scale making the interval very long: chances stay at or below 1 and needs stay within 0 to 1.
4. A skip cancelled during a burst, reloaded and resumed: same digest as an uninterrupted run.
5. More reviews in a page than one SQL statement can carry: all are scheduled.

---

### Task 1: Baseline on the fixed code

**Files:** Create `docs/benchmarks/stage05-baseline.md`

- [ ] **Step 1:** Run the test command. Expected: 74 tests, OK.
- [ ] **Step 2:** Run `routine` and `routine_quarterly` at 100,000, three times each, into `bench-results/s05/baseline`.
- [ ] **Step 3:** Record commit, median and worst seconds per year, items and items per second. If the three runs differ by more than 15%, find what else is using the machine and rerun.
- [ ] **Step 4:** Commit `add stage 0.5 baseline`.

### Task 2: Outcomes scale with elapsed time

**Files:**
- Modify: `src/origin/engine/routine.py`, `src/origin/config.py`, `config/prototype-values.json`
- Test: `tests/test_review_scaling.py`

**Interfaces:**
- Produces: `Config.reference_period_seconds: int` (2592000); `routine.chance(p: float, elapsed: int, reference: int) -> float`; `routine.drift(value: float, draw: float, elapsed: int, reference: int) -> float`.
- `p_milestone` and `p_escalate` now mean "per reference period". Elapsed time is `due - needs.updated_at`.

Formulas, which keep the long-run average and spread of needs the same at every frequency and equal today's rule at 30 days:

```python
chance = 1 - (1 - p) ** (elapsed / reference)
w = 0.5 ** (elapsed / reference)
drift = min(1.0, max(0.0, 0.5 + (value - 0.5) * w + (draw - 0.5) * ((1 - w * w) / 3) ** 0.5))
```

- [ ] **Step 1: Write the failing tests**

```python
MONTH = 30 * DAY

def test_one_month_matches_the_old_rule(self):
    self.assertAlmostEqual(routine.drift(0.2, 0.9, MONTH, MONTH), (0.2 + 0.9) / 2)
    self.assertAlmostEqual(routine.chance(0.01, MONTH, MONTH), 0.01)

def test_quarter_chance_equals_three_months(self):
    self.assertAlmostEqual(routine.chance(0.01, 3 * MONTH, MONTH), 1 - 0.99 ** 3)

def test_extremes_stay_in_range(self):
    self.assertEqual(routine.chance(0.5, 0, MONTH), 0)
    self.assertLessEqual(routine.chance(0.5, 10_000 * MONTH, MONTH), 1)
    for elapsed in (DAY, MONTH, 100 * MONTH):
        for value in (0.0, 1.0):
            for roll in (0.0, 0.999999):
                self.assertTrue(0 <= routine.drift(value, roll, elapsed, MONTH) <= 1)
```

Add two store tests: over 2 simulated years with 2,000 people, milestone counts at 30-day and 90-day background intervals differ by less than 15%; and a person escalated 1 day before their due review is reviewed with elapsed time measured from `updated_at`, not the background interval.

- [ ] **Step 2:** Run the tests. Expected: FAIL, `routine` has no `chance`.
- [ ] **Step 3:** Implement the two functions and use them in `review_batch` (select `updated_at` with the needs it already reads).
- [ ] **Step 4:** Run the test command. Expected: all pass, including `test_step_equals_skip`.
- [ ] **Step 5:** Note in the commit body that seeded results change. No released saves depend on the old values. Commit `scale review outcomes by elapsed time`.

### Task 3: Quarterly quiet reviews and the two benchmark families

**Files:**
- Modify: `config/prototype-values.json` (background 7776000), `src/origin/world/synthetic.py`, `src/origin/bench/workloads.py`, `src/origin/bench/__main__.py`
- Test: `tests/test_bench.py`, `tests/test_advance.py`

**Interfaces:**
- Produces: `generate(store, *, living, dead=0, review_interval: int | None = None, progress=None)`; workload `routine` = background fixed at 30 days; new workload `adaptive`; `routine_quarterly` removed. Base saves are keyed by size and initial review interval, so each family starts with its own spread of reviews.

`adaptive` runs 365.25 days in four equal parts, all timed. Before each part it picks living people with `draw(seed, npc_id, "mix", part)`: below 0.001 escalate to `high_impact`, below 0.009 to `active`. Before part 2 it also escalates everyone with `draw(seed, npc_id, "burst", part) < 0.01` to `high_impact`. It reports `items` and the number of people at each level at the end of each part.

Significant events already trigger immediate processing through `levels.escalate`; this task adds nothing there.

- [ ] **Step 1: Write failing tests:** `test_fixed_workload_ignores_the_configured_background_interval`; `test_adaptive_workload_is_reproducible` (same seed twice, equal `world_digest`); `test_quarterly_step_equals_skip` (the existing busy world with background 90 days, stepped and skipped, equal digests); `test_cancelled_burst_resumes_to_same_digest`; `test_monthly_save_advances_under_quarterly_config`.
- [ ] **Step 2:** Run them. Expected: FAIL, no `adaptive` workload.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run the test command. Expected: all pass.
- [ ] **Step 5:** Benchmark `routine` and `adaptive` into `bench-results/s05/scheduling`. Append both to the baseline file, labelled "changed mechanics" for `adaptive`.
- [ ] **Step 6:** Commit `review quiet people quarterly`.

### Task 4: Cache and page size

**Files:**
- Modify: `src/origin/store/db.py`, `src/origin/config.py`, `config/prototype-values.json`
- Test: `tests/test_store.py`

**Interfaces:** Produces `Config.cache_mb: int`, applied in `_connect` as `PRAGMA cache_size = -<cache_mb * 1024>`.

- [ ] **Step 1:** Write `test_cache_setting_applies_to_new_and_reopened_saves`: `PRAGMA cache_size` returns `-cache_mb * 1024` after `create_save` and after `open_save`.
- [ ] **Step 2:** Run it. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run the test command. Expected: all pass.
- [ ] **Step 5:** Measure `routine` and `adaptive` with `cache_mb` 32, 64, 128, 256 and 512, three runs each, then `page_size` 1000, 5000 and 20000 at the chosen cache. Save every result file under `bench-results/s05/cache-<mb>-page-<n>`.
- [ ] **Step 6:** Choose the smallest cache within 5% of the fastest. Record the table and peak memory in the baseline file. Also run 1,000,000 once at the chosen values (`routine`, `--days 30`).
- [ ] **Step 7:** Commit `tune cache and page size`.

### Task 5: Schedule the next reviews in one statement

**Files:**
- Modify: `src/origin/engine/scheduler.py`, `src/origin/engine/routine.py`
- Test: `tests/test_advance.py`

**Interfaces:** Produces `scheduler.schedule_many(store, rows: list[tuple[int, int, str, int]]) -> None`, rows of `(due_time, priority, kind, subject_id)`, using multi-row `INSERT ... VALUES ... RETURNING` in chunks of 5,000, and passing each returned row to `store.on_scheduled`. It rejects past due times as `schedule` does.

- [ ] **Step 1:** Write `test_schedule_many_beyond_one_statement` (12,001 rows, all queued and all passed to `on_scheduled`) and `test_schedule_many_refuses_the_past` (`ValueError`, nothing inserted).
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. In `review_batch`, collect rows and call it once. A person who changes level during the batch must still be queued exactly once.
- [ ] **Step 4:** Run the test command. Expected: all pass, digests equal to Task 4's.
- [ ] **Step 5:** Benchmark, record, commit `batch review scheduling`.

### Task 6: Fewer random draws and smaller journal entries

**Files:**
- Modify: `src/origin/engine/rng.py`, `src/origin/engine/routine.py`, `src/origin/store/journal.py`
- Test: `tests/test_basics.py`

**Interfaces:** Produces `rng.draw_many(seed: int, subject_id: int, purpose: str, occurrence: int, count: int) -> list[float]`: one `blake2b` digest of `count * 8` bytes, `count` from 1 to 8, each value in [0, 1). A routine review makes one call with `purpose="review"`: six needs, then milestone, then escalate. `record_many` writes JSON with `separators=(",", ":")`.

- [ ] **Step 1:** Write `test_draw_many_is_keyed_and_in_range` (same key same list; different occurrence differs; all in [0, 1)) and `test_draw_many_refuses_more_than_eight` (`ValueError`).
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run the test command. Expected: all pass, including step equals skip.
- [ ] **Step 5:** Note in the commit body that seeded results change again. Benchmark, record, commit `draw review values from one hash`.

### Task 7: Pregnancy rule (documents only)

**Files:** Modify `docs/worldbuilding.md` (under "Cap slot reservation"), `qa/design-acceptance.md`

- [ ] **Step 1:** Get the owner's yes on this text, including the deadline:

> When the gestating parent dies, survival of the pregnancy depends on gestational development and the medical or supernatural capabilities available. Reservations are kept while restoration of the parent or a viable pregnancy outcome remains possible. Surviving children take their reserved places. Reservations are released when the pregnancy is irreversibly lost. No reservation is held indefinitely. The Simulation Engine alone decides that a pregnancy is irreversibly lost, from validated medical circumstances, available capabilities and temporal limits; neither AI agent can declare the outcome or release a reservation.
>
> **PROPOSED deadline:** if no viable outcome is under way when the parent's restoration window ends (24 hours, or seven days after an existential catastrophe), the pregnancy is lost and its places are released.

- [ ] **Step 2:** Add the approved text, and one acceptance row per sentence that can fail.
- [ ] **Step 3:** Commit `add pregnancy reservation rule`. Code changes belong to Stage 1.

### Task 8: Final measurement and decision

**Files:** Create `docs/benchmarks/stage05-report.md`; modify the Phase 1 design section 16

- [ ] **Step 1:** Run the test command. Expected: zero failures. Run `py -3.14 tools/coverage.py`.
- [ ] **Step 2:** Run `routine`, `adaptive`, `surge`, `storage`, `queries` and `journal` at 100,000, three times each, on an idle machine; `adaptive` once at 1,000,000.
- [ ] **Step 3:** Have one independent reviewer check `97d43f5..HEAD` against Review Focus; fix Critical and Important findings test-first.
- [ ] **Step 4:** Write the report: baseline, each step's gain, fixed and adaptive results separately, whether 12 s was met, and one profile of `adaptive`.
- [ ] **Step 5:** If 12 s was missed, list the options with their measured or estimated gain, including lazy calculation and in-memory routine state. Lazy needs require a new formula that gives the same values when stepping and skipping; do not assume it is free. Do not implement either here.
- [ ] **Step 6:** Present Gate B and the Python or C# decision to the owner. Commit `add stage 0.5 report`.
