# M2B job mobility: looking for, changing, leaving and returning to work

**Status, 2026-12-25: section 1 holds the owner's decisions. Sections 2 to 4 are PROPOSED, and the starting world is not built until the owner approves them.** All numbers are configurable prototype values. Measurements are in the [measurement report](../../benchmarks/stage1a-m2b-measurements.md). The rates and samples come from `tools/m2b_lives.py`, which only tries them out.

## 1. Decided by the owner (CONFIRMED)

| Subject | Decision |
|---|---|
| Looks by employed people | About 30,000 a year at 100,000 people. **See the conflict in section 2** |
| Direct job changes | About 5% of employed people a year. The simulation should land between 4 and 6% |
| By age | The earlier pattern, scaled: 8.0% at 18–29, 5.6% at 30–44, 2.5% at 45–64 |
| Involuntary job loss in generated histories | 3% of employed people a year |
| Reporting | Direct moves, re-employment within a year, and the total, each separately |

- **One rate for generated history and the simulation.** Nobody is made to change jobs: people look, and changes follow. If the real system lands outside 4 to 6%, work stops for the owner, and neither rate is quietly adjusted.
- **Looking is not leaving.** Most looks end with no application, or with one that is refused.

**The Australian 7.2%.** The Australian Bureau of Statistics defines its rate as "the number of people who changed jobs during the year as a proportion of people who were employed at the end of the year". Nothing in that excludes someone who was out of work in between, so **it appears to include people re-employed within the year, as the owner thought.** Two things support it:

- The Reserve Bank of Australia says its own quarterly version includes "those who started a new job after a brief period of unemployment or absence from the labour force", and that it tracks the Bureau's annual figure closely.
- The generated lives give 4.8% direct moves and 2.3% back with another employer after a gap. With the losses that had no gap, and each person counted once, 7.4% changed employer in all.

I could not open the Bureau's own pages, which returned errors. The definition is quoted from search results, and I have not seen a sentence that says outright how gaps are treated.

## 2. People who neither work nor look

| Age | Proposed, from the generated lives | United States, 2025 | Looking | Never worked |
|---|---|---|---|---|
| 18–24 | 33% | 35% | 9.9% | 34% |
| 25–34 | 16% | 16% | 4.2% | 7% |
| 35–44 | 16% | 16% | 3.4% | 6% |
| 45–54 | 17% | 18% | 2.7% | 5% |
| 55–59 | 26% | 25% | 2.1% | 5% |
| 60–64 | 42% | 41% | 1.9% | 5% |
| **18–64** | **22%** | 23% | **4.1%** | |

- The United Kingdom has 21% for ages 16 to 64, and 26% for 50 to 64.
- Many aged 18 to 24 are in training, which is a recorded fact. **For everyone else the reason is recorded as unknown.** The sources give reasons such as illness or caring, but M2 does not model them, so none is assigned.
- **I found no source for the share who never worked.** It follows from the other rates.

**What this does to the 5% of seekers.** Until now everyone aged 18 to 64 was employed or looking.

| At 100,000 people | Benchmark so far | With these shares |
|---|---|---|
| Employed | 49,400 | 38,300 |
| Looking | 2,600 | 2,100 |
| Neither | 0 | 11,600 |
| Looking, of those working or looking | 5.0% | **5.3%** |
| Looking, of everyone aged 18–64 | 5.0% | 4.1% |

**Proposal:** count seekers against people who are working or looking, as unemployment rates do. The 4 to 6% range then stays as it is.

**The conflict with 30,000 looks.** That number was chosen when 49,400 people were employed. On the fixture, at 3,600 departures:

| Employed | Looks a year | Looks for each person | Direct moves |
|---|---|---|---|
| 49,400 | 30,000 | 0.61 | 5.3% |
| 38,300 | 30,000 | 0.78 | **7.8%, outside 4 to 6%** |
| 38,300 | 23,000 | 0.60 | 6.1%, just outside |
| 38,300 | about 19,000 | 0.50 | about 5%, by proportion, not measured |

**Proposal:** keep the 5%, and set looking at about once in two years for each employed person. That is about 19,000 looks a year.

## 3. Leaving work, gaps and coming back

**A year, for each 100 employed people:**

| | All | 18–29 | 30–44 | 45–64 |
|---|---|---|---|---|
| Move directly (decided) | 4.8 | 7.9 | 5.6 | 2.6 |
| Lose the job (decided) | 3.0 | 3.0 | 3.0 | 3.1 |
| of whom start the next job at once | 0.7 | | | |
| **Leave without a new job** | **5.6** | 9.6 | 4.9 | 4.0 |
| **Retire before 65** | **0.7** | 0 | 0 | 1.7 |

