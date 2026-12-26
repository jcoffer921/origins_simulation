# M2B measurements: timers with age rates B, and the job search

2026-12-25, tasks 1 and 2 of the [M2B plan](../superpowers/specs/2026-12-25-m2b-plan.md), under the owner's performance revision v1.1. The engine was unchanged since M2A when they ran. **Both tasks are complete, and their timings count.** The owner has accepted both and authorized the first step. What was measured since then is under [Preparing the first step](#preparing-the-first-step) and, with the newest estimates, [Engine work for the first step](#engine-work-for-the-first-step).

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

## Preparing the first step

Measured later on 2026-12-25, after the owner accepted tasks 1 and 2. On mains power, M1 reference 12.69, 12.76 and 12.15 s: median **12.69, valid**. Background load was 1.4 to 4.2% for the reference and 0.5 to 2.6% for the look rates. It was not recorded for the page limit and scaling runs. The estimates above are from before this section.

### How often employed people look

Four weighed, one application a look, unsorted, seeds 2026 to 2028. Median outcomes; seconds are for the three seeds.

| Departures | Looks by employed people | Seconds | Median | Notices seen | Applications | Job changes | Of employed people | Refused | Mean search, months | Without a job |
|---|---|---|---|---|---|---|---|---|---|---|
| 3,600 | 11,000 | 1.30, 1.24, 1.22 | **1.24** | 26 | 41,397 | 940 | 1.9% | 88% | 8.3 | 5.3–5.5% |
| 3,600 | 22,000 | 1.70, 1.57, 1.57 | **1.57** | 30 | 47,199 | 1,896 | 3.8% | 88% | 7.9 | 5.1–5.3% |
| 3,600 | 55,000 | 3.07, 3.04, 2.88 | **3.04** | 42 | 68,814 | 4,728 | 9.5% | 88% | 8.2 | 5.3–5.5% |
| 6,000 | 11,000 | 1.64, 1.54, 1.60 | **1.60** | 46 | 41,415 | 1,391 | 2.8% | 77% | 5.5 | 5.4–5.6% |
| 6,000 | 22,000 | 2.19, 1.99, 2.06 | **2.06** | 52 | 47,667 | 2,819 | 5.7% | 76% | 5.4 | 5.3–5.5% |
| 6,000 | 55,000 | 3.83, 3.80, 3.79 | **3.80** | 69 | 68,491 | 6,989 | 14.1% | 77% | 5.5 | 5.4–5.6% |

- More job changes keep more posts empty at once, so each combination starts with its own number of empty posts, found by untimed trials. Seekers stayed between 4 and 6% overall. One region reached 6.3% on some days.
- Half the cost at 55,000 looks is reading the notices, because there are both more looks and more notices.

**First step and full M2, in seconds.** Only the timers and the fixture's job search are measured; the rest is projected. Recorded events are scaled with the number of hirings.

| Looks | First step, 3,600 departures | First step, 6,000 departures | Full M2, 3,600 departures |
|---|---|---|---|
| 11,000 | 8.6 | 9.2 | 10.8 |
| 22,000 | 9.0 | 9.8 | 11.1 |
| 55,000 | **10.6** | 11.8 | **12.8** |

### Page limit: raised from 20,000 to 50,000 items

**Whole worlds were identical,** so the owner's condition is met: 2,000 people for a century, and 100,000 for a year. So was a year at 200,000. At 2,000 people a page never holds 20,000 items, so I also ran that century with a limit of 500, which does cut pages. It matched too.

| People | Limit | Seconds | Median | Pages | Longest page, seconds |
|---|---|---|---|---|---|
| 100,000 | 20,000 | 5.00, 5.16, 5.25 | 5.16 | 18 | 0.35–0.38 |
| 100,000 | **50,000** | 4.55, 4.92, 4.79 | **4.79** | 14 | 0.40–0.43 |
| 100,000 | 100,000 | 4.66, 4.95, 4.79 | 4.79 | 14 | 0.41–0.43 |
| 200,000 | 20,000 | 12.65, 12.84, 12.76 | 12.76 | 35 | 0.47–0.52 |
| 200,000 | **50,000** | 9.66, 9.71, 9.81 | **9.71** | 15 | 0.81–0.82 |
| 200,000 | 100,000 | 9.38, 9.45, 9.41 | 9.41 | 14 | 0.82–0.84 |

- **Stopping:** a stop takes effect at the end of a page, so the longest page is the longest wait. It rises by about 0.05 s at 100,000 people and 0.3 s at 200,000.
- 100,000 items would gain nothing more at 100,000 people.
- These worlds hold timers only. The comparison is repeated once hiring exists.

