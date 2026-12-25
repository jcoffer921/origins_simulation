# Stage 1A M1 completion report

Measured on 2026-12-25 on branch `phase1/stage1a-m1`. **M1 is pending the owner's final acceptance. M2 is not authorized.** This replaces the first version of the report, whose browser, storage and privacy statements were corrected after an independent review.

## Summary

A browser and a headless runner generate the three-settlement region, advance it, save and reopen it, and give the same world. A real browser clicked through a full century. The independent review found two Critical and six Important problems, and its verification pass found two more Important ones in the generated families. The code problems are fixed, each with a test that fails without the fix. **One needs your decision:** about half of the generated couples are same-sex.

**M2 speed is still open.** At 100,000 people the M1 scheduler takes a median 11.5 s per simulated year, running timers only. The 12-second gate applies at the end of M2, with real life systems that do not exist yet. This figure leaves almost no room for them.

## Independent review

An independent reviewer examined `b4ff2b1..fd42abf` before any correction.

| Finding | Correction |
|---|---|
| C1. Player event keys could be reversed to internal IDs | Keys are built only from what the page shows |
| C2. About half of two-parent children had same-sex "biological" parents | Biological links are one woman and one man, or one known parent; a second same-sex partner adopts. Preset version 2 |
| I1. A reason link could date an illness before it was public | A cause is used only if it was public on the effect's date |
| I2. A second server could share the port | The port is now exclusive |
| I3. Unexpected errors left no trace | The error type and stack go to stderr, without the message |
| I4. Simulation events had no rule version | Every event from the engine and the region generator records its version and origin; the benchmark population's do not |
| I5. No headless runner a person could run | `python -m origin new`, `advance`, `status` |
| I6. Browser figures came from an uncommitted HTTP client | Replaced by a committed real-browser run |
| Sibling births days apart (raised from Minor) | At least 300 days between a parent's children |
| N2, found on verification. The C2 fix dated some adoptions years before the couple were partners | Elder partnerships are now dated before their first child |
| N1, found on verification. The report did not say how many couples are same-sex | Stated below; the rate is your decision |

### Same-sex couples in the fixture

Each partner's sex is drawn independently, so 49–51% of partnerships are same-sex on seeds 1, 3 and 2026. In those households the first partner is the children's biological parent and the other adopts the day after the birth, so 295–343 children per world have one biological and one adoptive parent. The rate is an accident of the generator, not a design choice.

### Privacy statement, corrected

The first report said the scrambled event keys had no known risk. **That was wrong.** Each key was an unsalted hash of the seed, which the tester types, and a sequential event ID, so IDs and their gaps could be recovered. Keys now contain no internal value. Identical-looking public events are numbered among themselves, which can show which of two visible events was recorded first and nothing about hidden ones.

**Not changed:** person IDs in page addresses are sequential. In M1 every person is public, so they reveal no hidden event, but they do show the order people were created. See the questions at the end.

## Browser testing

Two different things are tested, and they are not interchangeable.

| Test | What it is |
|---|---|
| `tests/test_web.py`, `tests/test_m1_acceptance.py` | An **HTTP client** posting forms. No browser. The acceptance comparison covers 3 years |
| `tools/browser_acceptance.py` | A **real browser** (headless Edge 159) driven with mouse clicks and typed text |

The real-browser run passed 22 checks: generation, searching and filtering, profiles, bookmarking, family navigation, a past-date view, advancing by month and year, saving a copy, refusing an unconfirmed overwrite, reopening after a server restart, finding the same person, and a century clicked one year at a time that matched a headless run.

**To reproduce** (about one minute):

```powershell
py -3.14 tools/browser_acceptance.py <empty folder>              # --years 100 by default
```

The folder receives `result.json`, four screenshots and the saves. It needs an installed Edge or Chrome and nothing else.

