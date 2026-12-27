# M2B step A, part 2: results

2026-12-26, part 2 of the [step A plan](../superpowers/specs/2026-12-26-m2b-step-a-plan.md): needs by age, new posts, cuts, closures, new workplaces, giving up posts, and the smoother age mix. **Accepted by the owner on 2026-12-26, with one change to closures. All figures here are with that change, except where a column says otherwise.** The rule is in [needs by age](../superpowers/specs/2026-12-26-m2b-demand-by-age.md). Every world here is an ordinary one, with nothing added.

## Result

- **People now lose jobs for a real reason:** about 3 a year for each 100 in work, two thirds through cuts and one third through closures.
- **Lives are less quiet.** Of people aged 18 to 64, 31% in the test region and 32% at 100,000 people have no public change in ten years, against 45% and 36% in part 1. The generated lives have 24 to 25%.
- **More young people find work.** In the test region, 58 to 64% of those aged 25 to 27 have been hired, against 28 to 60% in part 1.
- **The test region still runs short of jobs, though less than before.** Its seekers go from about 5% to 8–11% in ten years. In part 1 it was 17%.
- **Others now take over a closed workplace's work much sooner** ([closures](#closures)). Skilled trades in seed 1 end at 91 posts after ten years, instead of 55.
- **Year ten takes 9.88 s, or 11.16 s by the stricter figure.** It passes the 12.0 s limit but is above the 9.4 s that lets part 3 begin, so there is a [speed plan](../superpowers/specs/2026-12-26-m2b-speed-plan.md) ([times](#times)). **Its first step has since brought year ten to 7.89 s, or 9.07 s by the stricter figure.**
- Python and Rust give the same world in every comparison.

## Quiet lives

Percent with no public change in ten years, counting work and school only. News of a workplace is not counted. Generated is the last ten years before 2026, simulated the first ten after. For 2,000 and 10,000 people it is the middle of seeds 1 to 3. For 100,000 there is one seed, 2026.

| Age at the start | 2,000 generated | Part 1 | Part 2 | 10,000 generated | Part 1 | Part 2 | 100,000 generated | Part 1 | Part 2 |
|---|---|---|---|---|---|---|---|---|---|
| 0–5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 6–17 | 10 | 13 | 14 | 11 | 12 | 12 | 11 | 11 | 11 |
| 18–29 | 13 | 39 | 24 | 13 | 39 | 31 | 13 | 32 | 27 |
| 30–44 | 27 | 50 | 39 | 30 | 57 | 48 | 30 | 45 | 39 |
| 45–64 | 26 | 44 | 30 | 29 | 38 | 35 | 28 | 33 | 30 |
| 65 and over | 70 | 76 | 70 | 74 | 75 | 75 | 71 | 74 | 74 |
| **18–64** | **24** | **45** | **31** | **25** | **44** | **38** | **25** | **36** | **32** |

- **At 2,000 people the two parts are not the same worlds:** part 2 has the smoother age mix.
- Changes for each person aged 18 to 64: 2.0 to 2.1 generated, against 1.7 to 1.8 simulated at 2,000 people, 1.3 to 1.4 at 10,000 and 1.8 at 100,000.
- **Grade rises are the largest known gap.** They come in part 3.

## Children by 25

People aged 25 to 27 after ten years, beside those aged 25 when the world begins, in percent:

| | 2,000 generated | 2,000 simulated | 10,000 generated | 10,000 simulated | 100,000 generated | 100,000 simulated |
|---|---|---|---|---|---|---|
| Finished school | 100 | 100 | 100 | 100 | 100 | 100 |
| Began training | 56–72 | 56–68 | 58–63 | 55–59 | 60 | 58 |
| Completed training | 40–68 | 50–55 | 45–51 | 43–47 | 45 | 46 |
| Looked for work | 56–76 | 99–100 | 68–75 | 98–100 | 71 | 100 |
| **Hired at least once** | **84–96** | **58–64** | **92–95** | **78–85** | **92** | **77** |
| Hired, part 1 | | 28–60 | | 68–71 | | 65 |

There are only 25 generated people aged 25 in each world of 2,000, so those figures are rough.

## Posts, seekers and people in work

Seekers are a share of people working or looking, of any age. Three figures are seeds 1, 2 and 3.

| | Start | Year 5 | Year 10 |
|---|---|---|---|
| **2,000 people** | | | |
| Posts | 949, 979, 929 | 977, 962, 970 | 928, 996, 919 |
| In work | 922, 950, 902 | 919, 899, 909 | 871, 908, 869 |
| Seekers | 45, 61, 53 | 74, 82, 80 | 93, 75, 112 |
| Seekers, % | 4.7, 6.0, 5.5 | 7.5, 8.4, 8.1 | **9.6, 7.6, 11.4** |
| Seekers before the closure change, % | | 8.2, 8.6, 11.4 | 12.8, 8.6, 10.5 |
| **10,000 people** | | | |
| Posts | 4,343, 4,317, 4,386 | 4,279, 4,218, 4,299 | 4,116, 4,111, 4,169 |
| In work | 4,216, 4,193, 4,257 | 3,935, 3,854, 3,916 | 3,757, 3,750, 3,746 |
| Seekers | 273, 250, 256 | 511, 485, 478 | 568, 531, 549 |
| Seekers, % | 6.1, 5.6, 5.7 | 11.5, 11.2, 10.9 | **13.1, 12.4, 12.8** |
| Seekers before the closure change, % | | 12.8, 12.8, 11.9 | 13.9, 13.2, 13.7 |
| **100,000 people** (seed 2026) | | | |
| Posts | 43,528 | 43,841 | 44,190 |
| In work | 42,260 | 41,798 | 41,698 |
| Seekers | 2,543 | 3,101 | 3,210 |
| Seekers, % | 5.7 | 6.9 | **7.1** |
| Seekers before the closure change, % | | 7.2 | 7.5 |

- **The closure change helps on average, not in every world.** In seed 3 of the test region there are slightly more seekers after ten years than before it.
- **The test region does worse than the comparison before part 2 suggested,** which had 7.3% after ten years. That one had about half as many job losses and no pause after giving up a post. How much each of these matters was not measured, and nothing was tuned in answer.
- **The worlds of 10,000 are slightly worse than in part 1** (12% then). They are 20 separate towns of 500, where many empty posts have nobody qualified within reach. That is the subject of part 5.
- **Schools shrink, as expected before M3:** from 252 to 184 posts in ten years at 10,000 people, seed 1.

## Job losses

A year, for each 100 people in work, over ten years.

| | 2,000 (seeds 1, 2, 3) | 10,000 (seeds 1, 2, 3) | 100,000 |
|---|---|---|---|
| **All** | **3.2, 2.8, 3.0** | **2.9, 3.2, 2.9** | **3.2** |
| From cuts | 1.7, 1.9, 2.2 | 2.0, 1.9, 2.0 | 2.2 |
| From closures | 1.5, 0.9, 0.8 | 1.0, 1.3, 0.8 | 1.0 |
| Under 18 | too few | too few | 9.1 |
| 18–29 | 3.6, 4.2, 2.9 | 4.8, 4.8, 4.3 | 4.6 |
| 30–44 | 3.5, 3.1, 2.8 | 2.5, 3.0, 2.6 | 3.1 |
| 45–64 | 2.6, 2.1, 3.2 | 2.3, 2.5, 2.2 | 2.6 |
| 65 and over | 3.7, 2.6, 3.2 | 3.4, 3.8, 3.9 | 3.7 |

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

0.16 was picked between 0.15 and 0.17, and run itself only afterwards, by the tool below. The setting is now fixed. The table was made before the closure change, and the drift was not chosen again after it. With it, what a workplace wants typically ends up within about 25% of its share, up or down.

## Empty posts

After ten years:

| | 2,000 (seeds 1, 2, 3) | 10,000 (seeds 1, 2, 3) | 100,000 |
|---|---|---|---|
| Empty now | 57, 88, 50 | 359, 361, 423 | 2,486 |
| Empty for over a year | 8, 14, 10 | 131, 131, 135 | 395 |
| Given up in ten years | 39, 53, 43 | 660, 619, 693 | 648 |
| Of those, the same occupation opened again there by year ten | 16, 18, 18 | 325, 282, 343 | 214 |
| Opened again within two years | 0, 0, 0 | 0, 0, 0 | 0 |

**Giving up a post still often only pauses it.** Of the posts given up more than two years before the end, 50 to 71% had been opened again. Rounds with nobody hired still grow, from 2,105 a year to 8,517 at 100,000 people. So giving up posts did not stop the growth that slows later years. Part 5 is meant to deal with posts nobody can fill.

## Closures

**The change (CONFIRMED, owner, 2026-12-26):** need taken over from a closure does not count against the limit of one post, or 5%. The workplace may open those posts at its next review, once.

| Closed at least a year before the end | 2,000 (seeds 1, 2, 3) | 10,000 (seeds 1, 2, 3) | 100,000 |
|---|---|---|---|
| Workplaces | 4, 3, 3 | 26, 37, 23 | 229 |
| Posts they had | 83, 98, 75 | 342, 448, 302 | 4,074 |
| **Posts gained a year later by others of their kind within reach** | **47, 77, 88** | **367, 432, 312** | **3,013** |
| As a share | 57, 79, 117% | 107, 96, 103% | 74% |
| Share before the change | 14, 15, 52% | 61, 48, 40% | 47% |

- **These are net figures.** The others' own ups and downs in the same year are included, which is why some pass 100%.
- **Why 100,000 people regain less** was not measured. The likely reason is that the need is shared among more workplaces there, and each opens whole posts only.
- **Skilled trades in the test region,** posts at the start and after ten years: 105 to 91, 117 to 101 and 83 to 80 for seeds 1 to 3. Before the change they were 55, 70 and 82.

## Three lives as the player reads them

From one test world, seed 1, after 12 years. "Reason unknown" is what the page says.

### Lost a job in a closure, twice: Jorah Redfern, 34 at the start

```text
2017-08-06 Hired: Carpenter (experienced), Millbrook Workshop 3
           --- the world begins ---
2026-03-25 Left job: Millbrook Workshop 3. Reason unknown
2027-02-22 Hired: Carpenter (experienced), Millbrook Workshop 3
2027-08-22 Workplace announced that it will close: Millbrook Workshop 3, on 2027-10-21
2027-10-21 Lost a job: Millbrook Workshop 3. Related event (links to the closure)
2029-09-12 Hired: Carpenter (initial), Millbrook Workshop 1
2034-12-19 Workplace announced that it will close: Millbrook Workshop 1, on 2035-02-17
2035-02-17 Lost a job: Millbrook Workshop 1. Related event (links to the closure)
2035-05-16 Hired: Carpenter (initial), Millbrook Workshop 2
```

### A child: Aldric Oakhaven, 14 at the start

```text
2011-10-09 Born (parent Cael Oakhaven)
2018-09-03 Started school
           --- the world begins ---
2030-06-28 Finished school
2032-10-07 Hired: Food service worker (initial), Millbrook Kitchen 3
2033-10-11 Left job: Millbrook Kitchen 3. Reason unknown
2034-05-22 Hired: Retail worker (initial), Millbrook Trading 4
2034-10-16 Left job: Millbrook Trading 4. Reason unknown
2034-10-16 Hired: Retail worker (initial), Millbrook Trading 3
2035-04-25 Lost a job: Millbrook Trading 3. Reason unknown
2035-08-21 Hired: Food service worker (initial), Millbrook Kitchen 3
2036-09-23 Lost a job: Millbrook Kitchen 3. Reason unknown
2037-10-15 Hired: Food service worker (experienced), Millbrook Kitchen 1
2037-11-30 Left job: Millbrook Kitchen 1. Reason unknown
2037-11-30 Hired: Food service worker (initial), Millbrook Kitchen 4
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

**Something that may look odd in play:** Yorick Ironwell was hired by Harbour Kitchen 2 in February 2035 and lost the job in April. The same place hired Yorick again in June, and that job was cut in April 2036. Whoever came last goes first, so someone who has just started is the first to go, even days after the hiring.

## Older worlds

- **Refused, with an explanation, and never changed:** worlds that run on events from M1, M2A, the first step of M2B, part 1 of step A, and part 2 before the closure change (f489719). The last would go on differently under the new rule. The others lack records that cannot be added without inventing them. All open with the version that made them.
- **Still open:** quarterly worlds from before M1, as until now.

## Checks

| Check | Result |
|---|---|
| Automated tests | 509 pass in Python only and 509 with the Rust part |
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

100,000 people, 2026-12-26, one session on mains power with the page servers closed, with the Rust part. Chrome and VS Code were open but not in use. The five M1 references took 11.11, 10.89, 11.38, 11.10 and 11.17 s. One was faster than the usual window, so the stricter figure applies (the result times 12.3 / 10.89).

| Seconds, seed 2026 | Year one | Year two | Year ten | Stricter, year ten |
|---|---|---|---|---|
| Part 1 before its speed pass | 6.63 | 6.90 | 8.27 | 9.34 |
| Part 1 after it | 6.30 | 6.62 | 8.13 | 9.18 |
| **Part 2 with the closure change** | **7.90** | **8.37** | **9.88** | **11.16** |
| Limit | 12.0 | 12.0 | 12.0 | 12.0; 9.4 for part 3 to begin |

Years one and two are the middle of three runs. Year ten is the middle of three for part 2 (9.88, 10.05, 9.88) and one run each for part 1. That was settled before the session. At seeds 2027 and 2028, part 2 took 7.49 and 7.67 s in year one, and 8.07 and 8.36 s in year two.

- **Year ten passes its 12.0 s limit, but not the 9.4 s mark.** Even the plain figure is above it. The next step is the [speed plan](../superpowers/specs/2026-12-26-m2b-speed-plan.md).
- **Part 2 costs 1.60 s in year one, 1.75 s in year two and 1.75 s in year ten,** beside part 1 after its pass. Its estimate of 0.4 s left out the extra hiring, so it does not decide anything by itself (owner, 2026-12-26). There are about 30% more vacancies in year one.
- **Part 1 now costs about 0.5 s:** 0.51 s in year one and 0.47 s in year two, both with their loads. By the stricter figure that is 0.58 and 0.53 s, just over its limit of 0.5 s. Before the pass it was 0.66 and 0.58 s in this session. Single rounds differ by several tenths, so these small differences are rough.
- **The speed pass saved about 0.3 s** in years one and two as the player runs it, and 0.14 s in year ten.

## Reproduce

```powershell
$env:PYTHONPATH = 'src'
py -3.14 tools/step_a.py quiet <empty folder>          # 2,000 and 10,000 people
py -3.14 tools/step_a.py large <empty folder>          # 100,000 people
py -3.14 tools/step_a.py drift <empty folder>          # how the drift was chosen
py -3.14 tools/m2b_first_step.py bases <empty folder>  # then, in the same folder: same, killed
```

The lives, the centuries and the posts by sector came from throwaway scripts outside the repository.
