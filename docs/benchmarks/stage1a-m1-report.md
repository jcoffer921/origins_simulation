# Stage 1A M1 completion report

Revised on 2026-12-25 after the owner's corrective pass, on branch `phase1/stage1a-m1`. **The owner accepted M1 on 2026-12-25, at `31105eb` with documents at `b021925`.** M2A is reported [separately](stage1a-m2a-report.md).

**Revision tested:** `31105ebb1104338eba12a54264bdc46cc22c63b8`, with a clean working tree, for the test suite, real browser, process tests and the comparison under "Latest timings". The other measurements are from `82b372993750b0406e98e062b0f9aee6f6c4581e`, before the concurrency correction.

## Summary

All 18 items of the corrective pass and the later concurrency correction are done: 258 tests pass, and a real browser, a headless run and a run killed part way all give the same century.

**Accepted by the owner on 2026-12-25:** the 2% same-sex couple rate as a configurable fixture value, the temporary second-parent adoption shortcut, the inspect, resume and cancel behaviour, keeping the exact date after a cancel, the existing rule for deaths, and upgrading older saves by copy. The rulings are in the [Stage 1A design](../superpowers/specs/2026-12-24-stage1a-ordinary-life-design.md), section 11.1.

**Speed is the main risk for M2.** At 100,000 people the timers alone take a median 12.1 s per simulated year, already the whole of the 12-second M2 budget. A throwaway experiment cut that to about 4.3 s with the same final timer state. See the [M2 proposal](../superpowers/specs/2026-12-25-m2-architecture-proposal.md).

## What changed

Each correction has regression tests that failed before the fix, except where the table says the behaviour was already right.

| # | Item | Result |
|---|---|---|
| 1 | Leftover log files | A log beside an empty slot is renamed `NAME.save-wal.kept-1`, never replayed or deleted. A log from another save is refused and both files are left alone. Work committed by a killed run is still recovered |
| 2 | Invalid bookmarks | Refused when made; ignored if already in the file |
| 3 | Bookmark identity | Each save file has its own permanent random identity. Bookmarks follow that, not the seed |
| 4 | Rule and calendar versions | Checked on every open, read-only pages included. The message names the version found and the one supported. An upgrade cannot get round it |
| 5 | World digest | Paging, caching, journal and diagnostic-log settings are out. Settings that change outcomes stay in |
| 6 | Cause published later | Appears once the viewing date reaches both the cause's publication and the connection's |
| 7 | Publishing an older event | **Found a bug.** Between identical events, an existing key could move to the older event. Keys now follow the order of publication |
| 8 | Returning to an earlier date | Later facts were already hidden. **Two leaks fixed:** the people list and overview showed current settlements, and some links silently returned to today |
| 9 | Public person IDs | Unchanged. Redesign recorded for M3, before births |
| 10, 11 | Interrupted runs | See below |
| 12 | Same-sex couples | 2%, saved with each world, region preset version 3 |
| 13 | Second-parent adoption | Kept, and labelled a temporary fixture shortcut in the code, the design and each event record |
| 14 | Birth spacing | See below |
| 18 | FP-27 and the Overseer case log | Remain M2 requirements |

A chosen date now includes everything the page dates that day. Before, an event later in the day was missing.

### Causes published later

Item 6 needed a way to say that a causal connection is public. It is now a separate disclosure from the cause itself, because linking a job change to an illness published later reveals that the illness already existed. Nothing in M1 publishes such connections yet.

Deaths are the exception. The confirmed table says a death names an illness only if it was already public, so a later disclosure does not add the name. The owner kept this exception.

## Interrupted advances

**Before this pass.** I killed a headless century after five seconds, then asked for one month:

| Step | World date |
|---|---|
| Century started, then killed | 2050-09-09 |
| "Advance one month" | **2126-01-01** |

The old code finished any interrupted run first, whatever the next request said. The page warned about it, but one month still authorized 75 years.

**Now** a new advance is refused until you choose:

| Option | Browser | Headless | Effect |
|---|---|---|---|
| Inspect | World page | `status NAME` | Shows the start, the date reached and the original target. Changes nothing |
| Resume | "Resume to 2126-01-01" | `resume NAME` | Finishes to the original target |
| Cancel the rest | "Cancel the rest and stay at …" | `cancel NAME` | Keeps the date reached and clears the target. A late retry of the cancelled request is refused |

In the real browser, one month after cancelling moved one month. A killed and resumed century matched an uninterrupted one.

