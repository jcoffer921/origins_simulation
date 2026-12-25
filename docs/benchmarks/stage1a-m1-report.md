# Stage 1A M1 completion report

Measured on 2026-12-25 on branch `phase1/stage1a-m1`. **M2 is not authorized.**

## Summary

A browser and a headless runner generate the three-settlement region, advance it, save and reopen it, and give the same world. 174 tests pass. Line coverage is 96% (branches not measured).

**The main risk for M2 is speed.** The century cost 244 µs per person per simulated year with placeholder activity only, one item at a time. The budget behind the M2 gate is 120 µs, at 100,000 people and with real life systems. This is a 2,000-person figure and does not predict the 100,000-person result.

## Measurements

Intel Core Ultra 9 185H, 32 GB, NVMe SSD, Windows 11, Python 3.14.10, SQLite 3.50.4. The processor was about 26% busy just before the run, so the machine was not idle. Seed 2026, 2,000 living, 2026 to 2126.

| Measure | Result |
|---|---|
| Generate the world, three runs | 0.30, 0.30, 0.32 s |
| First simulated year, three runs | 0.31, 0.29, 0.32 s (median 0.31) |
| Century in one skip, one run | 48.7 s |
| Century decade by decade, one run | 48.9 s |
| Century in 100 yearly commands, one run | 54.1 s |
| Century in 100 browser requests, one run | 65.7 s including a profile view after each; slowest year 0.71 s |
| Page load after the century | overview 0.06 s, profile 0.14 s |
| Peak memory of the measuring process | 126 MiB |

The rows up to peak memory were measured at commit `84fed3c` plus the two measurement files. The browser century was measured at `7d9566c`. Later commits add a filter and developer checks and do not change the engine's work.

### Storage growth

| Year | 0 | 10 | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MB | 1.7 | 7.1 | 12.4 | 17.8 | 23.1 | 28.5 | 33.9 | 39.4 | 44.8 | 50.5 | 56.0 |

About 5.3 MB per decade, mostly placeholder history. It does not predict a century of real family histories.

### Timer distributions over the century

| Measure | Initiative | Chance |
|---|---|---|
| Occurrences, and expected | 406,231 / 405,822 | 200,384 / 200,132 |
| Per person, minimum, median, maximum | 156, 203, 250 | 65, 100, 144 |
| People with none | 0 | 0 |
| Days between, 10th, 50th, 90th percentile | 19, 124, 411 | 38, 252, 831 |
| Mean days between, and configured | 178.9 / 180 | 361.0 / 365 |

The century also recorded 7,927 processing-level changes.

### Replay comparisons

| Comparison | Full state digest |
|---|---|
| One skip against decade by decade | Equal |
| One skip against 100 yearly commands | Equal |
| Headless century against browser century | Equal |

## Acceptance checks

| Check | State |
|---|---|
| A01 same initial world | Passes |
| A02 stepping, skipping, reopening | Passes; pause and stop controls are M5 |
| A03 observing changes nothing | Passes |
| A04 duplicate advance requests | Repeats and stale pages are refused; multi-client handling is M5 |
| A06 failed saves | Passes |
| A13, A14 hidden facts and publication dates | Pass on test fixtures; M1 itself produces no private life events |
| A16 offline | The headless run works with sockets blocked; no new dependencies |
| A19 quiet people over a century | **Partial.** Every person's timers fire at the expected rates. No autonomous behaviour or relationships exist yet |
| FP-27 Overseer case log | Deferred to M2 |

The legacy pin shows the quarterly policy gives the same schema-1 state as before M1.

## Limits

- Lives do not change after 2026: no births, deaths, work, school or moves.
- The overview shows current counts, not changes over time.
- The developer page shows reservations, queue, events, save size and failed checks. It does not show rate, memory, processor use, growth over time or rule traces.
- The people list filters by settlement and age group, not occupation.
- Profiles viewed at a past date do not give settlement or household.
- A run cannot be paused or stopped from the browser.
- No export. No upgrade button: `origin.store.db.upgrade(source, dest)` upgrades an older save into a new file.
- Every M0 fix and test is kept. The 100,000-person benchmarks were not rerun.

## Decisions made during the build

| Decision | Cost if wrong |
|---|---|
| Quarterly worlds still take their settings from the caller; only event worlds run on saved settings | Settings recorded for an upgraded save are informational only |
| The player view does not show sex, which the approved public list omits | A profile may feel incomplete |
| The player view gets scrambled event keys, never event IDs, whose gaps would reveal hidden events | None known |
| Developer pages are served only with `--developer` | A restart is needed to see diagnostics |
| A request after an interrupted run finishes that run first, whatever length it asked for | The date may move less than the button said; the page says so |
| A restored person with no waiting time left is due one second later | That timer shifts by a second |
| Saving a copy is not recorded by operation ID | A retried save without overwrite reports that the file exists |

## Review

The author reviewed the branch; no independent reviewer did. The review and the tests found and fixed: a new world failed its first page load, an idle browser connection stalled the server, an interrupted run could drift off calendar dates, and an oversized seed left a locked partial file.

## Run it

```powershell
$env:PYTHONPATH = 'src'
py -3.14 -m origin.web                 # player view, http://127.0.0.1:8026/
py -3.14 -m origin.web --developer     # adds engine diagnostics
py -3.14 -m unittest discover -s tests -t .
py -3.14 tools/m1_report.py <empty folder>
```
