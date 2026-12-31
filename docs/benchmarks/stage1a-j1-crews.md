# Stage 1A: schedules and crews (J1)

2026-12-31. For new worlds only. **J1 is closed: Jay accepted it as of 7a164a4 (2026-12-31).** This report covers his last decisions for it. The report on the six changes is this file in b9baa91.

- **Four police posts now cover Millbrook's desk at all hours.** Before, four left it open 56 hours a week.
- **No station, school or clinic closed** in 20 worlds over 20 years.
- **The price is the patrol and consultations.** Whoever covers the desk or emergencies is not there for them.
- **Fewer closures mean slightly fewer lost jobs.** Job seekers and quiet lives barely change.
- **A school that never closes can still end up with no posts,** because no children are born yet ([more](#4-schools-without-posts)).

## What Jay decided (CONFIRMED, 2026-12-31)

| Decision | Built as |
|---|---|
| The six changes in b9baa91 are accepted | |
| Hours go to a workplace's services in their saved rank | For a new post and for a cut, the first service counts before any other. The world's settings say so |
| Schools and clinics never close through the yearly draw, like stations | They still shrink, have empty posts and run short |
| Workshops, shops and other places keep today's closing rule | Unchanged. J2 changes it |

## 1. Hours

| Who | Hours | A week |
|---|---|---|
| Offices | 9 AM to 5 PM, Monday to Friday. Some engineers, attorneys and project managers have flexible hours | 40 |
| Schools | 7:30 AM to 3:30 PM, on school days | 40 |
| Trades, cleaners, drivers | 7 AM to 3 PM. A third of warehouse posts work from 11 PM to 7 AM | 40 |
| Farms, bakers | 5 AM to 1 PM | 40 |
| Shops | 9 AM to 5 PM or noon to 8 PM, on any five days in a row | 40 |
| Restaurants | 7 AM to 3 PM or 3 PM to 11 PM, on any five days in a row | 40 |
| **Nurses, paramedics, most physicians; police and firefighters in Millbrook** | 7 AM to 7 PM or 7 PM to 7 AM. Three days on and three off, or every other day | 42 on average |
| **Other physicians, pharmacists** | 8 AM to 5 PM, Monday to Friday | 45 |
| **Police in Oakridge** | 7 AM to 4 PM, the next day 2 PM to 11 PM, then a day off | 42 on average |
| Firefighters in Oakridge, electricians, plumbers | 7 AM to 3 PM. On call every other week for firefighters, one week in four for the others | 40, and on call |

- Where one shift relieves another, the next one arrives 15 minutes early. That quarter of an hour is not in the table.
- Nobody has less than 11 hours between two shifts. That follows from the patterns; it is not a rule of its own.
- 14 to 16% of workers have evenings or nights. The real figure is 15%, and it was 9 to 11% before.
- Oakridge now has 600 people and Fairmont 300. Fairmont has the farms and no station.
- Clinics have office clerks at reception. The number of clerks in the county follows the same rule as before.

### The smallest crews

Test inputs, not staffing standards. "Posts" is the fewest that can cover it, if all are filled.

| Service | Where | When | At once | Posts |
|---|---|---|---|---|
| Police desk | Millbrook | Always | 1 officer | 4 |
| Police patrol | Millbrook | Always | 1 more officer | 4 |
| Police day desk | Oakridge | 7 AM to 11 PM | 1 officer | 3 |
| Fire crew | Millbrook | Always | 1 firefighter | 4 |
| Fire call-out | Oakridge | On call, always | 1 firefighter | 2 |
| Nursing care | Each clinic | Always | 1 nurse, better 2 | 4 |
| Emergency doctor, ambulance | One clinic for the county | Always | 1 physician, 1 paramedic | 4 each ([physicians get there with 5](#2-the-desk-first)) |
| Consultations, pharmacy, reception | Each clinic | Monday to Friday, 9 to 5 | 1 each | 1 each |
| Sales | Each business | Daily, 9 AM to 8 PM | 1 retail worker, better 2 | 3 |
| Emergency repairs | Each workshop | On call, always | 1 electrician, 1 plumber | 4 each |

## 2. The desk first

Hours a week that stay open if all posts are filled, for posts that get their hours one after another. `tools/crews_review.py hours` shows them.

| Posts | Police desk, before → now | Patrol | Both | Emergency doctor, before → now | Consultations | Both |
|---|---|---|---|---|---|---|
| 1 | 126 → 126 | 168 → 168 | 294 → 294 | 123 → 123 | 40 → 40 | 163 → 163 |
| 2 | 84 → 84 | 168 → 168 | 252 → 252 | 81 → 81 | 40 → 40 | 121 → 121 |
| **3** | 70 → **42** | 140 → 168 | 210 → 210 | 39 → 39 | 40 → 40 | 79 → 79 |
| **4** | 56 → **0** | 112 → 168 | 168 → 168 | 39 → **19.5** | 0 → 20 | 39 → **39.5** |
| 5 | 28 → 0 | 98 → 126 | 126 → 126 | 19.5 → 0 | 0 → 0 | 19.5 → 0 |
| 6 | 0 → 0 | 84 → 84 | 84 → 84 | 0 → 0 | 0 → 0 | 0 → 0 |
| 7 | 0 → 0 | 42 → 42 | 42 → 42 | 0 → 0 | 0 → 0 | 0 → 0 |
| 8 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |

- **The reviewer's two figures are right:** 0 hours with four police posts, 42 with three.
- **Four physicians still leave emergencies open for 19.5 hours; five cover them.** The first one gets 8 AM to 5 PM on weekdays, because that is 45 hours against 42 for the long shifts. The others cannot fill the rest exactly. With four, emergencies and consultations together are half an hour worse than before. Not changed: it would be another rule.
- **A cut from five police posts to four leaves the desk covered whenever five covered it.** Checked for every possible set of hours, and in 20 worlds over 20 years: six of the seven such cuts. In the seventh (seed 105), the desk was already open for 14 hours before the cut, and still was after it.
- **One thing can still open the desk with four posts or more: a post that stayed empty for two years is given up, and that rule does not look at hours.** It happened in 5 of the 20 worlds (101, 105, 108, 111 and 114) and left 14 to 42 hours a week open for half a year up to seven and a half years. Not changed.

## 3. What was not covered

Seeds 31, 32 and 33, 2,000 people, ten years, every tenth day. Percent of the hours needed, by day / by night, in b9baa91 → now. Empty posts count too. Bold: changed by 5 points or more.

| Service | Seed 31 | Seed 32 | Seed 33 |
|---|---|---|---|
| Police desk, Millbrook | 0 / 0 → 0 / 0 | **1 / 41 → 1 / 7** | 1 / 0 → 0 / 0 |
| Police patrol, Millbrook | 17 / 16 → 18 / 13 | **35 / 76 → 100 / 100** | 18 / 9 → 19 / 12 |
| Emergency doctor | **0 / 13 → 7 / 1** | 0 / 2 → 0 / 2 | **16 / 9 → 0 / 9** |
| Consultations, Millbrook | **0 → 8** | **45 → 50** | **12 → 35** |
| Ambulance | 5 / 1 → 5 / 1 | 5 / 7 → 5 / 8 | 0 / 11 → 0 / 11 |
| Police day desk, Oakridge | 13 / 15 → 13 / 15 | 11 / 13 → 11 / 13 | 1 / 1 → 1 / 1 |
| Fire crew, Millbrook | 0 / 0 → 0 / 0 | 1 / 5 → 1 / 5 | 0 / 19 → 0 / 19 |
| Fire call-out, Oakridge | 1 → 1 | 33 → 36 | 0 → 0 |
| Emergency repairs, Oakridge | 52 → 52 | 17 → 17 | 59 → 59 |
| Emergency repairs, Millbrook | 7 → 7 | 67 → 66 | 47 → 47 |
| Sales, worst town | 4 / 8 → 4 / 8 | 4 / 9 → 4 / 9 | 3 / 9 → 3 / 9 |

Nursing care and reception were never missing, pharmacy at most 2%.

- **Seed 32 has only four police posts in Millbrook.** They now sit at the desk, so there is no patrol at all.
- **Consultations wait more often in all three worlds.**

**Work after ten years.** "Before J1" is the older recipe.

| | Seed 31: before J1 / b9baa91 / now | Seed 32 | Seed 33 |
|---|---|---|---|
| In work | 901 / 904 / 909 | 819 / 838 / 854 | 861 / 869 / 869 |
| Looking for work | 70 / 69 / 66 | 127 / 124 / 110 | 88 / 75 / 75 |
| The same, of all working or looking | 7.2 / 7.1 / 6.8% | 13.4 / 12.9 / 11.4% | 9.3 / 7.9 / 7.9% |
| Posts, of which empty, now | 986, 77 | 912, 58 | 933, 64 |
| Jobs lost a year, for each 100 in work | 2.5 / 2.5 / 2.5 | 3.5 / 3.5 / 3.1 | 2.9 / 3.0 / 3.0 |
| No public change in ten years, ages 18 to 64 | 32.6 / 31.4 / 31.7% | 32.4 / 30.6 / 31.7% | 31.9 / 32.8 / 32.8% |
| Evenings or nights, of all in work | 10.7 / 14.7 / 14.7% | 9.3 / 14.5 / 15.2% | 11.1 / 15.3 / 15.3% |

### What fewer closures change

Seeds 101 to 120 over 20 years, each made twice: once with schools and clinics that may close, once without. Nothing else differs. Averages:

| | Schools and clinics may close | They never close | Difference |
|---|---|---|---|
| Workplaces closed, all 20 worlds | 187 | 165 | 22 fewer |
| **Jobs lost a year, for each 100 in work** | 2.96 | 2.82 | **0.15 fewer.** 12 worlds lower, 1 higher |
| Of them through a closure | 1.07 | 0.92 | 0.15 fewer |
| Looking for work, average over 20 years | 8.69% | 8.57% | 0.12 points lower |
| In work after 20 years | 843 | 850 | 6 more |
| No public change in 20 years, ages 18 to 64 | 13.0% | 13.2% | 0.2 points higher |

**The chance of closing was not raised to make up for it.**

## 4. Schools without posts

**By year 20, 5 of the 20 worlds have a school that is open in name but has no posts:** Fairmont's in 104, 108, 112, 114 and 115, and one of Millbrook's two in 108. In 109, Oakridge's had none for a year. No clinic or station ever fell to zero.

**The reason is that ordinary worlds have no births yet.** The need for teachers follows the number of children, and after 18 years nobody is under 18. All these schools lost their last post between years 17.9 and 19.6. This should end once births are switched on. Nothing was changed.

**Other places that a town lost for good, by the unchanged rule:** Oakridge's emergency repairs in 106, 110, 112 and 118, and Fairmont's shops in 103. Medical care no longer stops in any of the 20 worlds.

## 5. Time

**No gate fails.** The yearly work changed a little: a cut or a new post now weighs each service by itself, and schools and clinics stay to be reviewed. So 100,000 people were measured again. The slower year takes 8.44 s, against a limit of 12.0 s.

| Seconds a year, median | b9baa91 | Now |
|---|---|---|
| **100,000 people, with Rust,** year one, three runs in turn | 7.42 | 8.14 |
| Year two | 7.83 | **8.44** (8.05 to 8.62) |
| 2,000 people, with Rust, ten years, four runs | 0.162 | 0.170 |
| 2,000 people, Python only | 0.360 | 0.364 |

- **At 100,000 people that is about 0.6 to 0.7 s a year more,** 8 to 10%. The new runs also spread more, so the exact figure is uncertain. Memory (418 to 419 MB) and growth of the save did not change. At 2,000 people the difference is too small to tell from chance.
- The reference measurement (M1) gave 11.82 s before and 12.04 s after. Same computer and method as in b9baa91.

- J1 as a whole cost 0.2 to 0.3 s a year at 100,000 people when it was first built.
- Asking who covers what is separate. Only the developer review does it, never the running world.

## 6. Checks

| Check | Result |
|---|---|
| All tests, with Rust and with Python alone | With Rust: 1,176 tests in 70 files, all passed, none skipped. With Python alone: all passed but one, a picture check in the library, explained below |
| No station, school or clinic closes in seeds 101 to 120 over 20 years, all worlds sound, police minimum at the start | Passed: `tools/crews_review.py stations` |
| The same with the draw forced for every workplace | Passed: only those three kinds stay open |
| Copies of six older worlds, continued for three years with the code of b9baa91 and now, in both versions: two of Jay's, one from before J1, one of ff98f02 and two of b9baa91 | The same in every table, in days and in notices |
| A world of ff98f02 and one of b9baa91, in which a clinic closes | Go on as they did. Both kept as permanent tests |
| Same seed: in one step, in several, closed and reopened on the way, with Rust and with Python alone | The same world |

**One older test fails now and then, and still does:** `test_ten_minutes_of_visits` for the library lets visitors move by chance without a fixed seed. It failed in 4 of 21 runs with the code of b9baa91 too. Nothing in this work touches it.

**One picture check in the library failed once:** `test_what_is_in_front_of_her_stays_solid`, at one of the places it checks, in the last Python round with 14 test files at a time. It then passed 7 of 7 runs by itself and once with its whole file, and 6 of 6 with the code of b9baa91. The cause was not found. No file of the library was changed.

New worlds have recipe 17 and rules 16. No rule moved to Rust.

## 7. What is left out

- **A workplace cannot ask somebody to change shifts.** So a night post can stay empty beside a well-covered day.
- **People do not look at hours when they apply.** Holidays, illness and breaks do not exist.
- **"Trading 3" may be an office, and still has to sell from 9 to 8.** That ends with real places (J2).

## 8. For Jay to decide

| # | Question | Suggested |
|---|---|---|
| 1 | Is J1 closed? | **Yes** (CONFIRMED, 2026-12-31) |
| 2 | Should the first four physicians get long shifts, so that four cover emergencies around the clock? | **Later.** With five it already works. CONFIRMED: not now |
| 3 | Should giving up a post that stayed empty for two years look at hours too? | **Not now.** It opens the desk rarely, and J4 (extra shifts) touches the same problem. CONFIRMED: an open point for J4 |
