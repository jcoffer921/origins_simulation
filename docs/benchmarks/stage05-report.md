# Stage 0.5 performance report

Measured on 2026-12-24 and, after the independent review, on 2026-12-25. **Gate B: the owner accepted the missed target with a temporary exception through M2** ([Phase 1 design, section 16](../superpowers/specs/2026-12-24-phase1-technical-design.md)). Python and SQLite stay.

## Summary

**The 12-second target is missed.** At 100,000 living, the adaptive workload on the final code takes a median **24.94 s per simulated year** (worst 26.44 s), 2.1 times the target. That is about 42 minutes per century against a target of 20, or 249 µs per living person per year against 120.

Treat differences of a few percent as noise. Adaptive medians for the same simulated work were 24.35, 24.89, 24.94 and 26.63 s across four sets of three runs.

| Measure at 100,000 living, per simulated year | Start of Stage 0.5 | Now |
|---|---|---|
| Monthly reviews of everyone (fixed workload) | 82.3 s | 43.9 s |
| Quarterly quiet reviews, no added activity | 29.1 s | 15.8 s (one run, 32 MB cache, before the review fixes) |
| Adaptive: quarterly quiet reviews plus the approved mix and burst | did not exist | 24.9 s |

The quarterly row also misses the target with no escalated people added.

The Stage 0 review fixes held, all invariant checks passed, and on the final code, monthly stepping and a one-year skip gave identical worlds at 100,000.

## How it was measured

- Intel Core Ultra 9 185H (22 logical processors, one used), 32 GB RAM, NVMe SSD, Windows 11, Python 3.14.10, SQLite 3.50.4, standard library only. On mains power.
- One benchmark process at a time. Processor use just before each run was 8.6% or less, except one final fixed-workload run at 12.7%.
- Three runs per figure unless marked. Runs of different settings were interleaved, so slow drift affects all of them alike.
- Commit `3b821bd` on `phase1/stage05-performance`, plus the changes listed under "Changes in this milestone", since committed as `068ead9`, `884c6fc` and `edd4267`. The final runs include all of them and ran before the commits. Earlier steps ran from snapshots of their own commits.
- The review is a **placeholder** that updates six needs and draws for a milestone and an escalation. It is not NPC behaviour. Relationships, households, work and school do not change.
- Raw results are in `bench-results/s05/m0/` (not tracked by Git); the final runs are in its `reviewed/` folder.
- Earlier baseline attempts in `bench-results/s05/baseline/` and `baseline2/` are not used here. Their fixed-workload runs varied widely (76.9 to 288.0 s). Processor load was not recorded, so the cause is unconfirmed.

## Final runs

Final code, cache 256 MB, page size 20,000, page span 30 days, 100,000 living and 50,000 dead. Memory is in MiB.

| Workload | Run 1 | Run 2 | Run 3 | Median | Worst | Items | Peak memory |
|---|---|---|---|---|---|---|---|
| Fixed monthly, s per year | 43.90 | 45.87 | 42.84 | 43.90 | 45.87 | 1,237,606 | 215 to 218 |
| Adaptive, s per year | 26.44 | 24.94 | 24.12 | 24.94 | 26.44 | 607,545 | 230 to 232 |

Item counts equal those of the runs before the review fixes.

| Workload | Result (median of three) |
|---|---|
| Surge | Per second: 6,034 deaths, 5,486 restorations, 10,928 escalations, 7,531 conceptions, 23,825 events advanced. One simulated day 0.48 s. Peak memory 246 MiB. |
| Storage | Save copy 0.74 s, reopen under 0.01 s, check 0.21 s, 296 MiB. |
| Queries, p95 | Profile 0.19 ms, history 0.04 ms, ancestors 0.10 ms, descendants 0.14 ms. |
| Journal (90 days) | 3.04 s off, 4.02 s on (32% more). |

Stage 0's surge trigger of 5,000 events per second is not crossed, but restorations are only about 10% above it and deaths about 20%.

Earlier sets on the same day, before the review fixes, are kept for comparison:

