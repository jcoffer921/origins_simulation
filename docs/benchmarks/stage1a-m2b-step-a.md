# M2B step A: results

2026-12-26, part 1 of the [step A plan](../superpowers/specs/2026-12-26-m2b-step-a-plan.md): school, training, first jobs, leaving work and the simple choice to retire. **Accepted by the owner on 2026-12-26. Year ten is within its limit, but part 1 costs more than its own limit ([times](#times)).** Every world here is an ordinary one, with nothing added.

## Result

- **Children now grow up.** All finish school, most train, and nearly all look for work. Before, no child ever got a job.
- **Lives are far less quiet, but still quieter than the generated past.** Of people aged 18 to 64, 36% have no public change in ten years at 100,000 people, and 44 to 45% at 2,000 and 10,000. The generated lives have 23 to 25%. In the first step it was 98 to 99%.
- **Three known gaps explain this:** no grade rises (part 3), no job losses (part 2), and a fixed number of posts (part 2). No rate was changed to hide it.
- **The test region will run short of jobs until part 2.** Its seekers go from 5% to 17% in ten years, because it has many children and no new posts.
- Python and Rust give the same world in every comparison.

## Quiet lives

Percent with no public change in ten years. Generated is the last ten years before 2026, simulated the first ten after. The figures for 2,000 and 10,000 people are the middle of seeds 1 to 3, with the range in brackets. For 100,000 there is one seed, 2026.

| Age at the start | 2,000 generated | 2,000 simulated | 10,000 generated | 10,000 simulated | 100,000 generated | 100,000 simulated |
|---|---|---|---|---|---|---|
| 0–5 | 0 | 0 | 0 | 0 | 0 | 0 |
| 6–17 | 7 (5–8) | 13 (13–18) | 11 (9–12) | 12 (10–12) | 11 | 11 |
| 18–29 | 13 (13–15) | 39 (36–42) | 13 (13–15) | 39 (37–40) | 13 | 32 |
| 30–44 | 29 (26–33) | 50 (49–56) | 30 (29–30) | 57 (55–57) | 30 | 45 |
| 45–64 | 31 (25–31) | 44 (41–47) | 29 (27–29) | 38 (38–39) | 28 | 33 |
| 65 and over | 70 (70–75) | 76 (70–77) | 74 (72–74) | 75 (75–78) | 71 | 74 |
| **18–64** | **23 (23–27)** | **45 (44–49)** | **25 (24–26)** | **44 (43–45)** | **25** | **36** |

Changes for each person aged 18 to 64: about 2.0 to 2.2 generated, against 1.0 to 1.1 simulated at 2,000 and 10,000 people, and 1.3 at 100,000.

**Where the gap comes from,** from one world of 50,000 people. It had 25% generated and 39% simulated.

| Changes in ten years, for each person of 18–64 | Generated | Simulated | Arrives in |
|---|---|---|---|
| Rose in grade | 0.31 | 0 | Part 3 |
| Lost a job | 0.21 | 0 | Part 2 |
| Hired from no job | 0.57 | 0.40 | Part 2, partly |
| Moved to another job | 0.37 | 0.27 | Part 2, partly |
| Left a job | 0.37 | 0.36 | Built |
| Retired | 0.11 | 0.12 | Built |

- Counting neither grade rises nor losses, the generated lives would have 31% quiet people. Those two explain about 6 of the 14 points.
- The other 8 are fewer hirings and moves. Nobody loses a job, so fewer posts fall free, and no new ones open.
- Small settlements are quieter, because more of their empty posts have nobody nearby who is qualified.

**Over forty years,** 2 to 4% of people who are 18 to 64 at the start have no public change. Nobody is born or dies, so by year 20 no child is left at school, and by year 30 the world is running out of workers.

## Children

People aged 25 to 27 after ten years, beside those aged 25 when the world begins, in percent:

| | 2,000 generated | 2,000 simulated | 10,000 generated | 10,000 simulated | 100,000 generated | 100,000 simulated |
|---|---|---|---|---|---|---|
| Finished school | 100 | 100 | 100 | 100 | 100 | 100 |
| Began training | 63–79 | 58–73 | 58–63 | 55–59 | 60 | 58 |
| Completed training | 48–68 | 49–60 | 45–51 | 43–47 | 45 | 46 |
| Looked for work | 56–74 | 98–100 | 68–75 | 98–100 | 71 | 100 |
| **Hired at least once** | **79–95** | **28–60** | **92–95** | **68–71** | **92** | **65** |

- **Fewer get a job.** They compete for posts that only fall free when someone leaves or retires.
- More are recorded as looking, because the generator writes no search for someone hired at once.
- About 1,070 applications for training were refused in ten years at 100,000 people, against about 650 people starting each year.

## Seekers, open posts and people in work

Without anything added. Seekers are a share of people working or looking, of any age.

| | Start | Year 1 | Year 5 | Year 10 | Year 20 |
|---|---|---|---|---|---|
| **2,000 people** (seeds 1, 2, 3) | | | | | |
| In work | 741, 765, 775 | 742, 769, 778 | 741, 756, 764 | 734, 752, 762 | 692, 733, 745 |
| Seekers, % | 5.1, 5.4, 4.9 | 6.5, 5.3, 5.4 | 10.4, 9.6, 10.9 | **16.8, 16.8, 17.4** | 22.9, 19.5, 18.9 |
| Open posts | 22, 23, 23 | 21, 19, 20 | 22, 32, 34 | 29, 36, 36 | 71, 55, 53 |
| **10,000 people** (seeds 1, 2, 3) | | | | | |
| In work | 4,216, 4,193, 4,257 | 4,133, 4,104, 4,183 | 3,947, 3,931, 3,984 | 3,802, 3,807, 3,815 | 3,542, 3,567, 3,586 |
| Seekers, % | 6.1, 5.6, 5.7 | 9.0, 8.0, 7.5 | 12.0, 10.8, 10.2 | **12.4, 11.9, 11.7** | 11.4, 10.8, 10.9 |
| Open posts | 127, 124, 129 | 210, 213, 203 | 396, 386, 402 | 541, 510, 571 | 801, 750, 800 |
| **100,000 people** (seed 2026) | | | | | |
| In work | 42,260 | 42,363 | 42,044 | 41,608 | |
| Seekers aged 18–64, % | about 5 | 6.0 | 7.5 | **7.8** | |
| Open posts | 1,268 | 1,165 | 1,484 | 1,920 | |

- **Why the test region is worse:** it has about 60 children for each year of age under 4, but only about 11 people for each year from 16 to 19. In year one 4 to 13 people finish their education. In year ten 39 to 46 do, while 14 to 20 retire and the number of posts stays the same.
- **Why the 10,000 are worse than the 100,000:** they live in 20 small towns, where a post that needs training often has nobody qualified within reach.
- Seekers pass the 4 to 6% range at every size. Part 2 is meant to correct this, with posts that follow the ages of the people served ([job mobility](../superpowers/specs/2026-12-25-m2b-job-mobility.md), section 5).

## The first year beside the last generated one

100,000 people, seed 2026 (acceptance HIST-11, within 25%):

| | Last generated year | First simulated year | |
|---|---|---|---|
| Finished school | 1,049 | 1,113 | +6% |
| Started training | 640 | 667 | +4% |
| Completed training | 548 | 534 | −3% |
| Left training early | 148 | 123 | −17% |
| Hired from no job | 4,396 | 3,473 | −21% |
| Moved | 1,917 | 1,857 | −3% |
| Left | 2,356 | 2,318 | −2% |
| Retired | 1,215 | 1,299 | +7% |
| Lost a job | 1,241 | 0 | Part 2 |

Everything built is within 25%. The seekers are slightly above their range, at 6.0%.

## Three lives as the player reads them

From one test world, seed 1, after 15 years. "Reason unknown" is what the page says.

### A child: Florian Dunmarrow, 11 at the start

```text
2014-09-20 Born (parent Florian Dunmarrow)
2021-09-01 Started school
2033-06-30 Finished school
2033-09-01 Started training: Mechanic
2035-06-29 Completed training: Mechanic
2035-10-18 Hired: Mechanic (initial), Millbrook Workshop 1
2037-06-05 Left job: Millbrook Workshop 1. Reason unknown
2037-06-05 Hired: Mechanic (initial), Millbrook Workshop 2
```

### Mid-career: Odile Saltmarch, 42 at the start

```text
2016-05-31 Rose in grade: senior
2023-07-14 Became partners (Ulric Saltmarch)
2025-10-02 Lost a job: Millbrook Depot 4. Reason unknown
           --- the world begins ---
2027-07-24 Hired: Transit operator (initial), Millbrook Depot 1
2031-08-17 Left job: Millbrook Depot 1. Reason unknown
2032-12-09 Hired: Transit operator (senior), Harbour Depot 1
2035-06-02 Left job: Harbour Depot 1. Reason unknown
2036-04-25 Hired: Transit operator (experienced), Harbour Depot 2
```

### Retiring: Lucan Merriweather, 65 at the start

```text
2022-03-20 Rose in grade: senior
           --- the world begins ---
2026-12-10 Left job: Millbrook Depot 3. Reason unknown
2027-05-02 Hired: Cleaner (experienced), Harbour Services 2
2029-05-19 Retired: Harbour Services 2
```

**Something that may look odd in play:** a person can leave a workplace and be hired there again months later. In the same world, Edric Juniper left Fernhollow Farm 1 in December 2034 and came back in December 2035. No rule forbids it, and the page gives no reason for either.

## Checks

| Check | Result |
|---|---|
| Automated tests | 471 pass in Python only and 471 with the Rust part |
| Whole worlds, Python against Rust, stepped, with short pages, and the simple version | One sound world each time, at 2,000 people for 12 years, 10,000 for 6, and 100,000 for 2 |
| A century at 2,000 people, seeds 2026, 1 and 5, both versions | The same worlds, and sound |
| Killed five times at 100,000 people and resumed, by Rust and Python in turn | One sound world |
| Job market read once in an advance | Yes, in both versions, checked by a test |
| Real browser, including a century one year at a time | Passes |

**A fault found on the way and fixed in both versions.** The browser's century stopped in year 65. Birthdays and first days at work both fall at midnight, so someone could start a job and retire in the same second, which the save refuses. Now nobody retires in the second their job begins. They think about it again on the next birthday. A test covers it.

## Rules that are simpler than they could be

- People out of work consider retiring at the same average rates as people in work. The owner decided that they may choose it, not how often.
- Whoever is refused by a course may try up to three.
- Adults do not return to training, and nobody works while training. The first is considered with step B. The second is OPEN.

## Times

100,000 people, 2026-12-26, on mains power with nothing else running, with the Rust part. The five M1 references took 11.42, 10.56, 10.53, 10.51 and 10.56 s. The computer was faster than the usual window, so a pass must also hold by the stricter figure (the result times 12.3 / 10.51).

| | Seconds | Stricter figure | Limit | |
|---|---|---|---|---|
| Year one, middle of three runs, seeds 2026, 2027, 2028 | 6.35, 6.36, 6.32 | 7.44 | 12.0 | Pass |
| Year two, the same | 6.76, 6.70, 6.70 | 7.91 | 12.0 | Pass |
| **Year ten, one run** | **8.02** | **9.39** | 12.0 | **Pass** |
| **What part 1 adds** | **0.77 in year one, 0.82 in year two** | 0.90, 0.96 | 0.5 | **Missed** |

**What part 1 adds** compares it with the version before it (5a38678) in the same session, seed 2026, three runs each. The older version had its benchmark load of departures and school leavers, and part 1 had about as many job losses added, so both did similar work. Middle times: 5.98 and 6.43 s before, 6.75 and 7.25 s after. The three rounds differed by 0.24 to 0.82 s, so the figure is rough. In processor time the difference is 0.8 s in both years.

**As the player runs it, with no losses added,** part 1 is 0.3 to 0.4 s slower than the older version with its load.

**Where it goes,** from a profile of one year, which is only a guide: no single rule. The largest parts are working out dates and ages (about 0.3 s), choosing courses (about 0.3 s) and loading more people one at a time (about 0.2 s). These overlap.

**Year ten** is 27% slower than year one. Empty posts are advertised again and again: rounds with nobody hired go from 1,863 to 6,442 a year.

## Reproduce

```powershell
$env:PYTHONPATH = 'src'
py -3.14 tools/step_a.py quiet <empty folder>          # sections 2 to 4, at 2,000 and 10,000 people
py -3.14 tools/step_a.py forty <empty folder>
py -3.14 tools/m2b_first_step.py bases <empty folder>  # then, in the same folder: same, killed, decade, tenth, deciding
```

The figures for 50,000 people, and the quiet lives, children and first-year comparison at 100,000, came from throwaway scripts outside the repository.