- After a cancel, the clock keeps the exact date reached, so later months count from there, for example the 28th. Moving to the first of the month would mean simulating time you did not ask for.
- While a run is still active, every other process is refused (next section). Pause and stop remain M5.

## One process at a time

**The gap.** The database's own lock ends at every commit, and a long run commits many times. Between commits, another program could advance, resume or cancel the same world.

**Now** each command holds an operating-system lock on `NAME.save.lock`, beside the save, from start to finish.

| Situation | Result |
|---|---|
| Advance, resume or cancel while another process runs | Refused: "another window or program is advancing this world now" |
| Any other write between two commits, or a copy over the running world | Refused |
| Status or page during a run | Says a run is in progress and offers no controls. It is not called interrupted |
| Copying a running world to another name | Allowed. The copy is an interrupted world of its own |
| The running process is killed | The system drops the lock. The world can be resumed or cancelled at once |

The lock file means nothing by itself and stays in place. A command waits about half a second for a very short operation to finish before it is refused.

**Tested with real processes:**

- A run is paused exactly between two commits while separate processes try each command. All are refused and the world is unchanged.
- A killed run is resumed from another process, killed again and resumed again. It matches an uninterrupted run.
- `tools/ownership_stress.py` starts 125 commands in groups of five and kills some at random. The final world is sound and equal to one advanced to the same second undisturbed. It has passed four times, once on the final revision.

The full suite also exposed an older fault in the page server: a refusal could be lost because the form had not been read first. That is fixed, and a stalled form no longer holds up other requests.

## Families

| Seed | Couples | Same-sex | Second-parent adoptions | Other adoptions |
|---|---|---|---|---|
| 1 | 468 | 10 (2.1%) | 10 | 19 |
| 3 | 492 | 9 (1.8%) | 8 | 22 |
| 2026 | 479 | 7 (1.5%) | 7 | 23 |

The rate is `p_same_sex_partnership` in `config/prototype-values.json`. It shapes generated starting couples only and says nothing about how relationships form later. The same seed gives a different world than preset 2 did.

**Birth-spacing review.** The old check required 300 days between any one parent's children. The new one follows whoever was pregnant and runs on every generated world.

| Case | Rule now |
|---|---|
| Twins and other multiple births | One birth event, so no spacing. Two separate events on one day are an error |
| Half-siblings through the mother | Spacing applies |
| Half-siblings through the father | No spacing between different mothers |
| Adopted children and wards | Not counted |

For M3: 300 days is a fixture value and may be too strict after a premature birth. The engine also lets someone already pregnant conceive again. Nothing in M1 uses that path, but it must be settled before births are enabled.

## Verification

| Check | Result |
|---|---|
| Automated suite | 258 tests pass, up from 192. Line coverage 96% (branches not measured) |
| Real browser, headless Edge 159 | 30 checks pass, including 100 yearly clicks, a run in another program and the killed run |
| Browser century against headless century | Same world |
| Killed and resumed century against headless century | Same world |
| One skip, ten decades, 100 yearly commands | Same world |
| Save, copy, server restart, reopen | Same person, bookmark and date |
| World soundness checks at 100,000 | No failures |

The browser run clicks and types for real, but drop-down choices and the date field are set from script. Chrome and narrow screens were not tried. The only browser message was the expected refusal of an unconfirmed overwrite.

| Acceptance check | State |
|---|---|
| A01, A03, A06, A16 | Pass |
| A02 stepping, skipping, reopening | Passes; pause and stop are M5 |
| A04 duplicate requests | Repeats and stale pages are refused; multi-client handling is M5 |
| A13, A14 hidden facts and publication dates | Pass on synthetic private events; M1 produces none itself |
| A19 quiet people over a century | **Partial.** Timers fire at the expected rates; no autonomous behaviour exists yet |
| FP-27 Overseer case log | M2 requirement |

## Performance

**Configuration:** Intel Core Ultra 9 185H (22 logical processors, about one used), 32 GB, NVMe SSD, Windows 11, Python 3.14.10, SQLite 3.50.4, 256 MB database cache, 20,000-item pages of at most 30 days, seed 2026, diagnostic log off. Timed runs were made one at a time.

### 100,000 people, one simulated year

| Measure | M1 timers | Legacy adaptive |
|---|---|---|
| Three runs | 12.7, 11.8, 12.1 s | 25.0, 25.1, 24.6 s |
| **Median, worst** | **12.1, 12.7 s** | **25.0, 25.1 s** |
| Items processed | 326,491 | 607,545 |
| Peak memory | 153 MB | 243 MB |
| Other processor activity | 1.2–2.7% | 1.2–1.7% |

