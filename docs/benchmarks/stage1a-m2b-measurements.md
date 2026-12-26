# M2B measurements: timers with age rates B, and the job search

2026-12-25, tasks 1 and 2 of the [M2B plan](../superpowers/specs/2026-12-25-m2b-plan.md), under the owner's performance revision v1.1. The engine was unchanged since M2A when they ran. **Both tasks are complete, and their timings count.** The owner has accepted both and authorized the first step. **The estimates below are out of date: the first step now exists and has been measured. Start with [The Rust part in the project](#the-rust-part-in-the-project).** Earlier work is under [Preparing the first step](#preparing-the-first-step) and [Engine work for the first step](#engine-work-for-the-first-step).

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

## The first step after the owner's review

2026-12-25, working tree on `0691c56`, not committed. The owner approved the behaviour in direction, and the step is not accepted yet. **This section replaces the times in the next one.**

### Time

A session now counts only if the M1 reference is valid before and after the runs, so sessions 1 to 3 below do not count. This one does. On mains power, 100,000 people, 19,000 looks, in the order run:

| | Seconds |
|---|---|
| M1 reference: before, between rounds, after (window 11.07 to 13.53) | 13.40, 12.99, 12.10, 13.21. **All valid** |
| Year one | 14.14, 12.86, 12.52. Median **12.86** |
| Year two | 14.15, 12.63, 14.12. Median **14.12** |

- **The deciding time is 14.1 s, against the 10.0 s limit.** The fastest single year took 12.5 s. The 19.8 s of session 1 came from an unsteady computer.
- Full M2 would be about 16 s, against 12.0. That is an estimate: this time plus the 2.2 s projected earlier for the rest of M2.
- The other cases and the cost to existing work were not timed again.

**A century at 2,000 people takes 33.0 s,** without the browser and without generating the world. That is in the acceptable band of 30 to 60 s. The slowest year took 0.46 s, and the references around it were 12.02 and 12.75 s, both valid. The load is light in the later decades: nobody is born or dies in this step, so the last children leave school before year 30 and the people grow very old.

### The crash in year four

Children under 13 at the start had no beliefs, so the engine could not load them when they left school. They now get them on their thirteenth birthday, by a draw keyed to the person alone. A save made before this fix gives them on leaving school instead, with the same values.

**Other records later school leavers may lack:**

| Record | Found |
|---|---|
| Personality, needs, household means, school dates | Everyone living at the start has them |
| Aspirations | Children under 10 at the start never form any, because forming them is step B. Such a person can look for work, but no aspiration weighs in the choice |
| Effect of training on beliefs | Generated people carry it. Someone who finishes training during the simulation does not, until step B |
| **People born during the simulation** | **No personality and no beliefs, so they would fail in the same way at the end of school.** Nobody is born yet unless a test or command asks for it. Step A must add both, before births and school run together |

### Ten years with each year's load

Seed 2026. All three finish, with every check sound. Run beside other work, so the seconds are not timings.

| Year ten | 2,000 | 10,000 | 100,000 |
|---|---|---|---|
| Seekers at the end of the year | **19.2%** | **13.1%** | **7.7%** |
| Direct job changes | 1.0% | 1.0% | 5.3% |
| People in work, year one to ten | 826 to 597 | 4,120 to 3,661 | 41,895 to 41,021 |
| Empty posts, year one to ten | 21 to 250 | 124 to 583 | 1,257 to 2,131 |
| Left work | 93 | 456 | 4,674 |
| Finished school or training | 29 | 115 | 1,167 |
| Hired from no job | 79 | 437 | 4,622 |
| Stopped looking | 54 | 170 | 885 |
| Applications | 139 | 1,994 | 75,001 |
| Growth of the save, MB | 0.1 | 0.5 | 6.3 |
| Seconds, not a timing | 0.4 | 1.3 | 17.3, from 14.8 in year one |

- **Seekers and empty posts rise together, because they do not fit each other.** At 10,000 people in year ten, about three quarters of the empty posts had no seeker within reach who met the requirements. Most need training or an experienced or senior grade, and a post never lowers what it asks for.
- **Small benchmark worlds exaggerate it.** The benchmark splits its people over 20 separate areas, so 2,000 people means 100 in each. In the test region, where 2,000 people share one labour market, employment fell only from 758 to 736 under the same load. Seekers still rose to 16.8%.
- **Years get heavier at 100,000.** More notices stay open, so applications rise by 42% in ten years.
- **For step A:** jobs opening and closing may not be enough by themselves. A post that nobody nearby can fill probably has to change what it asks for, or train someone. That is a decision for the owner.

