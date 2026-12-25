# M2B measurements: timers with age rates B, and the job search

2026-12-25, tasks 1 and 2 of the [M2B plan](../superpowers/specs/2026-12-25-m2b-plan.md), under the owner's performance revision v1.1. The engine is unchanged since M2A. **Both tasks are complete, and their timings count.** Work has stopped for the owner's review.

## Result

Seconds for each simulated year at 100,000 people:

| | Expected before | Expected now | Cautious before | Cautious now | Limit |
|---|---|---|---|---|---|
| **First step** | 9.9 | **9.0** | 10.2 | **9.7** | Plan 9.3, review above 10.0 |
| **Full M2** | 12.3 | **11.2** | 12.6 | **11.8** | 12.0, comfortable up to 11.4 |

- **The expected first step is within plan.** This is still an estimate: only the timers and the job search are measured.
- **The number of applications decides it.** At four a look instead of one, the first step rises to 10.0 s and full M2 to about 12.1 s.
- **Sorting the notices saves nothing.** It chose the same vacancies, but was usually a little slower.
- **Time per person grows with population,** by 46% from 10,000 to 100,000 people. The rise from 100,000 to 200,000 comes from a page limit that can be changed.

## Conditions

| | |
|---|---|
| Machine | Intel Core Ultra 9 185H, 22 logical cores, 32 GB, NVMe, Windows 11, on mains power throughout |
| Software | Python 3.14.10, SQLite 3.50.4 |
| Revision | `0d859e2`, with the measurement tool changed and not yet committed. M1 reference from `31105eb` |
| Seeds | 2026 for the timers; 2026, 2027 and 2028 for the job search |
| **M1 reference** | **13.04, 12.72 and 12.80 s. Median 12.80, inside 11.07 to 13.53** |
| Background load | 1 to 3% for the timers. Mostly 1 to 4% for the job search, with single runs up to 12.7% in two of the 50-notice combinations |

## Task 1: M2A with age rates B

Three runs at each size, one year each:

| People | Seconds | Median microseconds a person | Against 10,000 | Against previous size | Firings | Work items a person |
|---|---|---|---|---|---|---|
| 10,000 | 0.37, 0.37, 0.34 | 36.8 | | | 30,719 | 3.35 |
| 50,000 | 2.37, 2.25, 2.18 | 45.0 | +22% | +22% | 154,772 | 3.39 |
| **100,000** | **5.41, 5.20, 5.38** | **53.8** | +46% | +20% | 308,896 | 3.39 |
| 200,000 | 14.35, 13.94, 13.33 | 69.7 | +89% | +30% | 615,443 | 3.38 |

CPU time at 100,000 was 4.59, 4.48 and 4.64 s.

**Every step passes the 10% limit, so I looked for the cause.** The work for each person hardly changes. One further run of each, in a throwaway script:

| Microseconds a person | 10,000 | 100,000 | 200,000 |
|---|---|---|---|
| As today, run twice | 38, 39 | 55, 54 | 66, 64 |
| Without the limit of 20,000 items on a page | 39 | 50 | 48 |
| Database cache of 1,500 MB instead of 256 | 38 | 56 | 66 |

- **The page limit explains the rise at 200,000.** A page ends at 30 days or 20,000 items. Large worlds reach the item limit first, so they write more often. Without it, 200,000 people cost no more each than 100,000.
- **About 30% between 10,000 and 100,000 is unexplained.** It is not the cache setting.
- **Raising the limit would save about 0.4 s at 100,000.** It is an engine setting, so I have not changed it. A stop request would wait slightly longer. The 10,000-person world came out identical either way; larger worlds were not compared.

**Activity is spread the same way at every size.** At 100,000:

| In one year | Initiative | Chance |
|---|---|---|
| Firings | 198,768 | 110,128 |
| For each person: least, median, most | 0, 2, 12 | 0, 1, 9 |
| People with none | 15.5% | 33.5% |

**Size at 100,000:**

| | Result | v1.1 |
|---|---|---|
| Peak memory | 140 MB; 425 MB when the world is also generated | Under 1 GB is ideal |
| Growth in the year | 1.3 MB | Aim 25 MB |
| Starting save | 323 MB | Aim 250 MB, investigate above 500 MB |