- The set rates for leaving are 13% below age 25, 6% from 25, 4.5% from 35 and 4% from 45. Retiring is 2% from 55, 7% from 60, 25% from 65 and 22% from 70.
- **Evidence:** in the United Kingdom, over the last four quarters, 4.1% of employed people moved to looking for work and 6.7% to neither, 10.8% in all. The proposal has 8.6% for loss with a gap, leaving and retiring. It is lower because the British figure adds up quarters, so it counts one person several times, and it includes students' short jobs.
- About 0.7% a year in the United Kingdom move to a new job after a dismissal or redundancy, with at most a short gap. That is the basis for losses without a gap.

**How long gaps last.** Share back at work:

| After | 3 months | 6 months | 1 year | 2 years | 5 years |
|---|---|---|---|---|---|
| Losing a job | 27% | 44% | 67% | 84% | 92% |
| Leaving | 15% | 30% | 54% | 77% | 90% |

- **This is the weakest part of the proposal.** I found no direct source for how long gaps last, so the lengths were set to give the shares in section 2. Two checks:

| Check | Generated | Published |
|---|---|---|
| Lost a job, now working | 67% after one year | 68%, up to three years after, United States |
| Out of work at 50–64: last job under 1 year ago, 1 to 2, over 5 | 17%, 13%, 47% | 10%, 10%, 50%, United Kingdom |

**Starting to look again.** Nobody is sent to look.

1. After losing a job, 80% start looking at once. After leaving, 35%. After school or training, 80%.
2. Anyone else decides when their own initiative fires, about twice a year. The average chance that they then start looking falls with time away: about 75% in the first year, 35% in the second, 16% up to five years, and 2 to 3% after that. It is a quarter lower from 45 and half as high from 55.
3. Needs, household means, aspirations, beliefs and personality move that chance for each person. An unrecorded reason is never guessed at.
4. Someone who starts then looks every 28 days until hired, or until their own initiative makes them stop. About one search in six ends that way.
5. 4% of adults never start looking in their generated past. **That describes the past only.** In the simulation they have the same chances as anyone else away that long.
6. A retired person may look again, at about 1.5% a year.

In the generated lives, 22% of those outside start looking on their own initiative within a year. The average search lasts 5.8 months.

**Retirement.** From 65, everyone who has worked and has stopped gets a retirement date: the day the last job ended if they were at least 55, otherwise a later date of its own between 60 and 65. Between 55 and 64 only those generated as retiring get one, 31% of those out of work. The British figure for 50 to 64 is 29%.

**Balance at 100,000 people, last generated year:**

| | A year |
|---|---|
| Jobs lost, left or retired from | 3,570 |
| Hired from no job, including 920 first jobs | 3,680 |
| Direct moves | 1,850 |

- The benchmark's standard load of 3,600 departures therefore matches the proposal, so it stays.
- **In the first step nobody loses a job, leaves or retires during the simulation.** Only hirings and direct moves can be compared with the last generated year. The departures come from the benchmark's schedule.

## 4. Five sample people

Work and school only. Birth, family and other public events would appear beside them. Employers have placeholder names. The player also never sees anything dated after the day being viewed.

### A quiet career: person 401, aged 50

```text
PLAYER
   1981-08-10 Started school
   1993-11-03 Finished school
   1993-11-03 Started training: Physician
   2000-11-02 Completed training: Physician
   2001-02-23 Hired: Physician (initial), Fernhollow employer 49
   2005-11-10 Now experienced grade
DEVELOPER adds
   2000-11-02 no job, to 2001-02-23 (3.7 months); reason not recorded; looking 2000-11-02 to 2001-01-01, gave up; other searching not recorded
   2001-02-23 job 1, to now: present job
```

### Never worked: person 59, aged 42

```text
PLAYER
   1989-08-11 Started school
   2001-09-12 Finished school
DEVELOPER adds
   2001-09-12 no job, to now (291.6 months); reason not recorded; not looking on 2026-01-01; searching not recorded
```

### A gap with no reason: person 96, aged 41

```text
PLAYER
   1990-09-12 Started school
   2002-12-04 Finished school
   2003-12-09 Hired: Food service worker (initial), Millbrook employer 18
   2005-01-05 Left job at Millbrook employer 18. Reason unknown
   2007-05-31 Hired: Food service worker (initial), Millbrook employer 44
   2010-02-04 Now experienced grade
DEVELOPER adds
   2002-12-04 no job, to 2003-12-09 (12.2 months); reason not recorded; looking 2003-08-30 to 2003-12-09, hired; other searching not recorded
   2003-12-09 job 1, to 2005-01-05: left, reason not recorded
   2005-01-05 no job, to 2007-05-31 (28.8 months); reason not recorded; looking 2006-08-02 to 2007-05-31, hired; other searching not recorded
   2007-05-31 job 2, to now: present job
```

