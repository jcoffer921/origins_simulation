# M2B job mobility: looking for, changing, leaving and returning to work

**Status, 2026-12-25: the owner approved sections 2 to 4 as prototype values, with the decisions in section 1. Section 5 is PROPOSED, for step A only.** All numbers are configurable and live in `config/prototype-values.json`, under `work`. The rates and samples come from `tools/m2b_lives.py`, which uses the generator the game uses. What the engine did with them is in the [measurement report](../../benchmarks/stage1a-m2b-measurements.md#the-first-step-measured).

**Weakly supported,** by the owner's instruction: how long gaps last (section 3) and the share who never worked (section 2). I found no direct source for either.

**Retirement changed on 2026-12-26 (CONFIRMED):** it opens at 60, not 55 ([N-011](../../npc-system.md)). The tables in sections 2 and 3 were printed again that day with the new rates. The balance table is from the first step.

## 1. Decided by the owner (CONFIRMED)

| Subject | Decision |
|---|---|
| Looks by employed people | About 19,000 a year for 38,300 employed people, or one every two years each, adjusted to give 5% direct changes. This replaces 30,000 |
| Direct job changes | About 5% of employed people a year. The simulation should land between 4 and 6% |
| By age | The earlier pattern, scaled: 8.0% at 18–29, 5.6% at 30–44, 2.5% at 45–64 |
| Involuntary job loss in generated histories | 3% of employed people a year |
| Seekers | 4 to 6% of people working or looking. Above 6% is accepted for the first step only, because jobs are fixed until step A, where the range is checked again |
| Who looks at once | 80% of people who lose a job and 35% of those who leave. Everyone else starts only on their own initiative. The benchmark follows the same rule |
| Leaving, as the player sees it | "Left job. Reason unknown", with the same wording whether or not another job follows. Never that there was no new job |
| School dates | One shared calendar. Training may start later than the day school ends |
| Reporting | Direct moves, re-employment within a year, and the total, each separately |

- **One rate for generated history and the simulation.** Nobody is made to change jobs: people look, and changes follow. If the real system lands outside 4 to 6%, work stops for the owner, and neither rate is quietly adjusted. The owner may set a game value ([SIM-011](../../simulation.md)).
- **Looking is not leaving.** Most looks end with no application, or with one that is refused.
- **What was adjusted.** Looks follow age: 0.90 a year below 30, 0.63 from 30 and 0.28 from 45. At 19,000 looks, direct changes first came out at 6.6% in year one and 9.1% in year two. A new job must now be worth 12 points more than the present one, instead of 4, which gives 4.6 to 5.8%. That number has no source of its own. The owner accepted it as a prototype, to be rechecked in step A.

**Why 7.4% changed employer when direct moves and re-employment add to 7.1%.** Two reasons, which pull in opposite directions:

| Percent of people employed at the end of the year | Generator now |
|---|---|
| Direct moves | 4.71 |
| Lost a job and started the next one the same day | **0.70** |
| Back with another employer after a gap | 2.38 |
| All changes of employer | 7.79 |
| Less second and later changes by one person | −0.25 |
| Less people who changed, but are out of work again at the end | −0.23 |
| **People who changed employer** | **7.3** |

- **The 7.1 left out the middle row.** Losing a job with no gap is neither a direct move nor a return after a gap, so it had been counted in the total only.
- **The parts count changes; the total counts people once.** That takes about half a point off.
- The total was 7.4% in the first version and is 7.3% now, because school dates moved.

**The Australian 7.2%.** The Australian Bureau of Statistics defines its rate as "the number of people who changed jobs during the year as a proportion of people who were employed at the end of the year". Nothing in that excludes someone who was out of work in between, so **it appears to include people re-employed within the year, as the owner thought.** Two things support it:

- The Reserve Bank of Australia says its own quarterly version includes "those who started a new job after a brief period of unemployment or absence from the labour force", and that it tracks the Bureau's annual figure closely.
- The generated lives give 4.8% direct moves and 2.3% back with another employer after a gap. With the losses that had no gap, and each person counted once, 7.4% changed employer in all.

I could not open the Bureau's own pages, which returned errors. The definition is quoted from search results, and I have not seen a sentence that says outright how gaps are treated.

## 2. People who neither work nor look

| Age | Generated lives | United States, 2025 | Looking | Never worked |
|---|---|---|---|---|
| 18–24 | 34% | 35% | 9.6% | 35% |
| 25–34 | 16% | 16% | 4.1% | 8% |
| 35–44 | 16% | 16% | 3.4% | 6% |
| 45–54 | 18% | 18% | 2.7% | 6% |
| 55–59 | 23% | 25% | 2.8% | 5% |
| 60–64 | 39% | 41% | 2.3% | 5% |
| **18–64** | **22%** | 23% | **4.1%** | |

- The United Kingdom has 21% for ages 16 to 64, and 26% for 50 to 64.
- Many aged 18 to 24 are in training, which is a recorded fact. **For everyone else the reason is recorded as unknown.** The sources give reasons such as illness or caring, but M2 does not model them, so none is assigned.
- **The share who never worked is weakly supported.** I found no source. It follows from the other rates.

**What this does to the 5% of seekers.** Until now everyone aged 18 to 64 was employed or looking.

| At 100,000 people | Benchmark so far | With these shares |
|---|---|---|
| Employed | 49,400 | 38,300 |
| Looking | 2,600 | 2,100 |
| Neither | 0 | 11,600 |
| Looking, of those working or looking | 5.0% | **5.3%** |
| Looking, of everyone aged 18–64 | 5.0% | 4.1% |

**Decided:** seekers are counted against people who are working or looking, as unemployment rates do. The 4 to 6% range applies to that share.

**Why 30,000 looks were too many.** That number was chosen when 49,400 people were employed. For 38,300 it gave 7.8% direct moves on the fixture, and gives 6.5% in year one and 7.7% in year two on the real system. The owner chose about 19,000.

## 3. Leaving work, gaps and coming back

**A year, for each 100 employed people:**

| | All | 18–29 | 30–44 | 45–64 |
|---|---|---|---|---|
| Move directly (decided) | 4.7 | 8.0 | 5.6 | 2.4 |
| Lose the job (decided) | 3.0 | 2.9 | 2.9 | 3.1 |
| of whom start the next job at once | 0.7 | | | |
| **Leave without a new job** | **5.9** | 9.3 | 5.4 | 4.5 |
| **Retire before 65** | **0.6** | 0 | 0 | 1.3 |

- The set rates for leaving are 13% below age 25, 6% from 25, 4.5% from 35, 4% from 45, 6% from 55 and 4% from 60. Retiring is 7% from 60, 25% from 65 and 22% from 70.
- **Evidence:** in the United Kingdom, over the last four quarters, 4.1% of employed people moved to looking for work and 6.7% to neither, 10.8% in all. The generated lives have 8.7% for loss with a gap, leaving and retiring. It is lower because the British figure adds up quarters, so it counts one person several times, and it includes students' short jobs.
- About 0.7% a year in the United Kingdom move to a new job after a dismissal or redundancy, with at most a short gap. That is the basis for losses without a gap.

**How long gaps last.** Share back at work:

| After | 3 months | 6 months | 1 year | 2 years | 5 years |
|---|---|---|---|---|---|
| Losing a job | 27% | 44% | 66% | 83% | 92% |
| Leaving | 14% | 29% | 52% | 76% | 89% |

- **Weakly supported.** I found no direct source for how long gaps last, so the lengths were set to give the shares in section 2. Two checks:

| Check | Generated | Published |
|---|---|---|
| Lost a job, now working | 66% after one year | 68%, up to three years after, United States |
| Out of work at 50–64: last job under 1 year ago, 1 to 2, over 5 | 18%, 12%, 49% | 10%, 10%, 50%, United Kingdom |

**Starting to look again.** Nobody is sent to look.

1. After losing a job, 80% start looking at once. After leaving, 35%. After school or training, 80%.
2. Anyone else decides when their own initiative fires, about twice a year. The average chance that they then start looking falls with time away: about 75% in the first year, 35% in the second, 16% up to five years, and 2 to 3% after that. It is a quarter lower from 45 and half as high from 55.
3. Needs, household means, aspirations, beliefs and personality move that chance for each person. An unrecorded reason is never guessed at.
4. Someone who starts then looks every 28 days until hired, or until their own initiative makes them stop. About one search in six ends that way.
5. 4% of adults never start looking in their generated past. **That describes the past only.** In the simulation they have the same chances as anyone else away that long.
6. A retired person may look again, at about 1.5% a year.

In the generated lives, 23% of those outside start looking on their own initiative within a year. The average search lasts 5.8 months.

**Retirement.** From 65, everyone who has worked and has stopped gets a retirement date: the day the last job ended if they were at least 60, otherwise a later date of its own between 60 and 65. Between 60 and 64 only those generated as retiring get one, 28% of those out of work. The British figure for 50 to 64 is 29%.

**School dates.** Everyone shares one calendar: school and training begin on the first weekday from 1 September and end on the last weekday by 30 June. Children start in the year they turn 6 by the end of August. They leave after 10, 11 or 12 years. **Since 2026-12-27 about 10% leave before 12 years, as the owner's game value (CONFIRMED): 6.25, 3.75 and 90%.** The shares here were 25, 15 and 60% before, and the samples and tables in this document were made with them. Of the 62% who train, 80% start the same September and 20% a year later. Someone who leaves training early does so on an ordinary day. The number of weeks, holidays and separate calendars for each school are not modelled.

**Balance at 100,000 people, last generated year:**

| | Ages 18–64 | All ages |
|---|---|---|
| Jobs lost with a gap, left or retired from | 3,260 | 4,290 |
| Hired from no job | 3,690 | 4,360 |
| Direct moves | 1,830 | 1,910 |

- The proposal's 3,570 departures counted ages 18 to 64, and included losses with no gap, which put nobody out of work.
- **In the first step nobody loses a job, leaves or retires during the simulation, and nobody finishes school.** Only hirings and direct moves could be compared with the last generated year, and the benchmark added the rest as labelled loads. Since step A, part 1, only job losses are missing ([comparison](../../benchmarks/stage1a-m2b-step-a.md#the-first-year-beside-the-last-generated-one)).

## 4. Five sample people

From one real test world, seed 2026, exactly as the two views show them. Work and school only: birth, family and other public events appear beside them in the game. The player also never sees anything dated after the day being viewed. "Job: Not known" is what the player reads for anyone without a public job, so it never says that there is none.

### A quiet career: Jorah Harrowmere, aged 45

```text
PLAYER
   Job: Nurse (experienced), Millbrook Clinic 1. School: Completed training: Nurse
   1986-09-01 School start. Reason unknown
   1998-06-30 School finish. Reason unknown
   1998-09-01 Training start: Nurse. Reason unknown
   2001-06-29 Training finish: Nurse. Reason unknown
   2001-12-23 Hiring: Nurse (initial), Millbrook Clinic 1. Reason unknown
   2006-03-07 Grade: experienced
DEVELOPER adds
   2001-12-23 job, to now: present job
   2001-06-29 no job, to 2001-12-23; reason: not recorded; looking 2001-06-29 to 2001-12-23, hired; other searching: none
```

### Never worked: Corwin Zellner, aged 59

```text
PLAYER
   Job: Not known. School: Finished school
   1972-09-01 School start. Reason unknown
   1982-06-30 School finish. Reason unknown
DEVELOPER adds
   1982-06-30 no job, to now; reason: not recorded; other searching: not recorded
```

### A gap with no reason: Kasimir Lindmere, aged 49

```text
PLAYER
   Job: Food service worker (experienced), Millbrook Kitchen 1. School: Finished school
   1983-09-01 School start. Reason unknown
   1993-06-30 School finish. Reason unknown
   1994-03-26 Hiring: Retail worker (initial), Millbrook Trading 5. Reason unknown
   1997-06-12 Job loss: Millbrook Trading 5. Reason unknown
   2002-04-25 Hiring: Retail worker (initial), Millbrook Trading 1. Reason unknown
   2002-08-13 Grade: experienced
   2009-06-29 Left job: Millbrook Trading 1. Reason unknown
   2012-07-14 Hiring: Food service worker (initial), Millbrook Kitchen 1. Reason unknown
   2014-08-19 Grade: experienced
DEVELOPER adds
   1994-03-26 job, to 1997-06-12: job lost, cause not recorded
   2002-04-25 job, to 2009-06-29: left, reason not recorded
   2012-07-14 job, to now: present job
   1993-06-30 no job, to 1994-03-26; reason: not recorded; looking 1993-06-30 to 1994-03-26, hired; other searching: none
   1997-06-12 no job, to 2002-04-25; reason: not recorded beyond the lost job; looking 2002-04-23 to 2002-04-25, hired; other searching: not recorded
   2009-06-29 no job, to 2012-07-14; reason: not recorded; looking 2011-05-26 to 2012-07-14, hired; other searching: not recorded
```

### A job lost and replaced: Vessa Ironwell, aged 32

```text
PLAYER
   Job: Electrician (experienced), Harbour Workshop 1. School: Completed training: Electrician
   1999-09-01 School start. Reason unknown
   2011-06-30 School finish. Reason unknown
   2011-09-01 Training start: Electrician. Reason unknown
   2014-06-30 Training finish: Electrician. Reason unknown
   2015-04-12 Hiring: Electrician (initial), Millbrook Workshop 1. Reason unknown
   2015-11-11 Job loss: Millbrook Workshop 1. Reason unknown
   2016-04-16 Hiring: Electrician (initial), Harbour Workshop 1. Reason unknown
   2021-02-08 Grade: experienced
DEVELOPER adds
   2015-04-12 job, to 2015-11-11: job lost, cause not recorded
   2016-04-16 job, to now: present job
   2014-06-30 no job, to 2015-04-12; reason: not recorded; other searching: not recorded
   2015-11-11 no job, to 2016-04-16; reason: not recorded beyond the lost job; looking 2015-11-11 to 2016-04-16, hired; other searching: none
```

### Retired: Lisbet Ironwell, aged 76

```text
PLAYER
   Job: Not known. School: Completed training: Nurse
   1955-09-01 School start. Reason unknown
   1967-06-30 School finish. Reason unknown
   1967-09-01 Training start: Nurse. Reason unknown
   1970-06-30 Training finish: Nurse. Reason unknown
   1971-08-03 Hiring: Nurse (initial), Millbrook Clinic 2. Reason unknown
   1974-09-23 Grade: experienced
   2004-05-26 Left job: Millbrook Clinic 2. Reason unknown
   2012-12-25 Hiring: Nurse (experienced), Millbrook Clinic 1. Reason unknown
   2013-04-30 Retirement: Millbrook Clinic 1. Reason unknown
DEVELOPER adds
   1971-08-03 job, to 2004-05-26: left, reason not recorded
   2012-12-25 job, to 2013-04-30: retired
   1970-06-30 no job, to 1971-08-03; reason: not recorded; looking 1970-06-30 to 1971-08-03, hired; other searching: none
   2004-05-26 no job, to 2012-12-25; reason: not recorded; other searching: not recorded
   2013-04-30 no job, to now; reason: retired; other searching: not recorded
```

**Confirmed by the owner:** leaving a job is shown to the player as "Left job. Reason unknown", with the same wording whether or not another job follows. A lost job is shown as lost, as the Stage 1A table says.

## 5. New posts (step A)

**Approved in direction by the owner, 2026-12-25, for step A only.** The numbers are PROPOSED.

**Purpose:** job losses must not shrink the number of jobs every year, and nothing may steer people towards a target.

1. **Demand.** Each workplace serves the people within reach. Its demand is the number of them in each age group, multiplied by a fixed need of that group for each occupation, and by a level of its own that drifts slowly around 1. For example, children need teachers, and older people need more care.
2. **Review.** Twice a year, on its own keyed date, each workplace compares its posts with its demand.
3. **Growing.** If demand is at least one full post higher, it opens one post, or up to 5% of its posts if that is more. The post becomes an ordinary public vacancy.
4. **Shrinking.** If demand is at least one full post lower, it closes empty posts first. Only then does it cut held ones, under the job loss rules.
5. **Closing.** A closed workplace's demand passes to the others within reach. If none can serve it for 180 days, a new workplace opens.

- **Needs by age (CONFIRMED, owner, 2026-12-26)** replace one need for everyone. That could not react before M3, because the number of people living is fixed until then. The needs themselves are CONFIRMED as first guesses in [needs by age](2026-12-26-m2b-demand-by-age.md), with sources and labelled guesses.
- **The rule never sees unemployment, seekers, identity or how long anyone has looked (CONFIRMED).** It reads people served, not people without jobs, so it cannot rescue anyone. It is never tuned to reach a level of employment. That still holds under [SIM-011](../../simulation.md).
- **The age mix (CONFIRMED):** the test region starts with an uneven one, so new worlds there get [a smoother mix](2026-12-26-m2b-demand-by-age.md#4-a-smoother-age-mix), with valid families. The benchmark's ages and existing saves are not changed.
- **One cause of cuts.** This replaces the separate yearly draw for cutting posts. Closures keep theirs.
- **Size of the drift (CONFIRMED):** set from the job loss rate alone, about 3 a year for each 100 employed ([answers](2026-12-26-m2b-demand-by-age.md#7-the-owners-answers-confirmed-2026-12-26)).
- **Tests:** over a century at 2,000 people, posts for each person of working age show no lasting trend, and a closure in one settlement leaves its need served within a year. A shrinking population loses posts. For the second, need taken over from a closure does not count against the limit in point 3 (CONFIRMED, owner, 2026-12-26; [measured](../../benchmarks/stage1a-m2b-step-a-part-2.md#closures)).

## 6. Posts that nobody can fill (step A)

**PROPOSED, asked for by the owner on 2026-12-25. For step A only, and not authorized for code.** All numbers are first guesses. **CONFIRMED on 2026-12-26 as prototypes:** people may qualify by training on the job, for up to 3 years; the eight occupations below are excluded; and the order of work at the end.

**The problem.** Under the yearly load, 621 posts stood empty after ten years at 10,000 people. No seeker within reach was qualified for 480 of them. 545 need training, and 491 ask for an experienced or senior grade. Today a post asks for the same thing for ever.

**Three things employers could do,** in this order:

| | What happens | When |
|---|---|---|
| **A. Ask for less experience** | The post is advertised one grade lower, at the lower grade's pay, and later perhaps one lower again. It never drops the qualification | After 3 notices in a row with nobody hired |
| **B. Train someone** | The post is advertised as a trainee post, open to anyone from 16. The person works and trains there for as long as the training normally takes, one pay band lower, and then holds the qualification | After 3 more notices at the lowest grade, if the work may be taught on the job, its training takes 3 years or less and someone experienced in that work is employed there. One trainee for each such person |
| **C. Give the post up** | It closes. That workplace does not open the same occupation again for 2 years (CONFIRMED, a first guess). After that the demand rule in section 5 may | After 2 years empty, if neither A nor B filled it |

- **Eight occupations are never taught on the job (CONFIRMED):** physician, pharmacist, attorney, teacher, nurse, paramedic, social worker and police officer. Only schools can supply them, so those posts may stay empty for a long time. That is a true shortage, not a fault. The first four also train for longer than 3 years; the others are excluded by name.
- **A trainee decides like anyone else.** They may leave early, and then keep what they learned but not the qualification.
- **The original grade returns** the next time that post falls empty.

**Why this helps nobody in particular:**

- An employer looks only at its own post: how many notices ended with nobody hired. It never sees how many people are out of work, who they are or how long they have looked.
- Applicants are ranked by the present rule. Time without work, need and identity count for nothing.
- Nobody is told, invited or made to apply. A changed post is an ordinary public notice.
- It counts notices, not applicants. A changed notice therefore gives away no private refusal or withdrawal beyond what the repeated notices already show.

**What could go wrong**

- Lower requirements everywhere would make training pointless. The report should show how many people in trained work qualified on the job.
- In a small settlement a trainee may be the only applicant. That is chance, and it is allowed.
- Part of the shortage comes from the benchmark. It splits its people into 20 areas, and nobody chooses training live yet. After ten years in the test region, 45 posts were empty and 22 of them had no qualified seeker. Live training in step A should be measured first, on its own.

**Considered and not proposed:** raising pay until someone comes, which no rule for money supports yet. Advertising further away, which needs people to be able to move. Steering school leavers towards shortages, which would be a hidden hand.

**Tests:** swapping identities changes no outcome. More or fewer seekers nearby never change what a post asks for. A town without an electrician gets a trainee only if an experienced one works there. None of the eight excluded occupations is ever learned on the job.

**Order of work (CONFIRMED):** measure live training first, then A, lower requirements, then B, training on the job. C belongs with section 5.

## Sources

- [Job mobility, Australian Bureau of Statistics](https://www.abs.gov.au/statistics/labour/jobs/job-mobility/latest-release): definition and rate, read through search results
- [Job mobility in Australia, Reserve Bank of Australia, June 2022](https://www.rba.gov.au/publications/bulletin/2022/jun/job-mobility-in-australia-during-the-covid-19-pandemic.html)
- [Employment status by age, 2025, US Bureau of Labor Statistics](https://www.bls.gov/cps/cpsaat03.htm)
- [Displaced workers, US Bureau of Labor Statistics](https://www.bls.gov/news.release/disp.nr0.htm)
- [Labour market flows X02, November 2026, UK Office for National Statistics](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/labourforcesurveyflowsestimatesx02): yearly figures are my sums of four quarters
- [People aged 50 and over, September 2025, UK government](https://www.gov.uk/government/statistics/economic-labour-market-status-of-individuals-aged-50-and-over-trends-over-time-september-2025/economic-labour-market-status-of-individuals-aged-50-and-over-trends-over-time-september-2025)
