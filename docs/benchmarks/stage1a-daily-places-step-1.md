# Stage 1A: daily places and times, step 1 (the rule)

2026-12-31. Built on Jay's order of that day, from the [plan](../superpowers/specs/2026-12-30-daily-places-and-times.md). **Changed the same day at his order: moments of different people no longer wait for each other, and shifts overlap so that the next one comes first. A draft: its numbers may change until he accepts step 2, so it is for test worlds only.** Python only. No player page, no way people act and no world result changed, and nothing is written to a save.

- **Everybody has one true day,** whoever is asked about first.
- **The library never held more than 10 people at 4 visits a year, and 12 at 6,** in three worlds over 20 years. That is a measurement, not a proof. The room has 12 places and today holds four people.
- **0.7% of public moments needed somebody to step out** of work or school: 217 of 31,266. Before his change it was 389. Four of them left a workplace with nobody.
- **Clinics are staffed day and night. Some stations are not,** because the job market leaves them too few people (section 5).
- One person's day takes 0.03 ms, everybody's 62 ms.

**To look at:** `py -3.14 -m origin.web --developer`, open a world, "Developer diagnostics", "Where people were". It shows ten people drawn by lot, a week in the library, and three workplaces on its Wednesday.

## 1. The library

Seeds 31, 32 and 33, 2,000 people, 2026 to 2045, every quarter hour it is open. The seeds were chosen before the first run.

| | 4 visits a year | 6 visits a year |
|---|---|---|
| Visits each adult really made, by world | 4.03, 3.72, 3.45 | 6.05, 5.58, 5.19 |
| **Most people at once, by world** | **9, 10, 10** | **12, 12, 12** |
| Busiest moment | Saturday, April 28, 2035, 12:15 | Thursday, April 19, 2035, 18:00 |
| More than four at once | 1.0 to 1.7% of the time | 3.9 to 6.4% |
| Nobody there | 36 to 41% | 24 to 28% |
| Average, weekdays 9 to 16; 17 to 18 | 0.5 to 0.8; 1.7 | 0.8 to 1.2; 2.6 |
| Average, Saturday 10 to 18 | 1.9 to 2.0 | 2.9 to 3.1 |

- **Two worlds stay below 4 visits,** because each person's habit is drawn once, and a tenth of the adults make most visits. By luck some worlds have fewer regulars.
- People go when they have time, so Saturday is fuller than a weekday evening. In the rough model everybody came after work, with up to 22 at once at the real figure.

## 2. Public moments

| Of 31,266 in the same three worlds | | |
|---|---|---|
| Somebody works there but was off, and came in for it | 2,330 | 7.5% |
| At a school on a day without school, so outside it | 853 | 2.7% |
| **Somebody had to step out of work or school** | **217** | **0.7%** |
| After 22:00, between grown people | 34 | 0.1% |
| Inside a business that was closed all day, mostly at weekends | 44 | 0.1% |

**Why somebody stepped out:**

| Reason | Moments |
|---|---|
| Their shifts, or the shop's hours, leave no common time. Usually one works early and the other late | 189 |
| One was at school or studying, the other at work | 28 |

[Every one of the 217](stage1a-daily-places-stepped-out.csv), with date, time, place, what they left and why. It names nobody.

## 3. Time

A world of 2,000 people after eight years, 60 dates, nothing else running.

| | Median | Slowest | Limit proposed |
|---|---|---|---|
| Reading the save, once | 12 ms | | |
| One person's day | 0.028 ms | 0.048 ms | 0.05 ms |
| The first person asked about on a date | 0.24 ms | | |
| Everybody's day | 62 ms | 110 ms, once in 60 | 100 ms |
| Everybody in the library on one day | 8 ms | 14 ms | 200 ms |

## 4. Checks

All in `tests/test_days.py` unless it says otherwise.

| Check | Result |
|---|---|
| The same day after stepping by odd hours instead of months, after a copy, and in a world made by either version (`tools/days_report.py same`) | Passed |
| The same whoever is asked about first, in shuffled order, and with one person in two moments | Passed |
| Saved order is kept between moments that share a person, and what follows comes after | Passed, whole world and by hand |
| Everybody in a public moment is there, the third person included | Passed |
| Nobody in two places, or faster than the way takes | Passed |
| A past day after ten more years | Passed |
| Somebody at work whenever a shop or restaurant is open | Passed. They are open 95% of their hours or more |
| The next shift is there before the last one leaves | Passed |
| Swapping everybody's sex and name; removing feelings, traits and beliefs | Changes nobody's day |
| The world is unchanged by asking | Passed |
| Older saves (schemas 6, 9, 10 and 11) | Work, on copies. Two saves from M1 have no workplaces and cannot be continued by the game either |

**Against real figures:** 90% of workers are at work on a weekday and 27% on a weekend day (87% and 29%). 17% have evening or night shifts (15%). The real figures are in the plan.

## 5. What looks wrong

- **Some stations stand empty.** Of all hours: 0%, 4%, 12%, 18%, 24% and 30% in the six stations. They have as few as 3 people, and the job market cuts posts without looking at shifts. The [jobs plan](../superpowers/specs/2026-12-31-finish-jobs.md) proposes a fix.
- **Small children are alone.** On a day at the end of 2027 in a test world, 77 of 105 children under 6 were home at some hour with nobody of 16 or over. No childcare exists in the simulation.
- **Nobody keeps holidays.** School, shops and the library are open on December 24 and 25 if it is a weekday or Saturday.
- **People are very regular.** Shifts never rotate, and there are no visits, walks or evenings out, so most free time is spent at home.
- **All pupils of a town go to its first school,** as in the small moments. Millbrook School 2 has teachers and no pupils.
- **The library has no staff.**
- **Drivers and cleaners are at their workplace all day,** because no save says where they are sent.
- **Second privacy check:** the draws use the internal number and the seed, as portraits do.

## 6. How it was measured

`py -3.14 tools/days_report.py library`, `timed` and `same`, each with an empty folder. `library` takes about a minute and a half.