| Century in the browser | Result |
|---|---|
| 100 clicks of "Advance one year" | 27.6 s, slowest year 0.30 s |
| People page, profile page afterwards | 0.04 s, 0.04 s |
| Page requests to other hosts | None (the browser's own background traffic was not watched) |

**Not covered:** drop-down choices and the date field are set from script, the window is headless, and Chrome and narrow screens were not tried. The one browser console message is the expected refusal of the unconfirmed overwrite.

## Measurements

Intel Core Ultra 9 185H (22 logical processors), 32 GB, NVMe SSD, Windows 11, Python 3.14.10, SQLite 3.50.4.

### Test region, 2,000 people

Processor load was not sampled for these runs, so treat the times as indicative.

| Measure | Before | After |
|---|---|---|
| Century in one skip | 48.7 s | 18.8 s |
| Century decade by decade | 48.9 s | 19.1 s |
| Century in 100 yearly commands | 54.1 s | 21.1 s |
| Save size at the start | 1.67 MB | 1.68 MB |
| Save size after a century | 55.97 MB | 2.97 MB |
| Generation, three runs | 0.30–0.32 s | 0.32–0.34 s |
| First simulated year, three runs | 0.29–0.32 s | 0.18–0.19 s |
| Peak memory of the measuring process | 126 MiB | 128 MiB |

Save size in MB by decade:

| Year | 10 | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---|---|---|---|---|---|---|---|---|---|
| Counters (default) | 2.04 | 2.12 | 2.22 | 2.31 | 2.42 | 2.52 | 2.67 | 2.77 | 2.86 | 2.97 |
| Diagnostic log on | 8.36 | 14.91 | 21.44 | 28.05 | 34.69 | 41.33 | 47.97 | 54.74 | 61.63 | 68.40 |

With the diagnostic log on (`timer_event_log` in `config/prototype-values.json`), the century takes 55.2 s and the save reaches 68.4 MB. That is larger than before because every event now also records its rule version.

Timer behaviour is unchanged over the century:

| Measure | Initiative | Chance |
|---|---|---|
| Firings, and expected | 406,231 / 405,822 | 200,384 / 200,132 |
| Per person, minimum, median, maximum | 156, 203, 250 | 65, 100, 144 |
| People with none | 0 | 0 |
| Days between, 10th, 50th, 90th percentile | 19, 124, 411 | 38, 252, 831 |
| Mean days between, and configured | 178.9 / 180 | 361.0 / 365 |

There were 7,927 processing-level changes. The counters match the log firing for firing, and skipping, stepping by decade and yearly commands give one digest.

### 100,000 people

Three runs each, one simulated year, one process at a time. Processor load was 2–5% just before each run.

| Measure | M1 scheduler (event world) | Legacy adaptive (quarterly world) |
|---|---|---|
| Time, three runs | 12.4, 11.5, 11.4 s | 24.9, 25.0, 26.2 s |
| **Median, worst** | **11.5, 12.4 s** | **25.0, 26.2 s** |
| Items processed | 326,491 | 607,545 |
| Processor time used by the run | 10.6–11.5 s, about one core | not recorded |
| This process, share of all processors | 4.2% | 4.2% |
| **Other activity during the run** | **1.5–2.6%** | **1.8–2.8%** |
| Peak memory | 152 MB (425 MB when the same process also generated) | 242 MB (426 MB likewise) |
| Base save | 330.8 MB | 310.3 MB |
| Invariant failures | None | None |

The two columns are **different workloads** and the difference is not a speed-up. The legacy benchmark reviews people by processing level and writes needs and milestones. The event world fires timers that do nothing yet.

**Timer counts for the event year:** 203,734 initiative, 100,250 chance, 22,507 level reviews, 3,493 level changes, no placeholder events, 200,505 items left queued.

**Database statements** (separate counted run): 332,558 `SELECT`, 337,475 `INSERT`, 307,495 `UPDATE`, 328,507 `DELETE`, 5,492 savepoints in 18 transactions. About four statements per item.

**Storage growth:** the file grew 12.2 MB in the first year and 0.3–0.7 MB in each of years two to five. Compacted copies show about 1 MB of new data in the first year and 0.5–0.6 MB a year after, against level-change counts of about 4,000 a year. The first-year jump is mostly page space, not history. The split was not measured further.

**Profile** (separate run, 17.7 s with profiler overhead; cumulative times overlap):

| Where | Seconds |
|---|---|
| Firing timers (`processes.fire`) | 8.8 |
| of which queueing the next one | 4.2 |
| SQLite `execute` | 6.9 |
| Payload JSON encode and decode | 2.9 |
| Transaction commit | 2.6 |

**Reproduce:**

```powershell
$env:PYTHONPATH = 'src'
py -3.14 -m origin.bench --size 100000 --workload events --out <folder> --disk NVMe      # three times
py -3.14 -m origin.bench --size 100000 --workload adaptive --out <folder> --disk NVMe    # three times
# add --profile or --count-statements to a separate run
```

The earlier estimate of 9 to 11 seconds per year is **withdrawn**. It was never built or measured, and these figures do not replace it: they exclude the life systems it would have to carry.

## Acceptance checks

| Check | State |
|---|---|
| A01 same initial world | Passes |
| A02 stepping, skipping, reopening | Passes; pause and stop controls are M5 |
| A03 observing changes nothing | Passes |
| A04 duplicate advance requests | Repeats and stale pages are refused; multi-client handling is M5 |
| A06 failed saves | Passes |
| A13, A14 hidden facts and publication dates | Pass on synthetic private events; M1 itself produces none |
| A16 offline | The headless run works with sockets blocked; no new dependencies |
| A19 quiet people over a century | **Partial.** Every person's timers fire at the expected rates. No autonomous behaviour or relationships exist yet |
| FP-27 Overseer case log | Deferred to M2 |

192 tests pass. Line coverage is 96% (branches not measured).

## Accepted limits and deferrals

The owner accepted the thinner M1 interface.

| Deferred | To |
|---|---|
| Occupation filter | M2 |
| Expanded performance diagnostics in the developer page | M2 |
| Meaningful demographic trends | M3 |

Also still true: lives do not change after 2026; profiles at a past date give no settlement or household; a run cannot be paused or stopped from the browser; no export or upgrade button (`origin.store.db.upgrade(source, dest)` writes a new file).

Timer averages (180 days initiative, 365 chance) are prototype values for baseline comparison, not gameplay rules. M2 investigates circumstance-dependent scheduling without losing spontaneous initiative.

## Minor review findings left open

None was authorized for correction. The first three are worth fixing early in M2.

- Bookmarking a nonexistent person number makes that world's overview fail every time.
- Bookmarks are keyed by seed, so a recreated world with the same seed inherits them, against Stage 1A design 7.2.
- A leftover `-wal` file from a killed run can corrupt a new world created under the same name.
- A stalled form post blocks other requests for about 30 s.
- Some damaged or old saves and oversized numbers give a generic error page.
- Pages do not forbid framing.
- Past-date views use current settlements in the list and overview, and some links drop the date.
- Saved rule and calendar versions are not checked on open, and paging settings affect the world digest.
- Some queries scan whole tables and will slow at scale. Profile pages search event participants without an index on the event; the reviewer measured 0.83 s for one timeline at 1.52 million rows.

## Decisions made during the build

| Decision | Cost if wrong |
|---|---|
| Quarterly worlds still take their settings from the caller; only event worlds run on saved settings | Settings recorded for an upgraded save are informational only |
| The player view does not show sex, which the approved public list omits | A profile may feel incomplete |
| In a same-sex couple, the first partner is the biological parent and the other adopts the day after the birth | Fixture families may not look as intended |
| The diagnostic timer log reuses placeholder events | Turning it on changes event numbering, though nothing else |
| Developer pages are served only with `--developer` | A restart is needed to see diagnostics |
| A request after an interrupted run finishes that run first, whatever length it asked for | The date may move less than the button said; the page says so |
| A restored person with no waiting time left is due one second later | That timer shifts by a second |
| Saving a copy is not recorded by operation ID | A retried save without overwrite reports that the file exists |

**Older M1 test worlds** still open and advance, but keep their old family links and placeholder history. Create a new world to see the corrections.

## Questions for the owner

1. Should person IDs in page addresses be made non-sequential? Recommendation: decide in M3, when births make creation order informative.
2. What share of fixture couples should be same-sex, and is the biological-plus-adoptive recording of their children acceptable? The current half is not a choice anyone made.

## Run it

```powershell
$env:PYTHONPATH = 'src'
py -3.14 -m origin.web                 # player view, http://127.0.0.1:8026/
py -3.14 -m origin.web --developer     # adds engine diagnostics
py -3.14 -m origin new test --seed 2026
py -3.14 -m origin advance test --months 12
py -3.14 -m unittest discover -s tests -t .
```
