# M2B step A, part 3: results

2026-12-27. High school, further study by name, promotions and privacy fixes 1 to 5, as Jay ordered that day. **Accepted by Jay on 2026-12-27, with one change: [college needs graduation](#change-after-the-review-college).** Rules: [step A plan](../superpowers/specs/2026-12-26-m2b-step-a-plan.md), section 3, and [what the player sees](../superpowers/specs/2026-12-24-stage1a-ordinary-life-design.md), section 6.2. Household means and generated closures moved to part 5.

Every world here is an ordinary one, with nothing added. "Before" is commit `077f791`.

## Result

- **School reads as asked:** "Started high school", then "Graduated high school" or "Dropped out of high school". College, trade school and training programs name the field.
- **About 10% leave before 12 years:** 9.3% in ten years at 2,000 people and 10.5% at 10,000. It was 40%.
- **That change barely moves the job market.** Training places, seekers and posts stay about the same. Fewer young people have been hired by 25 to 27, because they leave school later.
- **People are promoted:** about 41 a year in the test region, or 4.6% of those in work. About one offer in ten is declined, in private.
- **Lives are less quiet** at every size, most of all from 18 to 29.
- **No private record can be read from the pages.** The removal test is now permanent.
- **Python and Rust give the same worlds.**

## Quiet lives

Percent with no public change in ten years, the middle of seeds 1 to 3. Work and school only.

| Age at the start | 2,000 generated | Before | Now | 10,000 generated | Before | Now |
|---|---|---|---|---|---|---|
| 0–5 | 0 | 0 | 0 | 0 | 0 | 0 |
| 6–17 | 0 | 14 | 0 | 0 | 12 | 0 |
| 18–29 | 13 | 24 | **17** | 13 | 31 | **21** |
| 30–44 | 27 | 39 | **36** | 30 | 48 | **46** |
| 45–64 | 26 | 30 | 31 | 29 | 35 | 33 |
| 65 and over | 73 | 70 | 71 | 73 | 75 | 75 |
| **18–64** | **24** | **31** | **30** | **25** | **38** | **34** |

- Changes for each person aged 18 to 64: 1.9 to 2.0 at 2,000 people, against 1.7 to 1.8 before. At 10,000: 1.6, against 1.3 to 1.4.
- **Ages 6 to 17 are not comparable with before.** The start of high school now counts as a change, and nearly every pupil has it within ten years.
- At 2,000 people the difference from 45 is chance: three seeds are few.

## The 10% rate

The same code at both rates, ten years. Averages of eight seeds at 2,000 people and four at 10,000. Everything else is the same, so this is the effect of the rate alone.

| | 2,000 at 39% | At 10% | 10,000 at 39% | At 10% |
|---|---|---|---|---|
| Left school in ten years | 259 | 259 | 1,122 | 1,114 |
| **Dropped out** | **39.7%** | **9.3%** | **43.9%** | **10.5%** |
| Training places a year | 35.6 | 35.8 | 600 | 600 |
| Training starts, ten years | 168 | 169 | 630 | 625 |
| Refused a place, ten years | 38 | 36 | 41 | 45 |
| In work at the start | 915 | 908 | 4,233 | 4,198 |
| In work after ten years | 881 | 869 | 3,756 | 3,718 |
| Seekers after ten years | 9.7% | 9.5% | 12.5% | 12.6% |
| Seekers under 22 | 33 | 27 | 168 | 150 |
| Posts | 939 | 926 | 4,138 | 4,110 |
| Ever hired, ages 25 to 27 | 55% | 51% | 80% | 77% |

The share who train did not change, because leaving early never decided it. People in work fall by about 1%.

## Promotions

- **When:** each time someone completes a whole year in the occupation, from the second on. Earlier jobs in the same work count.
- **The first year is spread.** In each month of it, over eight seeds of 2,000: 16, 14, 18, 30, 23, 30, 33, 45, 37, 38, 44, 36. The rise towards autumn has a likely cause: courses end in June, so many people start work in summer.
- **Each year on average:** 46, 56, 52, 46, 39, 36, 35, 31, 34, 41. The second year is highest and there is no pile-up at the start.
- **Declined:** 10.5% of offers at 2,000 people and 10.1% at 10,000.
- **Someone with many years behind them can rise quickly** after taking an initial post. Calla, below, does so after 11 weeks, because another whole year of police work was complete and she has far more than six.
- The senior grade still needs an open senior post.

## Privacy fixes

| # | Now |
|---|---|
| 1 | A notice shows "Apply by" and its date, and moves to the past notices on that date, cut or not. A notice from a workplace whose closure was announced says "This workplace is closing" |
| 2 | Event addresses are made from the date. The time of day cannot be worked out |
| 3 | Each kind of event lists the roles it may name. Anyone else is left out, and their page does not show it |
| 4 | Small moments have their own list, empty until M3. News never reads it |
| 5 | A small moment is never given as a cause |

**The permanent test** (`tests/test_private_records.py`) copies a world after four years, deletes or overwrites everything private, declined promotions and cuts included, and compares every page answer on two dates. It also checks that it would notice a leak, and that every new table is put on one side or the other.

Fixes 6 and 7 were built on 2026-12-28 ([report](stage1a-births-deaths-numbers.md)).

## Times

100,000 people, seed 2026, 2026-12-27, on mains power, with the Rust part.

- **This step adds about 0.3 s a year,** against its limit of 0.6 s. Year one took 6.6 s before and 6.9 s now, the middle of four runs each, taken in turn.
- **Year ten stays at or below the 9.4 s mark.** Three runs of ten years: 9.39 s in a session of ordinary speed, and 7.88 and 7.82 s in faster ones, which are 9.01 and 9.13 s by the stricter figure. The middle is 9.13 s. **The margin is small.**
- The save grows by about 0.3 MB more in the first year.
- One session was thrown away, because something else slowed the computer: the same old code took 13.4 s and then 8.7 s for year ten.
- At this size 2,095 people are promoted in the first year and 1,730 in the tenth.

## Three lives, as the player reads them

From one test world, seed 11, on 1 January 2036. Born, partnership and child lines are left out of Calla's.

**A child: Gisela Redfern, 19.** School: In college: social work.

- 2023-09-01 Started school
- 2031-09-01 Started high school
- 2035-06-29 Graduated high school
- 2035-09-03 Started college: social work

**A dropout: Vessa Nettleton, 26.** Job: Truck driver (experienced), Millbrook Depot 2.

- 2015-09-01 Started school
- 2023-09-01 Started high school
- 2026-06-30 Dropped out of high school. Reason unknown
- 2026-09-01 Started a training program: truck driving
- 2027-06-30 Finished a training program: truck driving
- 2031-04-15 Hired: Truck driver (initial), Millbrook Depot 2
- 2035-04-15 Promoted: Truck driver (experienced), Millbrook Depot 2

**Someone promoted: Calla Ironwell, 56.** Job: Police officer (experienced), Millbrook Station 1. The last part of a long page:

- 2018-08-10 Hired: Police officer (experienced), Fairmont Station 1
- 2030-07-19 Workplace announced that it will close: Fairmont Station 1, on 2030-09-17
- 2030-09-17 Lost a job: Fairmont Station 1. Related event
- 2031-08-13 Hired: Police officer (initial), Millbrook Station 1
- 2031-11-01 Promoted: Police officer (experienced), Millbrook Station 1

## Checks

- **Tests: 538 on Python and 538 with Rust, none failed or skipped.** There were 513 before.
- **Same worlds:** seven worlds compared after ten years, five of 2,000 people and two of 10,000. Python and Rust gave identical ones.
- The run in a real browser passed, a century included. It logged one "400 Bad Request", as it did before this step. I have not traced it.

## Older worlds

Worlds made before this step are refused with a reason and not changed (rules version 7). They still open with the version that made them.

## Change after the review: college

**CONFIRMED (Jay, 2026-12-27):** someone who dropped out may choose a trade school or a training program, not college, in generated histories too. This is rules version 8. Worlds of version 7 are refused with a reason and not changed.

The same seeds before and after, ten years, averages of six worlds of 2,000 people and two of 10,000:

| | 2,000 before | Now | 10,000 before | Now |
|---|---|---|---|---|
| Dropouts who trained (all worlds, of 143 and 241) | 90 | 90 | 131 | 131 |
| of them in college | 50 | **0** | 50 | **0** |
| Training starts | 167 | 168 | 634 | 634 |
| In work after ten years | 870 | 875 | 3,719 | 3,726 |
| Seekers after ten years | 9.7% | 9.4% | 12.9% | 12.5% |

As many dropouts train as before, in other courses, and the job market barely moves. With this change and the portraits, 554 tests pass on both versions, and three worlds compared after ten years are identical. The speed was not measured again.

## For Jay to decide (answered on 2026-12-27)

**Answers:** 1. No college after dropping out; in step B an adult may finish high school first. 2. The 10% stays as a first guess.

1. **Can someone who dropped out of high school go to college?** Today they can, by the rule from part 1. Of 663 dropouts in these worlds, 57% studied further and 25% went to college. I recommend that they can choose trade school or a training program, and not college. It would need new worlds.
2. **Is 10% right for declined promotions?** It is my guess. So are the reasons that move it: household means, belief about work and aspirations.