The save holds what people know about each other (108 MB), events and participants (91 MB), relationships (48 MB) and the rest (about 69 MB).

**Profile at 100,000** (6.7 s with the profiler on): running each firing 2.0 s, committing pages 1.7 s, writing pages 1.2 s, and the rest loading and ordering work.

## Task 2: the job search

Twenty regions of 5,000 people, 52,000 of them aged 18 to 64. Each run settled for three years before the measured one. Times include choosing, weighing, applying, ranking, offers, answers, withdrawals and saving. The three times are for the three seeds.

| Notices | Weighed | Applications a look: asked, achieved | Unsorted, s | Sorted, s | Sorted median | Change from 1 a look |
|---|---|---|---|---|---|---|
| 25 | 4 | 1, 1.00 | 1.21, 1.30, 1.20 | 1.20, 1.34, 1.29 | **1.29** |  |
| 25 | 4 | 2, 2.00 | 1.29, 1.38, 1.27 | 1.34, 1.46, 1.45 | **1.45** | +0.16 |
| 25 | 4 | 4, 3.32 | 1.60, 1.75, 1.72 | 1.61, 1.79, 1.80 | **1.79** | +0.50 |
| 25 | 8 | 1, 1.00 | 1.39, 1.53, 1.42 | 1.47, 1.59, 1.50 | **1.50** |  |
| 25 | 8 | 2, 2.00 | 1.50, 1.61, 1.47 | 1.60, 1.68, 1.53 | **1.60** | +0.11 |
| 25 | 8 | 4, 3.56 | 1.92, 1.92, 1.79 | 1.98, 1.97, 1.84 | **1.97** | +0.47 |
| 50 | 4 | 1, 0.99 | 1.68, 1.75, 1.63 | 1.64, 1.77, 1.65 | **1.65** |  |
| 50 | 4 | 2, 2.00 | 1.63, 1.70, 1.65 | 1.71, 1.82, 1.72 | **1.72** | +0.07 |
| 50 | 4 | 4, 3.65 | 1.87, 2.04, 1.93 | 2.04, 2.00, 2.08 | **2.04** | +0.39 |
| 50 | 8 | 1, 1.00 | 2.47, 2.31, 2.29 | 2.46, 2.33, 2.30 | **2.33** |  |
| 50 | 8 | 2, 2.00 | 2.31, 2.27, 2.17 | 2.35, 2.34, 2.26 | **2.34** | +0.01 |
| 50 | 8 | 4, 3.93 | 2.73, 2.48, 2.49 | 2.65, 2.45, 2.52 | **2.52** | +0.20 |

**Sorted and unsorted searches made the same choices in all 36 pairs of runs,** and so did every later step.

**What more applications cost:**

- Going from one to two a look adds 0.2 s at 25 notices, and from one to four adds 0.5 s.
- Each extra application costs about 5 to 7 microseconds, against the 15 assumed before.
- Weighing eight instead of four adds 0.2 s at 25 notices and up to 0.7 s at 50.

**Why sorting does not help:** each person can take about 20 kinds of post, so looking up each kind takes as long as reading 25 notices. The simple search can stay.

**Profile** (25 notices, four weighed, one a look): keyed draws, weighing and finding the best four take most of the time. No single part stands out.

### Outcomes

Medians of the three seeds. The least and most are for any day in any run.

