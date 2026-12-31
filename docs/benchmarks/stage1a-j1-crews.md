# Stage 1A: schedules and crews (J1)

2026-12-31. Built on Jay's order of that day, from his J1 handoff v1.0 and the [jobs plan](../superpowers/specs/2026-12-31-finish-jobs.md). **He accepted the hours and asked for six changes (CONFIRMED, 2026-12-31). They are built and await his review.** For new worlds only.

- **Every post has its own hours, saved with it.** They stay the same whoever holds the post, comes or goes.
- **Cuts and new posts look at hours.** The post whose hours are missed least goes. A new one gets hours that nobody covers.
- **Shortages happen, and stay.** Nobody is forced to work.
- **No station closes any more.** In 20 worlds over 20 years none did. Before the change, stations closed in 7 of them.
- **Four police posts do not yet cover Millbrook's desk,** even if all are filled ([why](#four-posts-do-not-cover-the-desk)). That needs Jay's decision.
- **Schools can leave a town for good, and in one world the only clinic was gone for half a year** ([list](#5-police-fire-and-what-towns-lose)). Nothing was changed there.

## What Jay decided, and what was done

| Decision (CONFIRMED, 2026-12-31) | Built as |
|---|---|
| 1. The hours are accepted | Unchanged |
| 2. Public safety never closes through the yearly draw | The draw no longer applies to stations. They still shrink, have empty posts and run short |
| 3. At least 4 police posts in Millbrook and 3 in Oakridge at the start | What is missing is added as ordinary empty posts with a notice out. Like every other post at the start, they count as the need the station begins with. They can be cut later |
| 4. Oakridge's firefighters are on call every other week | Saved with the service. Electricians and plumbers stay at one week in four |
| 5. Oakridge and Fairmont swap pictures in new worlds | Chosen by the saved version of the world's recipe (16). The files keep their names |
| 6. "Three nights on, three nights off" and "every other night" | In new worlds. Older ones keep their wording |

**To look at:** `py -3.14 tools/crews_review.py example bench-results/crews-review-2`, then open `week.html` there.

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

## 2. The smallest crews

Test inputs, not staffing standards. "Posts" is the fewest that can cover it, if all are filled.

| Service | Where | When | At once | Posts |
|---|---|---|---|---|
| Police desk | Millbrook | Always | 1 officer | 4 |
| Police patrol | Millbrook | Always | 1 more officer | 4 |
| Police day desk | Oakridge | 7 AM to 11 PM | 1 officer | 3 |
| Fire crew | Millbrook | Always | 1 firefighter | 4 |
| Fire call-out | Oakridge | On call, always | 1 firefighter | 2 |
| Nursing care | Each clinic | Always | 1 nurse, better 2 | 4 |
| Emergency doctor, ambulance | One clinic for the county | Always | 1 physician, 1 paramedic | 4 each |
| Consultations, pharmacy, reception | Each clinic | Monday to Friday, 9 to 5 | 1 each | 1 each |
| Sales | Each business | Daily, 9 AM to 8 PM | 1 retail worker, better 2 | 3 |
| Emergency repairs | Each workshop | On call, always | 1 electrician, 1 plumber | 4 each |

So Millbrook and Oakridge need 11 officers together. The three worlds start with 13, 7 and 15 police posts. Before the minimum, the second had 5.

### Four posts do not cover the desk

**The rule that gives posts their hours treats the desk and the patrol as equal.** Millbrook's third and fourth officers therefore get days that partly overlap with the first two, which helps the patrol and leaves the desk open.

| Police posts in Millbrook, all filled | Hours a week with nobody at the desk |
|---|---|
| 4 | 56, a third of the week |
| 5 | 28 |
| 6 or more | 0 |

Filling the desk first would cover it with four. That changes a rule, so it was not done. Of seeds 101 to 120, four begin with 4 or 5 posts in Millbrook: 102, 113, 114 and 120.

## 3. What was not covered

Seeds 31, 32 and 33, 2,000 people, ten years, every tenth day. Percent of the hours needed, by day / by night.

**The first version of this table was wrong for seed 31.** Oakridge's workshop closed after 5.1 years and its station after 6.1, and a closed workplace was left out of the count. Now a service counts as missing after its workplace closes, unless another one in the same town provides it. The other two seeds were not affected.

| Seed 31, Oakridge, before Jay's changes | As first reported | Corrected |
|---|---|---|
| Police day desk | 11 / 13 | **46 / 47** |
| Fire call-out | 51 | **70** |
| Emergency repairs | 6 | **52** |

**With Jay's changes:**

| Service | Seed 31 | Seed 32 | Seed 33 |
|---|---|---|---|
| **Police desk, Millbrook** | 0 / 0 | **1 / 41** (was 33 / 53) | 1 / 0 |
| **Police patrol, Millbrook** | 17 / 16 (was 1 / 13) | **35 / 76** (was 100 / 100) | 18 / 9 |
| Police day desk, Oakridge | 13 / 15 (was 46 / 47) | 11 / 13 | 1 / 1 |
| Fire crew, Millbrook | 0 / 0 | 1 / 5 | 0 / 19 |
| **Fire call-out, Oakridge** | 1 (was 70) | 33 (was 52) | 0 (was 10) |
| Emergency doctor | 0 / 13 | 0 / 2 | 16 / 9 |
| Ambulance | 5 / 1 | 5 / 7 | 0 / 11 |
| **Consultations** | 0 | **45** | 12 |
| **Emergency repairs, Oakridge** | **52** | 17 | **59** |
| **Emergency repairs, Millbrook** | 7 | **67** | 47 |
| Sales, worst town | 4 / 8 | 4 / 9 | 3 / 9 |

Nursing care and reception were never missing, and pharmacy at most 2%.

- **Seed 31: Millbrook's patrol got worse because Oakridge's station stayed.** When that one closed, Millbrook took over its posts.
- **Seed 32: nights at Millbrook's desk are still weak.** It begins with four posts, whose hours overlap as shown above. One officer also left after 5.7 years; that post was cut, and the next one was filled a year later.
- **Oakridge still has no workshop in seed 31 after year five.** Millbrook's took over its work, and nobody in Oakridge is on call.
- **Most other gaps still come from too few posts, not from empty ones.** The number of posts follows people's ages and does not know what a service needs.
- **When only one officer is there, the desk gets them.** That is why the patrol is missing more often.

## 4. Before and after

The same seeds, each world made once by the old recipe and once by the new one, after ten years.

| | Seed 31, before / now | Seed 32 | Seed 33 |
|---|---|---|---|
| In work | 901 / 904 | 819 / 838 | 861 / 869 |
| Looking for work | 70 / 69 | 127 / 124 | 88 / 75 |
| The same, of all working or looking | 7.2 / 7.1% | 13.4 / 12.9% | 9.3 / 7.9% |
| Posts, of which empty | 983, 82 / 983, 79 | 878, 59 / 895, 57 | 933, 72 / 933, 64 |
| Jobs lost a year, for each 100 in work | 2.5 / 2.5 | 3.5 / 3.5 | 2.9 / 3.0 |
| No public change in ten years, ages 18 to 64 | 32.6 / 31.4% | 32.4 / 30.6% | 31.9 / 32.8% |
| Evenings or nights, of all in work | 10.7 / 14.7% | 9.3 / 14.5% | 11.1 / 15.3% |
| Hours with nobody at Millbrook's station | 0 / 0% | 18 / 0% | 5 / 0% |

"Before" is the recipe from before J1. "Now" includes Jay's changes.

- **These are small differences between single worlds.** The new recipe also has clerks in clinics, so not every difference comes from hours.
- **844 posts were cut in the three worlds. 28 of those cuts took hours that nobody else covered.** In two of the 614 cuts of a held post, an empty post of the same kind stayed beside it, because its hours were missed more.
- Seed 32 already had many job seekers before.

## 5. Police, fire and what towns lose

Seeds 101 to 120 for 20 years. **No station closed.** Every world began with at least 4 police posts in Millbrook and 3 in Oakridge. The first version of J1, with the same seeds, lost Oakridge's station in 103, 106, 107 and 114, and Millbrook's in 105, 108 and 112.

Posts at the start, after 10 years and after 20 years, filled or not:

| Seed | Police, Millbrook | Police, Oakridge | Fire, Millbrook | Fire, Oakridge |
|---|---|---|---|---|
| 101 | 6, 5, 6 | 5, 6, 5 | 7, 6, 8 | 4, 4, 4 |
| 102 | 5, 6, 5 | 11, 8, 9 | 6, 6, 3 | 5, 4, 4 |
| 103 | 9, 8, 5 | 5, 6, 4 | 9, 9, 5 | 6, 7, 4 |
| 104 | 8, 8, 5 | 6, 6, 6 | 4, 3, 3 | 4, 4, 4 |
| 105 | 6, 5, 6 | 7, 7, 8 | 3, 3, 4 | 3, 3, 3 |
| 106 | 12, 8, 12 | 5, 6, 2 | 2, 1, 2 | 1, 1, 1 |
| 107 | 15, 11, 15 | 4, 4, 4 | 2, 1, 1 | 1, 1, 1 |
| 108 | 7, 5, 6 | 3, 4, 3 | 13, 8, 10 | 1, 1, 1 |
| 109 | 14, 14, 10 | 3, 5, 3 | 6, 5, 7 | 3, 5, 4 |
| 110 | 10, 9, 10 | 8, 6, 12 | 4, 3, 3 | 2, 1, 1 |
| 111 | 10, 7, 7 | 3, 3, 3 | 5, 3, 2 | 2, 1, 2 |
| 112 | 10, 10, 8 | 3, 1, 3 | 6, 7, 5 | 6, 4, 7 |
| 113 | 5, 5, 7 | 3, 4, 3 | 4, 4, 6 | 5, 5, 4 |
| 114 | 4, 4, 4 | 4, 4, 4 | 8, 8, 10 | 3, 3, 3 |
| 115 | 12, 10, 14 | 6, 8, 7 | 6, 7, 8 | 5, 5, 6 |
| 116 | 7, 7, 7 | 3, 3, 3 | 4, 4, 3 | 2, 2, 3 |
| 117 | 10, 10, 10 | 8, 7, 7 | 6, 6, 5 | 3, 2, 2 |
| 118 | 11, 10, 8 | 4, 5, 5 | 6, 5, 5 | 2, 2, 3 |
| 119 | 14, 14, 14 | 4, 3, 5 | 5, 5, 4 | 4, 3, 1 |
| 120 | 5, 4, 5 | 5, 4, 4 | 2, 2, 1 | 2, 2, 1 |

- **The minimum holds at the start only, as decided.** Oakridge falls to one police post in seed 112 after 10 years, and to two in seed 106 after 20.
- **Some towns begin with one firefighter,** who can be on call only every other week. There is no minimum for them.

### Services that ended because a workplace closed

187 workplaces closed in the 20 worlds. **None of these rules was changed.** Years since the start:

| Service | Where | When |
|---|---|---|
| **All medical care in the county** | Millbrook, seed 106 | Years 7.4 to 7.9. Its only clinic closed, and a new one opened half a year later |
| **Emergency repairs** | Oakridge, seeds 106, 110, 112 and 118 | From years 7.5, 1.1, 9.9 and 12.8, for good |
| **Shops** | Fairmont, seed 103 | From year 17.9, for good |

**Workplaces without a listed service leave towns too.** For good:

| Kind | Town and seed |
|---|---|
| **Schools** | Fairmont in 102, 112, 115 and 120. Oakridge in 105, 111 and 120 |
| Transportation | Fairmont in 102, 105, 109 and 114. Oakridge in 104, 108 and 120. Millbrook in 117 |
| Restaurants | Fairmont in 101, 105, 106 and 120 |
| Cleaning and maintenance | Fairmont in 102 and 117. Oakridge in 103 |

- **It is for good because another town takes over.** A new workplace opens in the same place only if no other of its kind is left in the county.
- **In seed 120 Millbrook has the only schools.** Children do not change schools in a way anybody sees, because the game does not save which school a child goes to.
- Kinds that exist only in one town, such as farms, government and law offices, come back after half a year. In seed 115 Millbrook's care office had closed shortly before year 20.

## 6. The week by hand

One clinic, one station and one shop from Monday, February 2, 2026, with the Sunday before and the Monday after. **It shows what the rule does, not how often it happens.**

| Place | What happens | Not covered |
|---|---|---|
| Millbrook clinic | The physician leaves on Wednesday at noon. Reception goes on. The weekend is closed as planned | Consultations, 21 hours |
| Oakridge station | One night post is empty and one officer is not qualified. One officer leaves and is replaced the same day. Another job ends at 2 AM, in the middle of a shift. The firefighter on call leaves on Friday | Desk 10 hours, patrol 101, call-out 60 |
| Fairmont shop | One can sell, two are better. On Sunday only the cleaner is there | Sales, 8 hours |

The page also shows whether Millbrook's officers could help Oakridge. That week they never could: both on duty are needed at home. Travel comes with J5.

## 7. Time and size

**No gate fails.** At 100,000 people the slower of the two years takes 7.80 s, against a limit of 12.0 s. This was measured with the first version of J1.

**100,000 people were not measured again,** because the yearly work did not change: a workplace is reviewed as before, and its kind is looked up only when the draw would close it. At 2,000 people, seed 33 for ten years, four runs of each in turn, the change is too small to tell from chance:

| Seconds a year, median | First version of J1 | With Jay's changes |
|---|---|---|
| With Rust | 0.206 | 0.191 |
| Python only | 0.424 | 0.434 |

**J1 against the code before it:**

| | Before J1 | First version of J1 |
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

## 8. Checks

| Check | Result |
|---|---|
| All tests, with Python alone and with Rust | Passed: 1,172 tests in 70 files on each, none skipped. One earlier Python round, with 20 test processes at once, had two files fail from overload; both passed alone and in a full repeat |
| The same world in one step, in several, closed and reopened on the way, in both versions | Passed |
| Copies of two of Jay's worlds, one made before J1 and two made by its first version (ff98f02), continued for three years with the old and the new code, in both versions | The same in every table, in days and in notices. None was migrated |
| A world of the first version, where a station closes, goes on as it did | Passed, and kept as a permanent test |
| No station closes in seeds 101 to 120 over 20 years, and each begins with the police minimum | Passed: `tools/crews_review.py stations`. The permanent tests check the rule itself, with the draw forced for every workplace, and the minimum in four worlds |
| Older worlds keep their town names, pictures and wording | Passed |
| A colleague who leaves changes nobody else's hours; hours cannot be changed or deleted | Passed |
| Nobody works after their job ends, in two places, or for two services at once | Passed |
| A past day after ten more years; the same whoever is asked about first | Passed |
| Notices give the hours of the post and no colleague's hours. No player page reads who is where | Passed |

**One mistake was found by measuring and fixed:** saved settings are sorted by name, so consultations got the only doctor before emergencies did. Services now have a saved rank.

**No rule moved to Rust.** The Rust part only had to be built again for the new rules version (15).

## 9. What looks wrong, or is left out

- **A workplace cannot ask somebody to change shifts.** So a night post can stay empty beside a well-covered day.
- **People do not look at hours when they apply.** The handoff leaves that out.
- **"Trading 3" may be an office, and still has to sell from 9 to 8.** That ends with real places (J2).
- Holidays, illness and breaks do not exist.
- The first handwritten theft case still gets its old world, so that its people fit.

## 10. For Jay to decide

| # | Question | Suggested |
|---|---|---|
| 1 | Are these changes accepted, and is J1 closed? | |
| 2 | Should Millbrook's posts fill the desk before the patrol? Then four officers are enough for it. New worlds only | **Yes.** Without it the minimum of four leaves the desk empty for a third of the week |
| 3 | May a town lose its last school, workshop or shop for good? | **Not schools.** The others can stay as they are until places are real (J2) |
| 4 | May the county be without any medical care for half a year when its only clinic closes? | **No:** treat clinics like stations |