### One world

Repeated with the fix: 100,000 people for two years at four page limits and in steps, 10,000 people for **five years** in the simple and fast versions, and five kills at 100,000. One sound world each time.

## The first step, measured

2026-12-25, working tree on `aa5afa4`, not committed. The starting world, the simple version and the fast one are built. **The first step misses the 10.0 s limit in every run, so it goes to architectural review.** Work has stopped for the owner.

### Result

| | Result | Against |
|---|---|---|
| **A year at 19,000 looks** | **13.6 s in year one, 13.9 in year two at best; slower in every other run** | 8.9 s expected; limit 10.0 |
| Correctness | One world everywhere it was compared | Must match |
| Direct job changes, three seeds | 4.6 to 4.8% in year one, 5.7 to 5.8% in year two | 4 to 6% |
| **Seekers, of those working or looking** | **Average 5.8% in year one, 6.4 to 6.5% in year two; up to 7.2% after school ends** | 4 to 6% |
| Starting save | 288 MB, history included | Aim 250; investigate above 500 |
| Growth | 5.9 MB in year one, 5.0 in year two | Aim 25 |
| Engine memory | 448 MB; 463 in the heaviest case | Under 1 GB |

### Time

**The exact time is not settled, because the computer did not stay steady.** All raw times, in seconds. None is rescaled:

| Session | M1 reference | 19,000 looks, year one | Year two |
|---|---|---|---|
| 1 | 12.44, 13.02, 12.65, before the runs. Median 12.65, inside 11.07 to 13.53 | 13.63, 18.40, 19.22 | 13.91, 20.06, 19.82 |
| 2, a reference in each round | 19.72, 19.22, 25.93. **Not comparable** | 21.34, 24.36, 24.78 | 23.88, 23.49, 20.03 |
| 3, this case alone | 15.31, 23.82, 23.03. **Not comparable** | 20.92, 24.96, 22.60 | 25.36, 24.71, 25.57 |