| Notices | Weighed | A look | Notices seen | Applications | Refused | Searches: mean months, over a year | Most open | Without a job, all regions | One region |
|---|---|---|---|---|---|---|---|---|---|
| 25 | 4 | 1 | 26 | 41,397 | 88% | 8.3, 20% | 7 | 5.3–5.5% | 4.9–5.9% |
| 25 | 4 | 2 | 22 | 71,481 | 94% | 7.4, 17% | 9 | 5.0–5.1% | 4.7–5.4% |
| 25 | 4 | 4 | 21 | 114,228 | 95% | 6.9, 15% | 11 | 4.9–5.1% | 4.7–5.4% |
| 25 | 8 | 1 | 27 | 41,952 | 88% | 8.2, 20% | 8 | 5.3–5.5% | 5.0–5.9% |
| 25 | 8 | 2 | 22 | 72,554 | 93% | 7.3, 17% | 10 | 5.0–5.2% | 4.7–5.5% |
| 25 | 8 | 4 | 22 | 122,892 | 94% | 6.8, 15% | 15 | 5.0–5.1% | 4.7–5.4% |
| 50 | 4 | 1 | 50 | 41,177 | 74% | 5.0, 8% | 8 | 5.4–5.6% | 4.9–6.1% |
| 50 | 4 | 2 | 42 | 67,167 | 82% | 4.4, 6% | 10 | 4.8–5.0% | 4.4–5.6% |
| 50 | 4 | 4 | 40 | 114,103 | 86% | 4.2, 6% | 12 | 4.7–4.9% | 4.3–5.3% |
| 50 | 8 | 1 | 52 | 43,089 | 75% | 5.2, 8% | 9 | 5.6–5.8% | 5.1–6.4% |
| 50 | 8 | 2 | 43 | 69,074 | 82% | 4.4, 6% | 10 | 4.9–5.1% | 4.4–5.6% |
| 50 | 8 | 4 | 40 | 122,617 | 86% | 4.1, 6% | 15 | 4.7–4.9% | 4.3–5.3% |

- **Seekers stayed between 4 and 6% in every run,** counted over all regions. Single regions reached 6.4% on some days, in two of the 50-notice combinations.
- **Nothing was removed or forced.** People and posts were counted after each run, and none were missing.
- **At most 3.3 to 3.9 applications a look** were possible when four were asked for, because people had already applied for some of the vacancies.
- **The average search is 7 to 8 months at 25 notices.** That counts completed searches only. Seekers divided by hirings gives 9.3 months. It is not yet near 12, so I propose no fix, but about one search in five lasts over a year.

### Balance

A year, for 100,000 people. Every departure opens one post and adds one seeker. A post left by someone changing jobs opens in turn.

| Notices | Weighed | A look | Looks: seekers, employed | Departures and openings | Knock-on openings | Hired: seekers, employed | Offers declined | Closed unfilled |
|---|---|---|---|---|---|---|---|---|
| 25 | 4 | 1 | 34,538, 10,991 | 3,600 | 940 | 3,582, 940 | 1,031 | 1,681 |
| 25 | 4 | 2 | 32,409, 10,997 | 3,600 | 644 | 3,581, 644 | 1,079 | 942 |
| 25 | 4 | 4 | 32,281, 10,996 | 3,600 | 595 | 3,574, 595 | 1,362 | 880 |
| 25 | 8 | 1 | 34,733, 10,994 | 3,600 | 946 | 3,556, 946 | 1,113 | 1,806 |
| 25 | 8 | 2 | 32,703, 10,996 | 3,600 | 708 | 3,586, 708 | 1,081 | 1,035 |
| 25 | 8 | 4 | 32,433, 10,997 | 3,600 | 603 | 3,572, 603 | 1,493 | 953 |
| 50 | 4 | 1 | 34,302, 10,982 | 6,600 | 1,543 | 6,588, 1,543 | 2,360 | 3,881 |
| 50 | 4 | 2 | 30,047, 10,992 | 6,600 | 1,117 | 6,590, 1,117 | 2,757 | 2,206 |
| 50 | 4 | 4 | 29,390, 10,991 | 6,600 | 962 | 6,593, 962 | 3,625 | 1,935 |
| 50 | 8 | 1 | 35,308, 10,982 | 6,600 | 1,598 | 6,578, 1,598 | 2,499 | 4,377 |
| 50 | 8 | 2 | 30,629, 10,991 | 6,600 | 1,216 | 6,578, 1,216 | 2,745 | 2,401 |
| 50 | 8 | 4 | 29,228, 10,992 | 6,600 | 964 | 6,588, 964 | 3,796 | 1,825 |

**The schedule is 3,600 or 6,600 openings, not 6,000.** With 6,000, people saw about 43 notices, because posts also open in turn and unfilled ones are advertised again. I set the schedule to give 25 and 50.

## Estimates