### The rise between 10,000 and 100,000 people

Microseconds a person, median of three runs each:

| | 10,000 | 100,000 | Rise |
|---|---|---|---|
| Limit of 20,000 items | 36.5 | 49.1 | 34% |
| Without that limit | 34.1 | 45.4 | 33% |
| Also without folding the log into the save during the run | 29.6 | 35.3 | 19% |

**About half of the remaining rise comes from SQLite folding its log into the save file.** It does so after almost every page, and a larger file makes that slower for each person. The page limit explains part of the original gap. The last 5.7 microseconds are spread over writing pages (2.2) and reading and ordering work (1.7), with little in any other part. I have not found their cause. Firing the timers costs the same at both sizes, and Python's memory cleanup plays no part.

**A possible saving:** folding the log in less often would save up to 1.0 s at 100,000 people. That figure leaves out the final folding when the save closes, and the log file would grow larger in between. Nothing is changed. It would need the crash tests first.

### What fills the 323 MB save

**Nearly all of it is invented filler from the benchmark generator, not the game's own data.** The generator makes 50,000 dead people as well, and gives everyone 10 empty events, 10 pieces of knowledge and 5 relationships. The real test region takes 1.4 MB for 2,000 people, which would be about 70 MB at 100,000.

| Record | MB today | MB if smaller | How |
|---|---|---|---|
| Knowledge, with its index | 108.0 | 31.6 | Short codes instead of repeated words, stored by observer |
| Relationships | 48.0 | 22.2 | Whole numbers instead of long decimals |
| Events | 41.4 | 24.8 | A code for the kind, and nothing for empty details |
| Participants | 33.9 | 22.0 | A code for the role |
| Index of causes | 15.4 | 0 | Only events that have a cause |
| Psychology | 14.9 | 5.5 | Whole numbers |
| Everything else | 61 | 61 | |
| **Total** | **323** | **167** | |

Sizes were measured by building each table both ways from the same data.

**History, for 80,000 adults with four jobs each:**

| | MB |
|---|---|
| One short row for each job | 8.6 |
| Separate events for being hired and leaving, as events are stored today | 52.3 |

**Proposal for the first step:**

1. Store generated jobs as one row each. Public history is read from those rows.
2. Index only events that have a cause.
3. Store knowledge with codes. No game rule uses that table yet.

That takes the benchmark save to about 231 MB, and to about 240 MB with job histories, inside the 250 MB aim. Workplaces, applications and aspirations come on top and are not yet known. The other three changes stay available. Whole numbers would slightly change stored values, so they are a rule change.

## Engine work for the first step

Measured on 2026-12-25 after the owner approved the history plan. On mains power, M1 reference 11.82, 11.52 and 11.63 s before the engine timings (median **11.63, valid**) and 12.30, 11.31 and 11.79 s before the look rates (median **11.79, valid**). Background load was 1.1 to 4.1% for the references and 0.6 to 4.5% for the look rates. **This section replaces the figures above where they differ.**

### Folding the log less often: adopted

A year at 100,000 people, three runs each. "Total" includes the final fold when the save closes.

| Fold after | Writing | Total, seconds | Median | Largest log | Reopening after a kill | Looking at the world during a run |
|---|---|---|---|---|---|---|
| 1,000 pages (before) | NORMAL | 4.60, 4.40, 4.42 | 4.42 | 17 MB | 0.84 s | 0.84 s |
| 4,000 | NORMAL | 4.44, 4.33, 4.32 | 4.33 | 32 MB | 0.89 s | 0.87 s |
| 16,000 | NORMAL | 3.93, 4.17, 3.75 | 3.93 | 79 MB | 1.06 s | 1.03 s |
| **16,000 (now)** | **FULL** | 3.92, 4.13, 3.81 | **3.92** | **79 MB** | **1.05 s** | 1.02 s |
| 64,000 | NORMAL | 3.69, 3.81, 3.63 | 3.69 | 210 MB | 1.60 s | 1.46 s |
| 64,000 | FULL | 3.81, 3.81, 3.64 | 3.81 | 210 MB | 1.62 s | 1.42 s |

