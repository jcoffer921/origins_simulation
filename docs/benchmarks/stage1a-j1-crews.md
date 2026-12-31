# Stage 1A: schedules and crews (J1)

2026-12-31. Built on Jay's order of that day, from his J1 handoff v1.0 and the [jobs plan](../superpowers/specs/2026-12-31-finish-jobs.md). **Awaits his review.** For new worlds only.

- **Every post has its own hours, saved with it.** They stay the same whoever holds the post, comes or goes.
- **Cuts and new posts look at hours.** The post whose hours are missed least goes. A new one gets hours that nobody covers.
- **Shortages happen, and stay.** Nobody is forced to work, and no job was added to reach a number.
- **Work changed little:** as many jobs, job seekers and quiet lives as before, within what one world differs from another.
- **Too few police is the largest gap.** In one of three worlds Millbrook has two officers and never a patrol.

**To look at:** `py -3.14 tools/crews_review.py example bench-results/crews-review`, then open `week.html` there.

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
| Firefighters in Oakridge, electricians, plumbers | 7 AM to 3 PM, and on call one week in four | 40, and on call |

- Where one shift relieves another, the next one arrives 15 minutes early. That quarter of an hour is not in the table.
- Nobody has less than 11 hours between two shifts. That follows from the patterns; it is not a rule of its own.
- 14 to 16% of workers have evenings or nights. The real figure is 15%, and it was 9 to 11% before.
- Oakridge now has 600 people and Fairmont 300. Fairmont has the farms and no station.
- Clinics have office clerks at reception. The number of clerks in the county follows the same rule as before.

## 2. The smallest crews

Test inputs, not staffing standards. "Posts" is the fewest that can cover it, if all are filled.

| Service | Where | When | At once | Posts |
|---|---|---|---|---|
| Police desk | Millbrook | Always | 1 officer | 4 |
| Police patrol | Millbrook | Always | 1 more officer | 4 |
| Police day desk | Oakridge | 7 AM to 11 PM | 1 officer | 3 |
| Fire crew | Millbrook | Always | 1 firefighter | 4 |
| Fire call-out | Oakridge | On call, always | 1 firefighter | 4 |
| Nursing care | Each clinic | Always | 1 nurse, better 2 | 4 |
| Emergency doctor, ambulance | One clinic for the county | Always | 1 physician, 1 paramedic | 4 each |
| Consultations, pharmacy, reception | Each clinic | Monday to Friday, 9 to 5 | 1 each | 1 each |
| Sales | Each business | Daily, 9 AM to 8 PM | 1 retail worker, better 2 | 3 |
| Emergency repairs | Each workshop | On call, always | 1 electrician, 1 plumber | 4 each |

So Millbrook and Oakridge need 11 officers together. The three worlds start with 13, 5 and 15 police posts.

## 3. What was not covered

Seeds 31, 32 and 33, 2,000 people, ten years, every tenth day. Percent of the hours needed.

| Service | Seed 31, day / night | Seed 32 | Seed 33 |
|---|---|---|---|
| **Police desk, Millbrook** | 0 / 0 | **33 / 53** | 1 / 0 |
| **Police patrol, Millbrook** | 1 / 13 | **100 / 100** | 18 / 9 |
| Police day desk, Oakridge | 11 / 13 | 10 / 11 | 1 / 1 |
| Fire crew, Millbrook | 0 / 0 | 7 / 6 | 0 / 23 |
| **Fire call-out, Oakridge** | 51 | 52 | 10 |
| Emergency doctor | 0 / 13 | 0 / 2 | 16 / 9 |
| Ambulance | 5 / 1 | 13 / 8 | 0 / 11 |
| **Consultations** | 0 | **45** | 12 |

All three worlds together: nursing care and reception 0%, pharmacy 0.5%, sales 1 to 7%, emergency repairs on call 30% in Oakridge and 40% in Millbrook.

- **Most gaps come from too few posts, not from empty ones.** The number of posts follows people's ages, as before, and does not know what a service needs.
- **On call one week in four needs four people.** Oakridge often has two firefighters, so half the weeks have nobody.
- **When only one officer is there, the desk gets them.** That is why the patrol is missing more often.

## 4. Before and after

The same seeds, each world made once by the old recipe and once by the new one, after ten years.

| | Seed 31, before / now | Seed 32 | Seed 33 |
|---|---|---|---|
| In work | 901 / 904 | 819 / 841 | 861 / 864 |
| Looking for work | 70 / 67 | 127 / 123 | 88 / 79 |
| The same, of all working or looking | 7.2 / 6.9% | 13.4 / 12.8% | 9.3 / 8.4% |
| Posts, of which empty | 983, 82 / 984, 80 | 878, 59 / 895, 54 | 933, 72 / 929, 65 |
| Jobs lost a year, for each 100 in work | 2.5 / 2.5 | 3.5 / 3.5 | 2.9 / 3.0 |
| No public change in ten years, ages 18 to 64 | 32.6 / 31.6% | 32.4 / 31.1% | 31.9 / 33.1% |
| Hours with nobody at Millbrook's station | 0 / 0% | 18 / 0% | 5 / 0% |