| Part, in seconds | First step, expected | First step, cautious | Full M2, expected | Full M2, cautious | Source |
|---|---|---|---|---|---|
| Timers with rates B | 5.4 | 5.4 | 5.4 | 5.4 | **Measured** |
| Job search and applications | 1.3 | 1.8 | 1.3 | 1.8 | **Measured on the fixture** |
| Considering options at each firing | 1.3 | 1.3 | 1.3 | 1.3 | Projected |
| Loading aspirations | 0.4 | 0.4 | 0.4 | 0.4 | Projected |
| Recorded events | 0.3 | 0.3 | 1.5 | 1.5 | Projected |
| Significant refusals | 0.2 | 0.3 | in events | 0.1 | Projected |
| History | 0.1 | 0.1 | 0.3 | 0.3 | Projected |
| School, means, needs, beliefs | | | 0.8 | 0.8 | Projected |
| Leaving a job, rising a grade | | | 0.2 | 0.2 | Projected |
| **Total** | **9.0** | **9.7** | **11.2** | **11.8** | Rounded after adding |

- **Application load:** expected is 25 notices, four weighed and one application a look, about 41,000 a year. Cautious is 50 notices, four weighed and two a look, about 67,000 a year, using the slowest run.
- **Significant refusals** are now counted. If importance is spread evenly from 0 to 100, up to 39% of refusals could need their own event, at 16 microseconds each.

**First step for every combination,** from median sorted times:

| Notices | Weighed | 1 a look | 2 | 4 |
|---|---|---|---|---|
| 25 | 4 | 9.0 | 9.4 | 10.0 |
| 25 | 8 | 9.2 | 9.5 | 10.2 |
| 50 | 4 | 9.3 | 9.6 | 10.2 |
| 50 | 8 | 10.0 | 10.2 | 10.7 |

**Savings now supported by measurement:** 0.7 s in the timers, and about 0.4 s in the job search on the fixture. Sorting saves nothing.

**Not measured:**

- The job search inside the engine, with its checks, page memory and crash safety.
- Considering options, loading aspirations, history and recorded events.
- More attention during significant events (SIM-006).
- Year two, year ten, and the 2,000-person century.

**If full M2 still passes 12.0 s,** in the order of the plan:

1. Raise the page limit: about 0.4 s.
2. Fewer and larger commits, and records that are cheaper to write.
3. Hold aspirations and open notices in compact arrays.
4. Compiled parts, for bottlenecks a profile proves.
5. Several processor cores.

## Recommendations

| Subject | Recommendation |
|---|---|
| First step | Within plan. Its authorization is the owner's decision |
| Sorted notices | Drop them, and keep the simple search |
| Vacancies weighed | Keep four |
| Page limit | Test a higher one in the first step, comparing whole worlds |
| Significant refusals | At most one for each job search and aspiration. That would remove most of their cost |
| Hiring checkpoint | Decide whether its 6,000 openings include posts that open in turn. If not, people will see about 43 notices, not 25 |
| New posts | Add a rule in step A. Without one, job losses shrink the number of jobs every year |

## Limits of these results

- The job market is invented: who qualifies, how often employed people win, and how many posts go unfilled are my assumptions.
- The application loads are set for measuring. They do not show how many applications people will choose to send.
- The fixture has no school leavers, retirement or new posts.

## Earlier session, on battery: NOT COMPARABLE

Kept as a record and used in no estimate. The M1 reference was far outside its window.

| Run | People | Seconds |
|---|---|---|
| M1 reference | 100,000 | 47.59, 37.28, 49.97 |
| Rates B | 100,000 | 5.53, 19.60, 20.66 |
| Rates B | 10,000 | 1.72 |
| Rates B | 50,000 | 2.41 |
| Rates B | 200,000 | 52.64 |

That session also ran an older job market without timings. It is replaced by task 2, and its report is in the history at `0d859e2`.

## Reproduce

On mains power, with the computer left alone:

```powershell
py -3.14 tools/m2b_measure.py reference <empty folder>  # first: if it misses the window, stop
py -3.14 tools/m2b_measure.py timers <same folder>
py -3.14 tools/m2b_measure.py search <same folder>
```

The page and cache comparison came from a throwaway script that is not in the repository.