| Set | Fixed monthly, three runs | Adaptive, three runs |
|---|---|---|
| 256 MB, page 20,000 | 43.37, 43.68, 46.66 | 24.31, 24.35, 25.71 |
| 32 MB, page 20,000 | 43.37, 44.66, 48.51 | 26.65, 25.27, 26.63 |

At 2,000 living, one adaptive year takes a median 0.51 s (0.49, 0.51, 0.54; processor 19% busy just before), about 51 s per century with today's placeholder reviews. Results are in `small/`.

## Gain from each step

Median of three runs, each from that commit's own code. Before the last row, the cache is 256 MB from step 1 onward (SQLite's default at baseline) and the page is 5,000.

| Step | Commit | Fixed monthly | Quarterly or adaptive |
|---|---|---|---|
| Baseline | `97d43f5` | 82.3 s | 29.1 s quarterly |
| 1. Database cache | `4520e01` | 60.9 s | 20.3 s quarterly |
| 2. Outcomes scale with elapsed time | `a3fb31c` | 63.6 s | 23.9 s quarterly |
| 3. Quarterly quiet reviews | `71bb7d8` | 65.3 s | 34.4 s adaptive |
| 5. Schedule in one statement | `9dc8bbe` | 67.3 s | 35.9 s adaptive |
| 6. One hash per review | `d7a261c` | 58.6 s | 32.5 s adaptive |
| Page size 20,000, restoration fix and page span | `884c6fc` | 43.9 s | 24.9 s adaptive |

- "Quarterly" and "adaptive" are different workloads. Do not read the change between them as a slowdown: the old quarterly run gave people fewer chances for events.
- Step 5 gave no gain; both workloads were 3% to 4% slower after it.
- Seeded outcomes changed at steps 2 and 6, so item counts differ slightly between steps.

## Cache and page size sweep

100,000 living, median of three.

| Cache | Page | Fixed monthly | Adaptive | Peak memory, MiB |
|---|---|---|---|---|
| 32 MB | 5,000 | 55.4 s | 31.9 s | 172 |
| 64 MB | 5,000 | 56.8 s | 30.4 s | 198 |
| 128 MB | 5,000 | 58.5 s | 30.5 s | 264 |
| 256 MB | 5,000 | 59.0 s | 32.7 s | 407 |
| 512 MB | 5,000 | 57.3 s | 30.7 s | 460 |
| 32 MB | 1,000 | 104.6 s | 52.3 s | 159 |
| 32 MB | 20,000 | 45.1 s | 24.9 s | 196 |

One run each at 1,000,000 living, page size 20,000:

| Cache | Fixed monthly, 30 days | Adaptive, one year |
|---|---|---|
| 32 MB | 92.0 s | 542.7 s |
| 256 MB | 66.7 s | 443.2 s |

**Decision: page size 20,000; cache stays 256 MB (approved by the owner at Gate B).** This departs from the Stage 0.5 plan's rule, the smallest cache within 5% of the fastest at 100,000, which picks 32 MB. The reason is the 1,000,000 result, where the 32 MB cache was 22% to 38% slower. Limits of that evidence:

- One run per setting, not interleaved. The 32 MB runs came first and probably also built the test worlds.
- At 100,000 and page 5,000, 256 MB was the slowest setting on both workloads, though within noise.
- 256 MB costs more memory: at 1,000,000 the adaptive peak was 797 MiB against 547 MiB.

Page size does not change the world: in the independent review, 30,000-person years at page sizes 777, 5,000 and 20,000 gave the same digest. Stop requests are honoured between pages and a crash loses at most one page. A page now ends at 20,000 items **or 30 simulated days**. With the item limit alone, a stop at 2,000 people landed 2.3 years ahead. 20,000 was the largest size tried.

## At 1,000,000 living

**These benchmarks were run before the final scheduling adjustment** (the 30-day page span) and were not rerun. At this size a page fills long before 30 days, so no change is expected, but that has not been measured.