- **It saves 0.5 s a year.** 64,000 pages would save another 0.1 s for nearly three times the log.
- **FULL writing was added with it.** Under NORMAL a power cut can lose every commit since the last fold, so rarer folding would lose more. FULL writes each commit to disk. That is safer than before, and costs nothing measurable at 100,000. Neither can lose work when only the program is killed.
- A century at 2,000 people takes 7.0 to 7.6 s, against 7.0 to 7.3 before. The log reaches 66 MB there.
- **Checks passed:** the existing crash, reopen, copied-save and competing-process tests, six new ones in `tests/test_folding.py`, and 25 rounds of real processes competing for one world while some were killed. The new ones cover kills before and after a fold, hand-made and saved copies with a large log, a log beside a copy that went its own way, and a killed run resumed to the same world. **A real power cut was not tested.**
- Whole worlds were identical for folds of 1,000, 4,000, 16,000 and 64,000 pages and for page limits of 500 to 100,000: 2,000 people for a century, and 100,000 and 200,000 for a year.

### Smaller records

| | MB before | MB now |
|---|---|---|
| Knowledge, with its index | 108.0 | 52.3 |
| Index of causes | 15.4 | 0 |
| **Whole benchmark save** | **323** | **251.5** |

- **Nothing is lost.** An upgraded save gives the same facts, texts, dates, confidences and causes, and the same fingerprint as before.
- Knowledge is larger than the 31.6 MB projected, because that figure turned confidences into whole numbers and dropped the row numbers. Both are kept.
- One row for each generated job is approved but not in the schema yet: a row points to a workplace, and workplaces arrive with the starting world. Measured on invented data, 320,000 jobs take 9.6 MB, against 53.0 MB as events. **That makes about 261 MB, slightly over the 250 MB aim** and far below the 500 MB at which to investigate. School, workplaces, applications and aspirations come on top.
- Saves from schema 4 need `python -m origin upgrade OLD NEW`, as with earlier versions.

### Page limit and scaling, repeated with the smaller records

| People | 20,000 items | 50,000 (now) | 100,000 |
|---|---|---|---|
| 100,000 | 4.82 s | **4.43** | 4.43 |
| 200,000 | 12.51 s | **9.47** | 9.16 |

Scaling, with the final fold included. "As before" folds after 1,000 pages:

| Microseconds a person | 10,000 | 50,000 | 100,000 | Rise |
|---|---|---|---|---|
| Folding as before | 35.7 | 43.1 | 45.1 | 26% |
| Not during the run | 33.5 | 35.1 | 37.2 | 11% |

The last 11% is still spread over writing pages and reading and ordering work, and I have not found its cause.

### How often employed people look: 11,000, 30,000 and 55,000

Four weighed, one application a look, unsorted, three seeds.

| Employed | Departures | Looks | Seconds | Median | Direct moves | Applications | Without a job, of those working or looking |
|---|---|---|---|---|---|---|---|
| 49,400 | 3,600 | 11,000 | 1.21, 1.27, 1.25 | 1.25 | 1.9% | 41,397 | 5.3–5.5% |
| 49,400 | 3,600 | **30,000** | 2.01, 1.92, 1.86 | **1.92** | **5.3%** | 51,977 | 5.1–5.3% |
| 49,400 | 3,600 | 55,000 | 2.94, 2.94, 2.99 | 2.94 | 9.6% | 68,814 | 5.3–5.5% |
| 49,400 | 6,000 | 30,000 | 2.45, 2.52, 2.45 | 2.45 | 7.9% | 52,160 | 5.2–5.4% |
| 38,260 | 3,600 | 23,000 | 1.63, 1.64, 1.50 | 1.63 | 6.1% | 41,574 | 5.3–5.6% |
| 38,260 | 3,600 | 30,000 | 1.77, 1.81, 1.87 | 1.81 | 7.8% | 45,880 | 5.3–5.6% |

The last two rows use the shares proposed in [M2B job mobility](../superpowers/specs/2026-12-25-m2b-job-mobility.md), where 22% of people aged 18 to 64 neither work nor look. Single regions reached 6.0% at 6,000 departures and 6.2% with those shares.

**Estimates in seconds.** Only the timers and the fixture's job search are measured; the rest is projected as before. The 0.5 s from folding is included.

| Case | First step | Full M2 |
|---|---|---|
| 49,400 employed, 30,000 looks, 3,600 departures | **8.9** | 11.0 |
| The same, 6,000 departures (cautious) | 9.7 | |
| 38,260 employed, 23,000 looks, 3,600 departures | 8.6 | |

The first step's own measurement on the real system replaces these.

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
py -3.14 tools/m2b_measure.py looks <same folder>
```

Pages, folding, scaling and record sizes:

```powershell
py -3.14 tools/m2b_engine.py bases <empty folder>       # first; then any of the others
py -3.14 tools/m2b_engine.py worlds <same folder>       # also: folding, pages, rise, sizes, records
```

The cache comparison of the first session came from a throwaway script that is not in the repository.