- **None of these sessions counts** under the owner's later rule. Session 1 counted by the rule of that day, with a deciding time of 19.8 s. I did not trust that size: the same run, with identical results, went from 13.6 to 18.4 s within the session. M1 slowed as much in sessions 2 and 3, so the cause is the computer and not this code. I did not find out why it slowed.
- **The conclusion does not depend on it.** The fastest of nine runs is 3.6 s above the limit.
- The final figure is in [the section above](#the-first-step-after-the-owners-review).

**The other cases,** first round of session 1, the only one next to a valid reference. One run each, so differences below about 1 s mean little:

| | Year one | Year two | Direct changes | Applications, year one |
|---|---|---|---|---|
| Same world, no hiring | 6.3 | 6.1 | | |
| 11,000 looks | 11.6 | 12.0 | 3.1%, 3.8% | 45,300 |
| **19,000 looks** | **13.6** | **13.9** | 4.8%, 5.7% | 52,800 |
| 30,000 looks | 14.1 | 15.8 | 6.5%, 7.7% | 61,600 |
| 19,000, eight vacancies weighed | 13.8 | 15.1 | 5.5%, 6.8% | 78,700 |
| 19,000, cautious load of 6,000 departures | 14.9 | 15.3 | 6.5%, 7.8% | 59,000 |

- **Hiring costs about 7.5 s a year,** more than everything else together. It was projected at about 4.
- **Employed people's looks are not the main cost.** Seekers look 35,000 to 38,000 times a year, twice as often. Even at 11,000 employed looks the limit is missed.
- **Four stays better than eight.** Eight sends half as many applications again and moves direct changes above 6%.
- Every year had more than the 30,000 applications a standard year needs.

**Existing work against the revision before this step** is not settled either. On a world without working lives, before: 6.14, 6.51, 7.23, then 7.75, 7.77, 5.43 s. Now: 5.80, 8.38, 8.29, then 9.33, 8.23, 5.05 s. The medians say +27% and +6%, while the fastest runs say 7% faster. The 5% rule needs a steady computer.

### Where the time goes

Shares of a profiled year, not a timing:

| | About |
|---|---|
| Reading and writing SQLite, commits included | 40% |
| Keyed random draws, 1.16 million | 14% |
| Finding the best four | 11%, draws included |
| The rest: timers, hiring steps, ordering | 35% |

Already done: people are scored once for each kind of job, only for work they qualify for; ties are drawn only when they decide the last place; people are loaded together; Python's cycle collector rests during a page. That took a year from 15.3 to about 13.1 s before the rates were adjusted.

**Options for the review.** None is built, and the savings are estimates:

| Option | Might save | Cost |
|---|---|---|
| A. Keep short-lived hiring records in memory and save them as one block a page, instead of a row for each application and queue item | 1 to 1.5 s | More complex recovery; developer view needs a new reader |
| B. A compiled part for draws and scoring | 2 to 3 s | Ends "standard library only"; needs a build step and the owner's approval. The Python version stays as reference |
| C. A higher limit for the first step | | Full M2 was expected at 11.0 s with hiring at the old projection. It would now be about 16 |

I do not see A alone reaching 10.0 s. **My recommendation: first repeat the timing on a quiet computer, then try A and B together on a copy before choosing.** Looking less often is not a saving under the plan's rules.

### Balance

Shown before anything was timed. 100,000 people, all ages, seed 2026:

| A year | Last generated | Year one | Year two |
|---|---|---|---|
| Left work: lost, left or retired | 4,290 | 4,485 | 4,486 |
| Started looking | 5,381 | 5,362 | 5,182 |
| of them at once after a job | 1,289 | 1,441 | 1,406 |
| of them after school or training | 957 | 881 | 846 |
| **of them on their own initiative** | **3,135** | **3,040** | **2,930** |
| Hired from no job | 4,363 | 4,393 | 4,249 |
| Stopped looking | 873 | 823 | 902 |
| Moved directly | 1,912 | 1,990 | 2,364 |
| Looking at the end of the year | 2,537 | 2,788 | 2,927 |

- **Year one matches the last generated year:** hirings within 1% and direct moves within 4%, against the 25% allowed. Year two's direct moves are 24% higher.
- **Every seeker is accounted for.** About 105 of those hired each year had already stopped looking, and an application sent earlier succeeded.
- **Seekers still pass 6%.** Seeds 2027 and 2028 give the same. The number of posts is fixed until step A, while about 1,090 people finish school or training each year. Nothing was adjusted to hide it.

**What the load adds,** all of it labelled in the save:

- **Departures:** 3,600 people aged 18 to 64, by the approved rates, and about 890 others who work before or after those ages. My first version spread 3,600 over all ages, which held back retirements after 65 and filled the pool of seekers.
- **People finishing school or training,** on the dates their generated life gives. School does not run until step A.

| | Seekers, average in year one and two | Direct changes |
|---|---|---|
| Standard load | 5.8%, 6.5% | 4.8%, 5.7% |
| Exactly the approved rates, 3,294 departures | 5.9%, 6.7% | 4.5%, 5.3% |
| **Nobody finishes school** | 4.9%, **3.8%** | 4.8%, 6.0% |
| Cautious, 6,000 departures | 5.7%, 5.1% | 6.5%, **7.8%** |

An ordinary world in the first step has no such load, so it slowly runs out of seekers.

### Activity

At 19,000 looks, years one and two: 19,071 and 18,735 looks by employed people, 35,251 and 38,242 by seekers. 36 and 39 notices known at each look. 10,805 and 10,514 offers, 7,646 and 7,624 accepted, 890 and 833 withdrawn. 39,924 and 40,695 refusals, 2,265 and 1,564 of them significant. The average search lasts 5.3 months.

### Correctness

| Compared | Result |
|---|---|
| 100,000 people, two years: pages of 5,000, 20,000, 50,000 and 100,000 items, and steps of 45 days | One world |
| 10,000 people, two years: simple, fast, simple with short pages, and stepped | One world |
| 24 worlds of 2,000 people for a year, with up to 300 departures: simple, fast, and stepped with odd page lengths | One world each |
| 100,000 people, killed five times inside a page and resumed | One world |

- **A real fault was found and fixed.** Two people refused in the same second had their events numbered in the order they applied, but after a reload in the order of the save. A resumed run could therefore differ from an uninterrupted one. A test now covers it.
- **What the comparison cannot show:** the simple and fast versions share the hiring steps. They differ in how they store, search, score and batch. A mistake in a shared step would appear in both, so prepared cases test those.
- The simple version was not run at 100,000, where it would take far too long.

### What fills the 288 MB

| | MB |
|---|---|
| Knowledge between people | 52 |
| Relationships | 48 |
| Events and participants. Mostly benchmark filler | 75 |
| Psychology, traits, needs | 36 |
| **School, work and hiring, all tables** | **36** |
| The rest | 41 |

It was 261 MB before histories. **Proposed smaller records:** relationships as whole numbers save 26 MB, the ten psychology values 9 MB and codes for aspirations 3 MB. That gives about 250 MB. The first two change stored values slightly, so they need the owner's approval. Not built.

### Reproduce

```powershell
py -3.14 tools/m2b_first_step.py bases <empty folder>       # first
py -3.14 tools/m2b_first_step.py balance <same folder>      # also: same, killed, profile
py -3.14 tools/m2b_first_step.py decade <same folder>       # ten years at three sizes
py -3.14 tools/m2b_first_step.py deciding <same folder>     # timing; also: century, timed, existing
py -3.14 tools/m2b_lives.py rates                           # also: total, samples
```

## Performance experiment and minimum age

2026-12-25 and 26, on a copy outside the repository. The owner has since adopted (c) ([decisions](../superpowers/specs/2026-12-25-m2b-plan.md)). **No timing here counts:** the owner's rule asks for every M1 reference between 11.07 and 13.53 s, and each of two sessions had at least one that was slightly too fast.

| Session | M1 references, in order, in seconds |
|---|---|
| 1 | 11.74, **10.88**, 11.69, **11.03** |
| 2 | 11.17, **11.02**, 11.21, 11.55 |

It was not repeated a third time, because repeating until one passes would choose the result. No time was rescaled. The last session that counts gave the engine 14.12 s, so these figures probably flatter every version.

**Seconds for each year at 100,000 people and 19,000 looks.** Median of three runs, slower of years one and two:

| Version | Session 1 | Session 2 | Full M2, estimated | Memory |
|---|---|---|---|---|
| The engine as it is | 13.12 | 12.95 | 15.2 | 447 MB |
| (a) Short-lived records in memory | 12.30 | 12.26 | 14.5 | 454 MB |
| (b) Small Rust part | 10.70 | 10.56 | 12.8 | 443 MB |
| (c) Larger Rust part | 6.61 | 6.96 | 9.2 | 376 MB |

Full M2 is session 2 plus the 2.2 s projected earlier for the rest of M2, in Python. That part does not exist, so it is not measured.

**Proof before the experiment.** Over four seeds, 2.8 million draws, 2.8 million timer waits, 6 million logarithms and 1.2 million each of rescaling, whole division and rounding were equal bit for bit.

| Whole worlds compared | (a) | (b) | (c) |
|---|---|---|---|
| 100,000 people, two years, seed 2026 | Same | Same | Same |
| The same, seeds 2027 and 2028 | Not run | Not run | Same |
| 10,000 people, five and ten years | Same | Same | Same |
| Six seeds of 2,000 people, odd page lengths and steps | Same | Same | Same |
| 100,000 people, killed five times and resumed | One sound world | One sound world | One sound world |
| The project's 381 tests | **2 fail** | Pass | Pass, with one change |

- **(a)'s two failures are a real cost.** Someone copying or reading a world while it runs finds seekers with no next date, because those records are in the block. Every reader would have to put the block back first.
- **(c)'s changed test** cut the power by replacing a Python function that (c) no longer calls. It now cuts it while a page is being written.

| | New code | Adding a rule |
|---|---|---|
| (a) | 68 lines of Python and 37 changed | Once, in Python. A new kind of short-lived step is added to its list |
| (b) | About 300 lines of Rust (estimate), 57 of Python and 50 changed | Once, in Python, unless it affects draws or scoring. Then also in Rust |
| (c) | 1,248 lines of Rust, 232 of Python and 3 changed | In Python first, as the reference, then in Rust, then whole worlds are compared. A rule can stay in Python only, as births and deaths do, but runs slower |

Changing a number in the settings needs no Rust in any version. Most of what remains in (c) is SQLite.

**Costs of Rust:** a build step, a compiler for whoever builds it, and two libraries, pyo3 and blake2. Windows app control on this computer blocked the unsigned GNU compiler. It has not blocked the experiment's own unsigned part, but it could do so on a player's computer, so a release might need signing.

### Minimum working age

Nobody looks, applies or starts before their 16th birthday ([N-011](../npc-system.md#working-life-confirmed-2026-12-25)). In three new starting worlds of 100,000 people (seeds 2026 to 2028), no job, search or working state begins before 16. Before the fix, 132 jobs and 551 searches did.

The ten-year run, repeated with this rule. It replaces the earlier figures; it is about behaviour, not timing:

| Year ten | 2,000 people | 10,000 | 100,000 |
|---|---|---|---|
| Seekers | 20.1% | 12.5% | 7.6% |
| Direct changes | 0.33% | 0.93% | 5.42% |
| Working at the end | 593 | 3,650 | 41,036 |
| Empty posts | 255 | 597 | 2,107 |

## The Rust part in the project

2026-12-26, committed by the owner as `04ab677`. **Correctness is accepted, and the times pass.**

| Checked | Result |
|---|---|
| All 408 tests, with Python only and with the Rust part | Pass on both |
| 100,000 people, two years: four page limits, stepped, and Python only | One world |
| The same with seeds 2027 and 2028, Rust against Python | One world each |
| 10,000 people, five years: Rust, Python, simple, short pages, stepped | One world |
| Ten years at 2,000, 10,000 and 100,000 people, against yesterday's Python worlds | One world each |
| 2,000 people for a century, Rust against Python | One world |
| 100,000 people, killed five times, Rust and Python taking turns | One world |
| Six kills at fixed moments inside a Rust page, carried on by either version | One world each |
| An error at each of five steps, and a crash inside Rust | The page is rolled back whole |

### Time

At `04ab677`, unchanged, with the Rust part, on mains power and with the computer left alone. **Every session counts, and every limit passes.** The first reference, before the sessions, was 11.05 s. "Stricter" is the time multiplied by 12.3 and divided by the fastest reference, which the owner's rule asks for when a reference is faster than 11.07 s.

| Measured | Seconds | Stricter | Limit | M1 references |
|---|---|---|---|---|
| Year one, median of three, seeds 2026, 2027, 2028 | 6.24, 6.38, 6.02 | 7.04, 7.20, 6.79 | 9.3 | 11.67, 11.89, 11.47, 10.90 |
| Year two, the same | 6.66, **6.82**, 6.79 | 7.52, **7.70**, 7.66 | 9.3 | the same |
| Year ten, one run | **8.53** | Not needed | 9.3 | 11.39, 11.54 |
| 2,000 people for a century, one run | **21.4** | 24.1 | 60 | 11.00, 10.93 |

- **The deciding time is 6.8 s, or 7.7 s by the stricter rule.** The slowest single year of the nine runs took 7.07 s, or 7.98 s.
- **Year ten takes 32% longer than that session's year one,** 8.53 s against 6.44, and each year is slower than the one before. Applications rise 39%.
- Full M2 would be about 9.0 s, against 12.0: this time plus the 2.2 s projected earlier for the rest of M2. That is an estimate.

**Existing work:** a year without working lives, median of three. References 11.47, 11.59, 11.28 and 11.03 s.

| | Seconds | Runs | Against before |
|---|---|---|---|
| Before this step (`aa5afa4`) | 3.92 | 3.79, 4.15, 3.92 | |
| Now, with the Rust part | 2.75 | 2.76, 2.75, 2.58 | 30% faster |
| Now, Python only | 4.03 | 4.39, 4.03, 4.01 | 2.8% slower |

The last difference is within the 5% rule, but smaller than the spread between runs, so three runs cannot settle it exactly.

**An earlier attempt the same night does not count:** its references took 17 to 24 s while the computer was in use.

Sizes and activity do not depend on speed. The save starts at 289 MB and grows by 5.0 to 6.3 MB a year over ten years. Peak memory is 375 to 388 MB. Applications rise from 53,396 in year one to 74,278 in year ten, so later years take more work.

### The check at the start

The owner's reviewer found that Origin refused to run on Linux (glibc 2.39), in both versions. The check used averages near 2**52 to show the last bit of a logarithm, and Linux rounds some logarithms differently there. No timer has such an average.

It now uses the seven averages that timers really have. A logarithm that is off by one step in either direction passes, and a wait that differs by one second at any of them is refused. The new check has not been run on Linux itself.

**What remains:** a last-bit difference could still change a real wait by a second, but only if it falls almost exactly on a whole second. That is a few in a billion waits.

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