- **These are small differences between single worlds.** The new recipe also has clerks in clinics, so not every difference comes from hours.
- **844 posts were cut in the three worlds. 27 of those cuts took hours that nobody else covered.** In two of the 605 cuts of a held post, an empty post of the same kind stayed beside it, because its hours were missed more.
- Seed 32 already had many job seekers before.

## 5. The week by hand

One clinic, one station and one shop from Monday, February 2, 2026, with the Sunday before and the Monday after. **It shows what the rule does, not how often it happens.**

| Place | What happens | Not covered |
|---|---|---|
| Millbrook clinic | The physician leaves on Wednesday at noon. Reception goes on. The weekend is closed as planned | Consultations, 21 hours |
| Oakridge station | One night post is empty and one officer is not qualified. One officer leaves and is replaced the same day. Another job ends at 2 AM, in the middle of a shift. The firefighter on call leaves on Friday | Desk 10 hours, patrol 101, call-out 60 |
| Fairmont shop | One can sell, two are better. On Sunday only the cleaner is there | Sales, 8 hours |

The page also shows whether Millbrook's officers could help Oakridge. That week they never could: both on duty are needed at home. Travel comes with J5.

## 6. Time and size

**No gate fails.** At 100,000 people the slower of the two years takes 7.80 s, against a limit of 12.0 s.

| | Before J1 | Now |
|---|---|---|
| **100,000 people, with Rust,** year one, median of three runs | 7.31 s | 7.53 s |
| Year two | 7.48 s | **7.80 s** |
| Most memory used | 409 to 413 MB | 417 to 419 MB |
| Save at the start | 294 MB | 295 MB |
| Growth, year one / two | 7.7 / 6.1 MB | 7.9 / 6.2 MB |
| **2,000 people, with Rust,** a year | 0.149 s | 0.156 s |
| 2,000 people, Python only, a year | 0.255 s | 0.258 s |
| Most memory used, 2,000 people | 45 to 46 MB | 46 MB |

- **J1 costs about 0.2 to 0.3 s a year at 100,000 people,** 3 to 4%. At 2,000 people it is too small to tell from chance.
- These worlds have the job market but no small moments between people. With them, a world of 2,000 takes 0.18 s a year with Rust and 0.39 s without, by the old recipe and by the new. An earlier Python-only round showed 0.41 and 0.47 s; a second did not repeat that difference.
- **Asking who covers what is separate.** One week for the 21 workplaces with services takes 0.16 to 0.25 s in a world of 2,000. Only the developer review asks it, never the running world. It was not measured at 100,000 people.
- **Later years were not measured at 100,000 people.** Year ten was slower than year two in earlier reports.

| How it was measured | |
|---|---|
| Code | 96d9c82, against the same with the uncommitted J1 changes. Rules 13 and 14, save version 11 and 12 |
| Computer | Intel Core Ultra 9 185H, 32 GB, Windows 11, on mains power, no other measurement or test running |
| Build | Python 3.14 with the optimized Rust part of each version, or `ORIGIN_ENGINE=python` |
| Worlds | Seed 2026. 100,000 people for two years, three runs of each, in turn. 2,000 people for ten years, three runs with Rust and eight without |
| Reference (M1) | 12.08 s before and 11.87 s after, inside the agreed window, so the result counts |

## 7. Checks

| Check | Result |
|---|---|
| All tests, with Python alone and with Rust | Passed: 1,165 tests in 70 files on each, none skipped |
| The same world in one step, in several, closed and reopened on the way, in both versions | Passed |
| Copies of two of Jay's worlds and one made with the code from before, continued for three years with the old and the new code | The same in every table, in days and in notices. Not migrated |
| A colleague who leaves changes nobody else's hours; hours cannot be changed or deleted | Passed |
| Nobody works after their job ends, in two places, or for two services at once | Passed |
| A past day after ten more years; the same whoever is asked about first | Passed |
| Notices give the hours of the post and no colleague's hours. No player page reads who is where | Passed |

**One mistake was found by measuring and fixed:** saved settings are sorted by name, so consultations got the only doctor before emergencies did. Services now have a saved rank.

**No rule moved to Rust.** The Rust part only had to be built again for the new rules version (14).

## 8. What looks wrong, or is left out

- **The town pictures no longer fit.** In new worlds Oakridge is suburban but still shows the farm and the covered bridge, and Fairmont is rural but shows the railway station.
- **A workplace cannot ask somebody to change shifts.** So a night post can stay empty beside a well-covered day.
- **People do not look at hours when they apply.** The handoff leaves that out.
- **"Trading 3" may be an office, and still has to sell from 9 to 8.** That ends with real places (J2).
- Holidays, illness and breaks do not exist.
- The first handwritten theft case still gets its old world, so that its people fit.

## 9. For Jay to decide

| # | Question | Suggested |
|---|---|---|
| 1 | Is J1 accepted, with these hours? | |
| 2 | Should each service have at least enough posts for its smallest crew in new worlds? It would add police posts in some worlds, and there may be too few qualified people | **Yes for the police desk,** the rest as it is |
| 3 | Should Oakridge's firefighters be on call every other week instead of one in four? | **Yes:** two people are then enough |
| 4 | Should the pictures of Oakridge and Fairmont change places in new worlds? | **Yes** |
| 5 | Is the wording on notices approved? Such as "7 PM to 7 AM the next day, three days on, three days off" and "7 AM to 3 PM, Monday to Friday, and on call one week in four" | |