These are different workloads, so the gap is not a speed-up. M1 timers do nothing yet when they fire.

The previous report gave a median of 11.5 s. To see whether this pass slowed the engine, I alternated the two commits:

| Commit | Three runs | Median |
|---|---|---|
| `161a7dc`, before | 12.3, 12.3, 12.2 s | 12.3 s |
| `82b3729`, now | 12.6, 12.4, 12.3 s | 12.4 s |

The difference is about 1%, within normal variation. The machine was slower than during the earlier session.

### Latest timings

After the concurrency correction the same benchmark was much slower, so I alternated the old and new code again:

| Commit | Three runs | Median |
|---|---|---|
| `82b3729`, before the lock | 16.8, 17.7, 17.9 s | 17.7 s |
| `31105eb`, now | 16.8, 16.6, 14.9 s | 16.6 s |

The lock did not slow the engine: the old code was just as slow. **The machine itself ran about 40% slower than earlier the same day, and I did not find out why.** The browser century also took longer, 37.4 s against 26.2 s. Benchmarks in seconds should therefore always include the reference code from the same session.

**Where the time goes:** about 1.3 million database statements a year, four for each item. In a profiled run of 19.7 s, firing timers took 9.7 s of which queueing the next one took 4.6 s; SQLite calls took 8.0 s. These overlap.

**Storage growth:** 12.2 MB in the first year, then 0.3–0.7 MB a year for four years.

### Test region, 2,000 people

| Measure | Result |
|---|---|
| Generation, three runs | 0.29–0.31 s |
| First year, three runs | 0.15–0.16 s |
| Century in one skip | 16.5 s |
| Century by decade | 17.1 s |
| Century in 100 yearly commands | 18.6 s |
| Century in the browser, 100 clicks | 26.2 s, slowest year 0.31 s |
| Save size, start and after a century | 1.68 MB, 2.96 MB |
| Peak memory | 38 MB |

With the diagnostic log on, a century's save reaches 68.4 MB. That run gave these timer figures, and the default counters matched it firing for firing:

| Measure over the century | Initiative | Chance |
|---|---|---|
| Firings, and expected | 406,231 / 405,822 | 200,384 / 200,132 |
| Per person, minimum, median, maximum | 156, 203, 250 | 65, 100, 144 |
| Mean days between, and configured | 178.9 / 180 | 361.0 / 365 |

## Existing test worlds

Save files moved to schema 3, for the save identity and the order of publication. An older world is refused with an explanation until you write an upgraded copy:

```powershell
py -3.14 -m origin upgrade OLD NEW
```

The old file is only read. I tested this on a copy of `saves/jay.save`; the original is untouched. An upgraded world keeps its old families. Its old bookmarks are not carried over, because they were tied to the seed.

## Remaining limitations

- Lives do not change after 2026. Profiles, lists and counts at a past date give no settlement or household.
- Upgrading is headless only.
- Kept logs are not listed on any page and are never cleaned up. A log is only useful beside the save it came from.
- A save file copied by hand, outside the program, keeps the original's identity, so a log from one could be accepted beside the other. Resolved in M2A.
- A log beside a save from before schema 3 can only be checked for structural damage.
- The soundness check after a killed run reads the whole save. Its cost at 100,000 people was not measured.
- Some damaged saves and oversized numbers give a generic error page.
- Pages do not forbid framing.
- Some queries scan whole tables and will slow at scale.
- Person IDs in page addresses show the order people were created, until M3.

| Deferred | To |
|---|---|
| Occupation filter, expanded performance diagnostics, FP-27 with the Overseer case log | M2 |
| Meaningful demographic trends, public person IDs, overlapping pregnancies, birth-spacing value | M3 |
| Pause and stop during a run, multi-client handling | M5 |

## Reproduce

```powershell
$env:PYTHONPATH = 'src'
py -3.14 -m origin.web                                            # http://127.0.0.1:8026/
py -3.14 -m origin new test --seed 2026
py -3.14 -m origin advance test --months 12                       # also: status, resume, cancel
py -3.14 -m unittest discover -s tests -t .
py -3.14 tools/browser_acceptance.py <empty folder>               # about 70 s
py -3.14 tools/ownership_stress.py <empty folder>                 # about 45 s
py -3.14 tools/m1_report.py <folder> timed                        # then: logged
py -3.14 -m origin.bench --size 100000 --workload events --out <folder> --disk NVMe      # three times
py -3.14 -m origin.bench --size 100000 --workload adaptive --out <folder> --disk NVMe    # three times
```
