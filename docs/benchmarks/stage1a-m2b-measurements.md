# M2B measurements: timers with age rates B, and the job search

2026-12-25, tasks 1 and 2 of the [M2B plan](../superpowers/specs/2026-12-25-m2b-plan.md). Engine unchanged since M2A. **Incomplete: no timing here counts.** The laptop was on battery, and the M1 reference took 47.59 s instead of 11.07 to 13.53 s. Task 1 must be repeated on mains power, and task 2's timings have not been run. Results that do not depend on speed are below.

## Task 1: M2A with age rates B

On battery throughout, from 98% to 94%. Raw figures, nothing scaled:

| Run | People | Seconds | Microseconds a person | Background load |
|---|---|---|---|---|
| M1 reference | 100,000 | 47.59, 37.28, 49.97 | 476, 373, 500 | 3.0, 4.6, 3.3% |
| Rates B | 100,000 | 5.53, 19.60, 20.66 | 55, 196, 207 | 3.2, 2.7, 3.9% |
| Rates B | 10,000 | 1.72 | 172 | 6.9% |
| Rates B | 50,000 | 2.41 | 48 | 4.5% |
| Rates B | 200,000 | 52.64 | 263 | 3.9% |

The same work took between 5.5 and 20.7 s, so nothing can be said about time per person or how it grows. Background load was low; the processor was being held back.

**What does hold:**

| At 100,000 people | Result | Target |
|---|---|---|
| Firings a year with rates B | 308,896, against 308,000 calculated | |
| Peak memory in the yearly run | 140 MB | 1 GB |
| Growth in the year | 1.3 MB | 25 MB |
| **Starting save** | **323 MB** | **250 MB: already missed, before M2B adds anything** |

**Where the space goes:** what people know about each other 108 MB, events and their participants 91 MB, relationships 48 MB, everything else about 69 MB. This is the benchmark's invented content.

**Smaller records to consider first:** store the facts people know as numbered codes instead of text, and store relationship values as small whole numbers instead of decimals. I have not measured the savings. Both would change the schema, so they belong in the first step.

## Task 2: the job search

20 regions of 5,000 people, 2,600 job seekers, 34,000 looks a year at most, on invented people and notices. Each configuration settled for three years before the measured one.

**Sorted and unsorted searches made the same choices in all six configurations.** So did every later step: applications, offers and hirings.

| Applications for each seeker's look | 25 notices: 1 | 2 | 4 | 50 notices: 1 | 2 | 4 |
|---|---|---|---|---|---|---|
| Achieved | 1.00 | 1.99 | 3.67 | 1.01 | 1.99 | 3.68 |
| Notices actually open at each look | 31 | 28 | 27 | 83 | 64 | 58 |
| Applications a year | 38,710 | 69,548 | 122,258 | 36,388 | 65,279 | 113,239 |
| Median applicants for each notice | 3 | 7 | 12 | 1 | 3 | 5 |
| **Applications refused** | **81%** | **87%** | **92%** | 50% | 67% | 72% |
| Refusals in a completed search | 5 | 10 | 18 | 2 | 4 | 7 |
| Average search, months | 6.6 | 6.1 | 5.8 | 3.2 | 3.1 | 3.0 |
| Searches over a year | 13% | 12% | 10% | 2% | 2% | 2% |
| Most applications anyone has open | 7 | 9 | 12 | 7 | 9 | 12 |

- **The 50 case needs 12,000 vacancies a year instead of 6,000.** It also saw more than 50, because unfilled posts are advertised again.
- **The average search is the number of seekers divided by those hired in a year.** The median completed search is 2 to 4 months.
- **These depend on my invented job market,** above all on how often employed people win the job. They took 11 to 21% of hirings at 25 notices.

**The search is not near 12 months,** so no fix is proposed now. If employed people won half the jobs, it would be about 10 months. The fix I would then propose is fewer seekers at the start, 3 to 4% of working-age people instead of 5%.

## Balance

At 25 notices and one application a look, for 100,000 people:

| | A year |
|---|---|
| Seekers hired | 4,700 |
| School leavers joining the search, at most | 1,100 |
| **Job losses needed to keep the number of seekers steady** | **3,600, or about 7% of workers** |
| Vacancies planned | 6,000 |
| Vacancies from retirement and people changing jobs | 2,400 |
| **New posts needed each year** | **3,600, matching the posts lost** |

**Two gaps follow:**

1. **The first step would run out of seekers.** It has no job loss or school leaving, so 2,600 seekers would be hired within about seven months, and year two would look falsely light.
2. **Nothing in the plan opens new posts.** Without them, job losses in step A would shrink the number of jobs every year.

## Significant refusals

If importance is spread evenly from 0 to 100, about 39% of adults hold an aspiration of 70 or more, and most jobs are a step towards one of the 12.

| Applications a look | Refusals a year | Up to this many significant | Seconds |
|---|---|---|---|
| 1 | 31,400 | 12,000 | 0.2 |
| 2 | 60,800 | 24,000 | 0.4 |
| 4 | 112,000 | 44,000 | 0.7 |

Only about 14,500 of the 90,000 planned events are unused, so two or more applications a look would exceed the plan.

## Estimates

**The figures stay at 9.9 s for the first step and 12.3 s for full M2, because nothing timed can replace them.** No saving is proven yet, neither from rates B nor from sorted notices.

The plan allows for 40,000 applications a year. One a look gives 38,700, so that assumption holds. More would cost extra. At the earlier estimate of 15 microseconds each, which is not measured:

| Applications a look | Extra | First step, limit 10.0 | Full M2, limit 12.0 |
|---|---|---|---|
| 1 | 0 | 9.9 | 12.3 |
| 2 | 0.4 | 10.3 | 12.7 |
| 4 | 1.2 | 11.1 | 13.5 |

Significant refusals would come on top.

**If the total is still over 12.0 after valid timings,** in the order the plan sets:

1. Better algorithms: save applications in groups, and hold a round's applicants together instead of one row each.
2. Better memory use: keep aspirations and open notices in compact arrays.
3. Faster code for the slowest parts, once a profile shows them.
4. Several processor cores. Regions in this search never touch each other, so it could be split.

## Recommendations

| Gap | Recommendation |
|---|---|
| Seekers run out in the first step | For measuring only, let about 4,700 of the 6,000 scheduled vacancies come from the holder losing the job and starting to look. Vacancies and seekers then balance |
| No rule opens new posts | Add one to step A: workplaces also grow, at a rate set to match the posts lost |
| Too many significant refusals | At most one significant refusal for each job search and aspiration. That is about 2,000 events a year |
| Household word of mouth has no effect | Accept it for M2, and give it meaning in M3 with relationships |
| Starting save over target | Try the smaller records above before the first step adds more |

## Reproduce

```powershell
py -3.14 tools/m2b_measure.py outcomes <empty folder>   # about a minute, not for timing
py -3.14 tools/m2b_measure.py timers <empty folder>     # on mains power, leave the computer alone
py -3.14 tools/m2b_measure.py search <empty folder>     # likewise
```
