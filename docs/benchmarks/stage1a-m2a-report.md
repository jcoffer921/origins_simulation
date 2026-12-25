# Stage 1A M2A report: scheduler and database

2026-12-25, branch `phase1/stage1a-m2a`, uncommitted, built on `b021925`. **Awaiting the owner's review. M2B is not authorized.**

## Summary

| Condition ([M2 proposal](../superpowers/specs/2026-12-25-m2-architecture-proposal.md), section 3) | Result |
|---|---|
| Median of 6 s or less for timers alone | **Undecided.** M2A took 5.4 s, but the M1 reference took 14.6 s, outside the 11.07–13.53 s the owner set. The timing does not count |
| Same outcomes and event order as M1 at fixed rates | Met: 2,000 people for a century and 100,000 for a year, IDs included |
| Page lengths, stepping, skipping and a kill at any commit give one world | Met |
| Tests for rate changes, simultaneous events, interruption and recovery | Met |
| Activity, longest waits and inactivity reported | Met, below |
| Experiments repeatable from the repository | Met: `tools/m2a_report.py` |
| Diverged saves never combine through a leftover log | Met |

## Timing

100,000 people, one simulated year, 326,491 items, alternating runs made one at a time on mains power. Nothing is scaled.

| Session | M1 reference (`31105eb`) | M2A | Background load |
|---|---|---|---|
| First | 14.2, 14.8, 14.2 s, median 14.2 s | 5.7, 5.4, 5.4 s, median 5.4 s | 12–14% |
| Final code | 14.6, 14.9, 13.7 s, median **14.6 s** | 5.4, 5.4, 5.6 s, median **5.4 s** | 11–15% |

| Median, first session | M1 | M2A |
|---|---|---|
| Peak memory | 152 MB | 138 MB |
| Save growth in the year | 12.2 MB | 1.2 MB |

With test rates that vary by age, one run in each session took 7.6 s and 6.8 s for 358,899 items. The six-second condition covers fixed rates only, but M2B will use varied ones.

### Why the machine is slow

| Suspect | Finding |
|---|---|
| **Background load today** | **A cause.** The EA app keeps about two processor cores busy: 11–15% of the machine, against 1–4% during the 12.3 s runs. Adding two busy cores of my own slowed a small database test by 18–46%, and four by 47–78% |
| Background load last night | Not the cause. The slow runs around 03:20 recorded only 2–5% |
| Battery and power mode | Unlikely. No change of power source is logged after 19:41 on 24 December, and the plan is Balanced with no saver |
| Heat | Not settled. Windows logged no processor limit, but temperatures cannot be read without administrator rights |
| Slow processor cores | Possible last night. The same small test takes about twice as long on this processor's efficiency cores. Today the reference spent 97% of its time on fast ones; last night this was not recorded |

So today's slowdown has a likely cause that can be removed, and last night's is still unexplained.

## What changed

- **Timers are stored once,** in their own table. Each keeps its place in the order of queued work, from the same numbers as before.
- **Pages work in memory.** Events, timers, levels and queue items are written once at the end of a page. Births, deaths and other commands still use the database directly, and the page is written out before each one.
- **Rates can follow circumstances.** A wait is drawn once. When the average changes, only the unused part is rescaled, in whole-number arithmetic.
- **Initiative is protected.** No circumstance can push anyone's average initiative wait past one year.
- **M1 worlds are refused** with an explanation and left unchanged. This was tried on a copy of `saves/jay.save`. Quarterly saves can still be upgraded.
- **Logs are matched to a save's history.** Every commit leaves a random mark and names the one before. A log is accepted only if the save stands at one of its commits or exactly where it began. Before this, a log from a hand-made copy was silently merged; three new tests showed it.

Checking a log while another process was writing could also fail falsely, about once in several hundred looks. M1 had the same fault. It is fixed.

**Only age changes a rate so far, and new worlds do not use it.** `age_rates` is empty, so everyone keeps the M1 averages. Work and need have no data until M2B, and choosing real values is a design decision.

## Activity

At 100,000 people after one year, with fixed rates:

| Firings per person | Minimum, median, maximum | Nobody yet |
|---|---|---|
| Initiative | 0, 2, 10 | 13,065 people (13%) |
| Chance | 0, 1, 8 | 36,683 people (37%) |

Initiative over a century, 2,000 people. The test rates multiply how often it comes by 0.5, 1, 1.5, 0.6 and 0.25:

| Age | Fixed: longest wait | Fixed: waits over 2 years | Test rates: longest wait | Test rates: waits over 2 years |
|---|---|---|---|---|
| 0–15 | 5.3 years | 179 of about 13,000 | 10.7 years | 676 of about 6,600 |
| 16–29 | 5.3 | 389 of 24,000 | 7.2 | 504 of 24,000 |
| 30–59 | 5.0 | 1,300 of 82,000 | 4.5 | 310 of 122,000 |
| 60–79 | 6.3 | 1,250 of 72,000 | 9.4 | 3,452 of 43,000 |
| 80 and over | 5.7 | 3,728 of 216,000 | 11.1 | 14,403 of 106,000 |

**The one-year limit on the average does not prevent long silences.** The oldest group sat exactly at that limit under the test rates, and about one wait in seven still passed two years. This bears on the open decision about a hard limit on a single wait. The group is large because nobody dies in this test region.

## Verification

| Check | Result |
|---|---|
| Automated suite | 294 tests pass; line coverage 96% |
| M1's own code against M2A | Every person, event, queue item and timer matches |
| Varied rates over a century, driven six ways | One world |
| Failure before each commit in turn, then reopening | Same world every time |
| 125 competing commands with random kills | Sound, and equal to an undisturbed world |
| Real browser, 100 yearly clicks | Passes |

## Limits

- In memory, rules reach only timers, levels, events and queued work. M2B's choices will need more, and their cost is unmeasured.
- A log beside a save from before schema 4 can still only be checked by identity.
- A write made outside a transaction leaves no mark. The engine makes none, but a log holding only such writes is refused.
- The timing tool records background load, not temperature or processor core.

## Reproduce

```powershell
py -3.14 tools/m2a_report.py same <empty folder>       # compares worlds
py -3.14 tools/m2a_report.py timed <empty folder>      # leave the computer alone meanwhile
py -3.14 tools/m2a_report.py activity <empty folder>
```