| Workload | Result at 256 MB |
|---|---|
| Fixed monthly | 66.7 s for 30 days, about 13.5 minutes per year (extrapolated) |
| Adaptive | 443 s for a full year, about 7.4 minutes |

Stage 0 extrapolated about 39 minutes per monthly year. Both figures here are single runs.

## Profiling and bottlenecks

Kept apart from the timing runs. Profiles used cache 32 MB and page size 20,000.

**Time by database statement**, one adaptive year at 100,000 (25.2 s with timers; 15.4 s of it in SQLite):

| Part | Seconds | Share of run |
|---|---|---|
| Python outside SQLite (draws, needs arithmetic, journal JSON, queue handling) | 9.8 | 39% |
| Scheduled queue: insert, delete, select | 4.9 | 19% |
| Commit | 4.2 | 17% |
| Read and write needs and level | 3.5 | 14% |
| Reversal journal: insert and prune | 1.5 | 6% |
| History events | 0.9 | 3% |
| Other statements | 0.4 | 2% |

**cProfile, same workload** (cumulative, overlapping, 34.4 s under the profiler): `review_batch` 24.7 s; `execute` 8.8 s; journal `record_many` 5.4 s, of which JSON encoding 4.0 s; transaction exit 4.4 s; `executemany` 3.9 s; `draw_many` 3.9 s; needs `drift` expression 3.6 s; `schedule_many` 3.5 s.

**What this shows**

1. There is no single hot spot. Removing any one part saves less than the gap of 12 s.
2. The cost is proportional to the number of reviews. In the adaptive workload about two thirds of reviews are quarterly visits to quiet people, most of which change nothing but their need values.
3. Database work and Python work are both large. A faster language alone would leave most of the SQLite time.

**Event exposure**, one run each, same starting world:

| Workload | Items | Milestones | Level changes |
|---|---|---|---|
| Fixed monthly | 1,138,088 | 11,620 | 4,053 |
| Quarterly, no added activity | 428,643 | 10,556 | 3,795 |
| Adaptive | 607,545 | 10,632 | 13,224 |

This table's starting world spreads first reviews over 90 days, so the fixed monthly item count differs from the gate set's. Quarterly shows about 9% fewer milestones in the first year. That matches time not yet reviewed at the year's end ((365 − 45) / (365 − 15) = 0.91). Over ten years the quarterly configuration produced 119,123 milestones against about 121,700 expected, so little is lost over long runs.

**Storage growth**, ten years at 100,000: 310.2 MB to 332.5 MB (2.2 MB a year), with 119,123 milestone and 47,485 level-change events. This is placeholder history with no births or deaths. It does not predict a century of family histories.

## Architectural recommendations

The gains below are **estimates** worked out from the split above. None has been built or measured.

| Option | What it does | Estimated adaptive year | Cost and risk |
|---|---|---|---|
| A. Event-driven quiet people | Draw each quiet person's next milestone or escalation date and visit them only then; work out needs when read | ~~9 to 11 s~~ withdrawn, never measured | Changes random draws and mechanics. Needs a formula giving the same values when stepping and skipping. Needs approval as a behaviour change. |
| B. Lazy needs only | Stop writing needs and their journal rows on routine reviews | 16 to 18 s | Smaller change, but misses the target |
| C. Routine state and queue in memory | Write at page ends or checkpoints | about 16 s at best | Harder crash and save guarantees; misses the target |
| D. C# or another compiled language | Port the engine | Not measured. SQLite time (about 15 s of 25) would largely remain for the same access pattern | A rewrite. Unlikely to meet 12 s on its own |
| E. Turn the journal off | Drop reversal support | about 1.5 to 3 s saved | Removes a required capability. Not recommended |

Parallel processing was not assessed.

**Withdrawn on 2026-12-25:** the 9 to 11 second estimate for option A is unsupported and must not be used. The [M1 report](stage1a-m1-report.md) has measurements of the scheduler as built.

**Recommendation made before Gate B**

