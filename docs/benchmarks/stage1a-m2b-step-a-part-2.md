# M2B step A, part 2: results

2026-12-26, part 2 of the [step A plan](../superpowers/specs/2026-12-26-m2b-step-a-plan.md): needs by age, new posts, cuts, closures, new workplaces, giving up posts, and the smoother age mix. **Built, and waiting for the owner's review.** The rule is in [needs by age](../superpowers/specs/2026-12-26-m2b-demand-by-age.md). Every world here is an ordinary one, with nothing added.

## Result

- **People now lose jobs for a real reason:** about 3 a year for each 100 in work, two thirds through cuts and one third through closures.
- **Lives are less quiet.** Of people aged 18 to 64, 32% have no public change in ten years in the test region and at 100,000 people, against 45% and 36% in part 1. The generated lives have 24 to 25%.
- **More young people find work.** In the test region, 54 to 59% of those aged 25 to 27 have been hired, against 28 to 60% in part 1.
- **The test region still runs short of jobs, though less than before.** Its seekers go from about 5% to 9–13% in ten years. In part 1 it was 17%.
- **When a workplace closes, others take over its work too slowly.** This is the main problem left, and it needs a decision ([closures](#closures)).
- **Part 2 costs about 1.7 s a year, against its limit of 0.4 s.** This is a rough figure ([times](#times)).
- Python and Rust give the same world in every comparison.

## Quiet lives

Percent with no public change in ten years, counting work and school only. News of a workplace is not counted. Generated is the last ten years before 2026, simulated the first ten after. For 2,000 and 10,000 people it is the middle of seeds 1 to 3. For 100,000 there is one seed, 2026.

| Age at the start | 2,000 generated | Part 1 | Part 2 | 10,000 generated | Part 1 | Part 2 | 100,000 generated | Part 1 | Part 2 |
|---|---|---|---|---|---|---|---|---|---|
| 0–5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 6–17 | 10 | 13 | 14 | 11 | 12 | 12 | 11 | 11 | 11 |
| 18–29 | 13 | 39 | 26 | 13 | 39 | 32 | 13 | 32 | 27 |
| 30–44 | 27 | 50 | 40 | 30 | 57 | 49 | 30 | 45 | 39 |
| 45–64 | 26 | 44 | 30 | 29 | 38 | 35 | 28 | 33 | 30 |
| 65 and over | 70 | 76 | 71 | 74 | 75 | 75 | 71 | 74 | 74 |
| **18–64** | **24** | **45** | **32** | **25** | **44** | **38** | **25** | **36** | **32** |

- **At 2,000 people the two parts are not the same worlds:** part 2 has the smoother age mix.
- Changes for each person aged 18 to 64: 2.0 to 2.1 generated, against 1.6 to 1.7 simulated at 2,000 people, 1.3 at 10,000 and 1.8 at 100,000.
- **Grade rises are the largest known gap.** They come in part 3.

## Children by 25

People aged 25 to 27 after ten years, beside those aged 25 when the world begins, in percent:

| | 2,000 generated | 2,000 simulated | 10,000 generated | 10,000 simulated | 100,000 generated | 100,000 simulated |
|---|---|---|---|---|---|---|
| Finished school | 100 | 100 | 100 | 100 | 100 | 100 |
| Began training | 56–72 | 56–68 | 58–63 | 55–59 | 60 | 58 |
| Completed training | 40–68 | 50–55 | 45–51 | 43–47 | 45 | 46 |
| Looked for work | 56–76 | 99–100 | 68–75 | 98–100 | 71 | 100 |
| **Hired at least once** | **84–96** | **54–59** | **92–95** | **74–79** | **92** | **76** |
| Hired, part 1 | | 28–60 | | 68–71 | | 65 |

There are only 25 generated people aged 25 in each world of 2,000, so those figures are rough.

## Posts, seekers and people in work

Seekers are a share of people working or looking, of any age. Three figures are seeds 1, 2 and 3.

| | Start | Year 5 | Year 10 |
|---|---|---|---|
| **2,000 people** | | | |
| Posts | 949, 979, 929 | 963, 945, 928 | 868, 968, 915 |
| In work | 922, 950, 902 | 905, 898, 869 | 831, 885, 868 |
| Seekers | 45, 61, 53 | 81, 85, 112 | 122, 83, 102 |
| Seekers, % | 4.7, 6.0, 5.5 | 8.2, 8.6, 11.4 | **12.8, 8.6, 10.5** |
| **10,000 people** | | | |
| Posts | 4,343, 4,317, 4,386 | 4,175, 4,083, 4,207 | 4,037, 3,995, 4,041 |
| In work | 4,216, 4,193, 4,257 | 3,854, 3,765, 3,842 | 3,685, 3,645, 3,659 |
| Seekers | 273, 250, 256 | 566, 551, 518 | 593, 554, 579 |
| Seekers, % | 6.1, 5.6, 5.7 | 12.8, 12.8, 11.9 | **13.9, 13.2, 13.7** |
| **100,000 people** (seed 2026) | | | |
| Posts | 43,528 | 43,576 | 43,868 |
| In work | 42,260 | 41,615 | 41,497 |
| Seekers | 2,543 | 3,247 | 3,344 |
| Seekers, % | 5.7 | 7.2 | **7.5** |

- **The test region does worse than the comparison before part 2 suggested,** which had 7.3% after ten years. That one had about half as many job losses and no pause after giving up a post. How much each of these matters was not measured, and nothing was tuned in answer.
- **The worlds of 10,000 are slightly worse than in part 1** (12% then). They are 20 separate towns of 500, where many empty posts have nobody qualified within reach. That is the subject of part 5.
- **Schools shrink, as expected before M3:** from 252 to 183 posts in ten years at 10,000 people, seed 1.

## Job losses

A year, for each 100 people in work, over ten years.

| | 2,000 (seeds 1, 2, 3) | 10,000 (seeds 1, 2, 3) | 100,000 |
|---|---|---|---|
| **All** | **3.2, 2.7, 3.0** | **2.9, 3.2, 2.9** | **3.2** |
| From cuts | 1.7, 1.8, 2.2 | 1.9, 1.9, 2.0 | 2.2 |
| From closures | 1.5, 0.9, 0.8 | 1.0, 1.4, 0.9 | 1.0 |
| Under 18 | too few | too few | 10.3 |
| 18–29 | 4.4, 3.7, 3.6 | 4.8, 5.0, 4.7 | 4.6 |
| 30–44 | 3.3, 2.5, 2.6 | 2.4, 3.0, 2.5 | 3.0 |
| 45–64 | 2.8, 2.2, 2.9 | 2.3, 2.5, 2.2 | 2.5 |
| 65 and over | 2.8, 3.7, 3.7 | 3.5, 3.8, 3.4 | 3.6 |

**Young people lose more jobs because whoever came last goes first.** Age is never read. Closures hit every age alike. The three lives below show how this can come round again for someone who starts over.

### How the drift was chosen

From the job loss rate alone, once, on 20 worlds that no table above uses: 16 of 2,000 people (seeds 101 to 116) and 4 of 10,000 (seeds 101 to 104), ten years each. The script printed nothing about employment or seekers.

| Drift each half-year | Lost for each 100 in work, 2,000 people | 10,000 people |
|---|---|---|
| 0.05 | 1.47 | 1.40 |
| 0.10 | 2.26 | 2.21 |
| 0.15 | 2.89 | 2.85 |
| **0.16, chosen** | **2.97** | **2.98** |
| 0.17 | 3.03 | 3.09 |
| 0.19 | 3.17 | 3.28 |

0.16 was picked between 0.15 and 0.17, and run itself only afterwards, by the tool below. The setting is now fixed. With it, what a workplace wants typically ends up within about 25% of its share, up or down.

## Empty posts

After ten years:

| | 2,000 (seeds 1, 2, 3) | 10,000 (seeds 1, 2, 3) | 100,000 |
|---|---|---|---|
| Empty now | 37, 83, 47 | 352, 350, 382 | 2,367 |
| Empty for over a year | 8, 12, 7 | 128, 131, 132 | 366 |
| Given up in ten years | 35, 44, 39 | 631, 592, 675 | 545 |
| Of those, the same occupation opened again there by year ten | 16, 15, 19 | 301, 280, 337 | 181 |
| Opened again within two years | 0, 0, 0 | 0, 0, 0 | 0 |

**Giving up a post still often only pauses it.** Of the posts given up more than two years before the end, 52 to 73% had been opened again. Rounds with nobody hired still grow, from 2,087 a year to 7,785 at 100,000 people. So giving up posts did not stop the growth that slows later years. Part 5 is meant to deal with posts nobody can fill.

## Closures

| Closed at least a year before the end | 2,000 (seeds 1, 2, 3) | 10,000 (seeds 1, 2, 3) | 100,000 |
|---|---|---|---|
| Workplaces | 4, 3, 3 | 26, 37, 23 | 229 |
| Posts they had | 83, 92, 75 | 340, 452, 302 | 4,027 |
| Posts gained a year later by others of their kind within reach | 12, 14, 39 | 206, 219, 121 | 1,873 |

- **Most of the need is not taken up within a year.** The others may grow by only one post, or 5%, each half-year. Their own ups and downs are included in these figures.
- **In a small region it hurts for years.** In seed 1 of the test region, posts in the skilled trades went from 105 to 55 in ten years, and in seed 2 from 117 to 70.
- **Two approved rules conflict here.** The [job mobility](../superpowers/specs/2026-12-25-m2b-job-mobility.md) test says that a closure's need is served within a year, and the limit makes that impossible. The limit was followed.
- **Suggestion:** let a workplace fill the need it takes over from a closure without the 5% limit. Each new post would still be an ordinary public vacancy. The limit would stay for everything else.

## Three lives as the player reads them

From one test world, seed 1, after 12 years. "Reason unknown" is what the page says.

### Lost a job in a closure: Jorah Redfern, 34 at the start

```text
2017-08-06 Hired: Carpenter (experienced), Millbrook Workshop 3
           --- the world begins ---
2026-03-25 Left job: Millbrook Workshop 3. Reason unknown
2027-02-22 Hired: Carpenter (experienced), Millbrook Workshop 3
2027-08-22 Workplace announced that it will close: Millbrook Workshop 3, on 2027-10-21
2027-10-21 Lost a job: Millbrook Workshop 3. Related event (links to the closure)
2030-05-29 Hired: Carpenter (experienced), Harbour Workshop 1
```

### A child: Elowen Oakhaven, 14 at the start

```text
2011-10-07 Born (parent Maren Oakhaven)
2018-09-03 Started school
           --- the world begins ---
2030-06-28 Finished school
2030-09-02 Started training: Truck driver
2031-06-30 Completed training: Truck driver
2031-07-23 Hired: Food service worker (initial), Millbrook Kitchen 1
2032-07-31 Lost a job: Millbrook Kitchen 1. Reason unknown
2032-09-03 Hired: Food service worker (initial), Millbrook Kitchen 2
2033-10-29 Left job: Millbrook Kitchen 2. Reason unknown
2033-10-29 Hired: Truck driver (initial), Millbrook Depot 1
```

### Late in a working life: Brisa Pikewater, 55 at the start

```text
2011-01-15 Hired: Warehouse worker (experienced), Harbour Depot 2
2015-05-04 Left job: Harbour Depot 2. Reason unknown
           --- the world begins ---
2026-08-10 Hired: Retail worker (initial), Millbrook Trading 3
2028-04-25 Lost a job: Millbrook Trading 3. Reason unknown
2028-06-05 Hired: Warehouse worker (initial), Millbrook Depot 1
2033-07-02 Retired: Millbrook Depot 1
```

**Something that may look unfair in play:** Aveline Ironwell, a construction worker in the same world, lost three jobs in eight years: two in closures, and one through a cut a year after starting again. Whoever came last goes first, so one loss makes the next more likely.

## Older worlds

- **Refused, with an explanation, and never changed:** worlds that run on events from M1, M2A, the first step of M2B and part 1 of step A. They have no record of whom each workplace served when the world was made, and adding one now would invent it. They open with the version that made them.
- **Still open:** quarterly worlds from before M1, as until now.

## Checks

| Check | Result |
|---|---|
| Automated tests | 504 pass in Python only and 504 with the Rust part |
| Whole worlds: Python against Rust, four page limits, stepped, and the simple version | One sound world each time, at 100,000 people for 2 years and 10,000 for 5 |
| A century in the test region, seeds 2026, 1 and 5, both versions | The same worlds, and sound |
| Killed five times at 100,000 people and resumed, by Rust and Python in turn | One sound world |
| Job market read once in an advance, whatever closes or opens | Yes, in both versions, checked by a test |
| New worlds of the test region at 160 seeds | All made, with valid families |
| Real browser, including a century one year at a time | Passes |

## What is simpler than planned

- **Generated lives before 2026 have no closures or cuts yet.** They are to be generated together with household means, which are in part 3. Until then an old loss reads "Reason unknown".
- **During the 60 days' notice people look only on their own initiative.** When the job ends, 80% look at once, fewer from 45.

## Times

**Not timed properly yet.** The three versions are to be timed in one session on a quiet computer: years one, two and ten.

**Rough figures from a computer in use,** year one at 100,000 people, seed 2026: 6.6 s for part 1 and 8.3 s for part 2, so about 1.7 s more against a limit of 0.4 s. By the profile, about half is the 5,100 reviews, which run in Python for both versions. The other half is more to do: 30% more vacancies and 27% more accepted offers, with their applications and events.

**What was tried:** a review now writes down only its own workplace's posts, and only when they changed, and reads them with one query fewer. The worlds stayed the same. Copying the reviews to Rust would save at most about 0.5 s, so part 2 would still miss its limit. It was not done.

## Reproduce

```powershell
$env:PYTHONPATH = 'src'
py -3.14 tools/step_a.py quiet <empty folder>          # 2,000 and 10,000 people
py -3.14 tools/step_a.py large <empty folder>          # 100,000 people
py -3.14 tools/step_a.py drift <empty folder>          # how the drift was chosen
py -3.14 tools/m2b_first_step.py bases <empty folder>  # then, in the same folder: same, killed
```

The lives, the centuries and the posts by sector came from throwaway scripts outside the repository.