### A job lost and replaced: person 90, aged 31

```text
PLAYER
   2000-01-03 Started school
   2012-03-06 Finished school
   2012-03-06 Started training: Social worker
   2015-03-06 Completed training: Social worker
   2016-01-25 Hired: Social worker (initial), Millbrook employer 20
   2021-05-22 Lost job at Millbrook employer 20. Reason unknown
   2021-10-21 Hired: Social worker (experienced), Millbrook employer 12
DEVELOPER adds
   2015-03-06 no job, to 2016-01-25 (10.7 months); reason not recorded; searching not recorded
   2016-01-25 job 1, to 2021-05-22: job lost, cause not recorded
   2021-05-22 no job, to 2021-10-21 (5.0 months); reason not recorded beyond the lost job; searching not recorded
   2021-10-21 job 2, to now: present job
```

### Retired: person 357, aged 74

```text
PLAYER
   1957-07-25 Started school
   1969-09-02 Finished school
   1969-09-02 Started training: Mechanic
   1971-09-02 Completed training: Mechanic
   1972-10-15 Hired: Mechanic (initial), Harbour employer 39
   1974-12-15 Now experienced grade
   1976-10-09 Left job at Harbour employer 39. Reason unknown
   1977-02-05 Hired: Mechanic (experienced), Millbrook employer 9
   1988-10-19 Now senior grade
   2008-08-22 Retired from Millbrook employer 9
DEVELOPER adds
   1971-09-02 no job, to 1972-10-15 (13.4 months); reason not recorded; looking 1972-04-02 to 1972-10-15, hired; other searching not recorded
   1972-10-15 job 1, to 1976-10-09: left, reason not recorded
   1976-10-09 no job, to 1977-02-05 (3.9 months); reason not recorded; looking 1976-11-10 to 1977-02-05, hired; other searching not recorded
   1977-02-05 job 2, to 2008-08-22: retired
   2008-08-22 no job, to now (208.3 months); retired 2008-08-22; not looking on 2026-01-01; searching not recorded
```

**Two choices to confirm:**

- **Leaving a job is shown to the player.** The Stage 1A table lists hiring, job changes, job loss and retirement as public, but says nothing about leaving with no new job. I show it with "Reason unknown".
- **A lost job is shown as lost,** as that table says. The player can therefore tell it from leaving.

## 5. New posts (step A)

**Approved in direction by the owner, 2026-12-25, for step A only.** The numbers are PROPOSED.

**Purpose:** job losses must not shrink the number of jobs every year, and nothing may steer people towards a target.

1. **Demand.** Each workplace serves the people within reach. Its demand is that population multiplied by a fixed need for each occupation, and by a level of its own that drifts slowly around 1.
2. **Review.** Twice a year, on its own keyed date, each workplace compares its posts with its demand.
3. **Growing.** If demand is at least one full post higher, it opens one post, or up to 5% of its posts if that is more. The post becomes an ordinary public vacancy.
4. **Shrinking.** If demand is at least one full post lower, it closes empty posts first. Only then does it cut held ones, under the job loss rules.
5. **Closing.** A closed workplace's demand passes to the others within reach. If none can serve it for 180 days, a new workplace opens.

- **The rule never sees unemployment.** It reads people served, not people without jobs, so it cannot rescue anyone.
- **One cause of cuts.** This would replace the separate yearly draw for cutting posts. Closures keep theirs.
- **Tests:** over a century at 2,000 people, posts for each person of working age show no lasting trend, and a closure in one settlement leaves its need served within a year. A shrinking population loses posts.

## Sources

- [Job mobility, Australian Bureau of Statistics](https://www.abs.gov.au/statistics/labour/jobs/job-mobility/latest-release): definition and rate, read through search results
- [Job mobility in Australia, Reserve Bank of Australia, June 2022](https://www.rba.gov.au/publications/bulletin/2022/jun/job-mobility-in-australia-during-the-covid-19-pandemic.html)
- [Employment status by age, 2025, US Bureau of Labor Statistics](https://www.bls.gov/cps/cpsaat03.htm)
- [Displaced workers, US Bureau of Labor Statistics](https://www.bls.gov/news.release/disp.nr0.htm)
- [Labour market flows X02, November 2026, UK Office for National Statistics](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/labourforcesurveyflowsestimatesx02): yearly figures are my sums of four quarters
- [People aged 50 and over, September 2025, UK government](https://www.gov.uk/government/statistics/economic-labour-market-status-of-individuals-aged-50-and-over-trends-over-time-september-2025/economic-labour-market-status-of-individuals-aged-50-and-over-trends-over-time-september-2025)
