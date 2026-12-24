# Stage 0 benchmark report

Measured on 2026-12-24. Full tables: [stage0-tables.md](stage0-tables.md).

## Recommendation

**Keep Python and SQLite for Phase 1.** Storage, saving, queries, memory and surges are all inside the proposed review triggers. One trigger is crossed: routine simulation speed. Long time skips over large populations are not fast enough yet, and need work before they are promised.

This is a recommendation. The owner decides (Gate B).

## Environment

Intel Core Ultra 9 185H (22 logical processors, one used), 32 GB RAM, NVMe SSD, Windows 11, Python 3.14.10, SQLite 3.50.4, standard library only.

## What was measured

- A synthetic population with half as many dead as living, at 10,000, 100,000 and 1,000,000 living.
- Every living person gets a routine review on an interval (monthly by default, quarterly in one workload). The review is a placeholder that updates six needs. It is **not** NPC behaviour.
- A surge: a tenth die in one catastrophe and are restored, a tenth escalate, a tenth of the places fill with pregnancies, then the simulation advances.
- Runs: three per workload at 10,000 and 100,000; one at 1,000,000. All 55 passed the invariant checks.

**Not included:** abilities, AI agent calls and logs, real behaviour, relationships changing, economy. Real saves will be larger and slower than these.

## Results

| Measure (median) | 10,000 | 100,000 | 1,000,000 |
|---|---|---|---|
| Generate | 1.9 s | 19 s | 389 s |
| Save size | 30 MB | 310 MB | 3.2 GB |
| Routine, one simulated year | 5 s | 80 s | 39 min, extrapolated from 30 days |
| Quarterly reviews, one year | 2 s | 28 s | not measured (see below) |
| Surge, events per second | 21,050 | 16,700 | 13,300 |
| Surge, one simulated day | 0.06 s | 0.81 s | 10.2 s |
| Save copy | 0.07 s | 0.64 s | 7.8 s |
| Profile and lineage queries, p95 | under 0.4 ms | under 0.2 ms | under 0.3 ms |
| Peak memory | 104 MB | 130 MB | 342 MB |
| Skip ten years | 57 s | 809 s | not run |

The quarterly run at 1,000,000 says nothing about quarterly reviews: in a 30-day window each person has only their first, already scheduled review, so it processed the same 1,003,342 items as the monthly run.

The journal that supports time reversal added about 20% to a 90-day run at 100,000 (16.4 s to 19.8 s) and 10% at 1,000,000.

## Review triggers (PROPOSED)

| Trigger | Measured | Crossed |
|---|---|---|
| Routine year at 100,000 over 60 s | 80 s median, 126 s worst | **Yes** |
| Surge under 5,000 events per second | 16,700 | No |
| Surge day over 30 s | 0.81 s | No |
| Save copy or reopen over 10 s | 7.8 s at 1,000,000 | No |
| Queries p95 over 200 ms | under 0.3 ms | No |
| Peak memory at 1,000,000 over 2 GB | 342 MB | No |
| Database at 1,000,000 over 10 GB | 3.2 GB | No |

Gate A (any 1,000,000 workload over 4 hours) was not crossed.

## Bottlenecks

**1. The database cache is SQLite's small default (about 2 MB).** A sampled 100,000 run read about 220 MB and wrote about 135 MB per second. Setting a 512 MB cache for one test, without changing the code:

| Routine run | Default cache | 512 MB cache | Peak memory with it |
|---|---|---|---|
| 100,000, one year | 82 s | 60 s | 148 MB |
| 1,000,000, 30 days | 194 s | 110 s | 422 MB |

One run each. This would bring a year at 1,000,000 to about 22 minutes, and puts 100,000 right at the trigger, not clearly under it.

**2. From the profile of one year at 100,000** (cumulative times, which overlap; 125 s total under the profiler):

| Part | Time |
|---|---|
| Executing SQL statements one at a time | 39 s |
| Random draws (9.9 million) | 25 s |
| Committing transactions | 25 s |
| Writing the reversal journal | 13 s |
| Scheduling the next review | 12 s |

**Remedies, cheapest first:** set a larger cache; draw one hash per review and split it into the six values; insert scheduled items in batches; review background people less often (quarterly took about a third of the time); only then consider a compiled component.

## What long skips would cost

Straight-line estimates from the measurements, not runs:

| Living | Monthly reviews, 1,000 years |
|---|---|
| 100,000 | about 22 hours |
| 1,000,000 | about 27 days (about 16 with the larger cache) |

Skipping centuries therefore cannot mean reviewing every person every month. The design already allows less frequent and lazier processing; Stage 1 has to decide what a skipped person's life looks like. The starting population and cap are still open, and this is the number that depends on them most.

## Test coverage

65 tests, all passing. 96% of lines in `src/origin` ran during the tests (`py -3.14 tools/coverage.py`, measured before the last test was added). The gaps are mostly the benchmark command line and a few refusal paths. Line coverage only; branches are not measured.

## Architectural decisions

- Current state in tables plus an append-only event log, one SQLite file per save.
- One queue of scheduled items ordered by time, priority, subject and sequence, processed in pages, each page one transaction.
- Random draws computed from seed, subject, purpose and occurrence, so stepping and skipping give the same world.
- Places under the living cap are reserved at conception and for restoration windows.
- Lifecycle commands carry a key, so a repeated command has no second effect.

Choices made during implementation:

- Lifecycle commands take an optional configuration, because creating or restoring a person queues a review.
- A new person's first review falls at a random point within the interval.
- `scheduler.py` imports its handlers locally, to avoid an import cycle.
- One shared function changes processing level, so a review is never queued twice.
- A delivery is refused if the number of children differs from the places reserved.

## Limitations

- Placeholder behaviour and synthetic people; all intervals and probabilities are prototype values.
- 1,000,000 has one run per workload, routine covers 30 days, and ten-year skips were not run.
- Timings vary widely: at 100,000 the first of three rounds was about 60% slower on routine.
- The longest run covered ten simulated years.
- A queued death carries no cause event, so the surge calls the death command directly.
- An accidental second 1,000,000 run overlapped generation. Its results were discarded. It exposed that the benchmark would use a half-built save; this is fixed and tested.

## Open question

What happens to a pregnancy when the gestating parent dies and can no longer be restored? Today the places stay reserved and the case is flagged `needs_canon_review`. It has to be answered before Stage 1 births.