1. **Do not change language now.** The evidence does not show a port would close the gap.
2. **Record a time-limited exception for Stage 1A.** At about 2,000 people, today's per-person cost is about 50 s per century. Real life systems will cost more.
3. **Require event-driven scheduling in the Stage 1A design** (option A), instead of optimizing a placeholder review that Stage 1A replaces.
4. **Keep the 12-second target open** and measure again at 100,000 when the Stage 1A school and work systems exist (end of M2).

The owner accepted the exception and approved event-driven processing in place of quarterly quiet reviews. The M2 gate is defined in [Phase 1 design, section 16](../superpowers/specs/2026-12-24-phase1-technical-design.md). No optimization stage or C# comparison starts without the owner's approval.

## Changes in this milestone

Commits `068ead9` (restoration), `884c6fc` (page bounds) and `edd4267` (benchmark test).

| File | Change |
|---|---|
| `src/origin/engine/lifecycle.py` | A restored person's time dead no longer counts as elapsed time for needs, chances or settling down a level. Both earlier values are journaled. |
| `src/origin/engine/scheduler.py`, `src/origin/config.py` | A page also ends after `page_span_seconds` of simulated time |
| `config/prototype-values.json` | `page_size` 5,000 to 20,000; `page_span_seconds` 30 days |
| `tests/` | Two restoration tests and one stop-overshoot test, each seen to fail first; a page-span determinism check; the interrupted-generation test could not fail and now does without the fix |

The restoration fix is the one intended change to outcomes. It affects only restored people.

93 tests pass. Line coverage 96% (branches not measured).

## Recheck of earlier fixes

Each fix was removed in a scratch copy to see whether a test fails.

| Fix | Result |
|---|---|
| Failed write leaves the save usable | Guarded by a test |
| Stale log removed when overwriting a slot | Guarded |
| Refusing to create over an existing save | Guarded |
| Refusing to copy a save over itself | No test fails without the check, because the "slot in use" check also refuses it |
| Restoration valid through the last second, refused after | Guarded |
| Second handle cannot move time backwards | Guarded |
| Small-world skip can be stopped | Guarded |
| Half-built benchmark save never reused | Was not guarded; test repaired |

One-off probes, not added to the suite:

- Process killed during a 20-year skip, then resumed: same digest as an uninterrupted run.
- Second writer while the save was held: refused, nothing changed.
- Final file replace failing during a save copy: old slot intact, no temporary file left.
- Catastrophe restoration at exactly seven days accepted; one second later refused.

## Independent review

A separate reviewer agent covered `97d43f5..3b821bd` and the uncommitted changes. No Critical findings and two Important ones, both resolved:

1. **A stop in a small world overshot by years** at the new page size. Fixed with the 30-day page span; affected tests and 100,000 benchmarks rerun.
2. **This report left out a slower set of runs** and overstated how quiet the machine was. Corrected above.

A second reviewer agent then checked only these two fixes and found both resolved, with no new Critical or Important problem.

## Deferred minor items

- Restoration and review journaling have no test that would fail if removed. Nothing reads the journal yet.
- Level changes are not journaled, so undoing an escalation does not restore the level. Needed before Stage 2 builds reversal.
- The monthly-save test queues at 90 days, so it does not test what it names. The behaviour was checked and is right.
- Quiet people's needs stay within 0.17 to 0.83. This becomes important once a rule uses a threshold outside that range.
- A page size above 32,766 can crash `review_batch` when that many reviews fall due within a day.
- A negative `page_span_seconds` is not rejected and makes `advance` loop forever.
- A very large demand scale is accepted and then overflows. A restored person's or newborn's first review ignores the scale.
- The cache setting on a passed-in config is ignored, and result files record no cache size, page size or commit.
- An adaptive run under 365 days is not a scaled year.
- No test fails if a restoration place is released one second late.

## Not done, and known limits

- No separate `stage05-baseline.md`; the baseline is in "Gain from each step".
- Ten-year skips were not timed as a separate benchmark.
- The 1,000,000 figures, the exposure table and the quarterly-only figure are single runs.
- Profiles and the cache sweep predate the review fixes.
