# M2B job mobility: how often people look and change jobs

**Status: PROPOSED, 2026-12-25. The starting world is not built until the owner approves section 1.** All numbers are configurable prototype values. Measurements are in the [measurement report](../../benchmarks/stage1a-m2b-measurements.md).

## 1. Proposal

| | Proposed | At 100,000 people |
|---|---|---|
| **Employed people look for work** | 1.1 times a year on average | 55,000 looks a year |
| **Employed people change employer** | 8% a year | About 4,000 a year |
| Accepted range for the simulation | 6 to 10%: the 25% rule of [M2B history](2026-12-25-m2b-history.md) | 3,000 to 5,000 |

- **One rate for both.** Generated job histories use 8%. In the simulation nobody is made to change jobs: people look, and the changes follow. If the real system lands outside 6 to 10%, work stops for the owner, and neither rate is quietly adjusted.
- **Looking follows each person's own initiative.** When it fires, the chance that it is about work is 60% below age 45 and 30% from 45. Satisfaction, aspirations and personality then move it up or down for each person.
- **Looking is not leaving.** Most looks end with no application, or with one that is refused.

| Age | Looks a year | Generated job changes a year | Australia, year to February 2026 |
|---|---|---|---|
| 18–29 | 1.8 | 13% | 12.0% (15–24) |
| 30–44 | 1.2 | 9% | 8.1% (25–44) |
| 45–64 | 0.6 | 4% | 4.6% |

The looks assume working ages are spread evenly. The job changes share out 8% in the same proportions.

## 2. Why these numbers

| Evidence | Figure |
|---|---|
| Changed employer in a year, Australia (Australian Bureau of Statistics) | 7.2%; 7.7% the year before |
| Changed jobs in 2025, United Kingdom (Office for National Statistics, quoted by Indeed) | 2.9 million, about 8.5% of roughly 34 million in work (my division) |
| Employed people searching at a given time, Europe (European Central Bank paper 3267) | About 5% in the labour force survey, 13% in the ECB's own survey |
| The same, United States (same paper) | 4.5% and 19% |
| Changed employer, United States (same paper) | About 6.6% in three months, far above the others |

**Your three rates against that evidence,** at 3,600 departures, on the fixture:

| Looks a year | Looking in any 28 days | Changed jobs in a year | |
|---|---|---|---|
| 11,000 | 1.7% | 1.9% | A quarter of the Australian rate |
| 22,000 | 3.4% | 3.8% | Half of it |
| **55,000** | **8.5%** | **9.5%** | Between the two European surveys, and close to the yearly rates |

About 46,000 looks would give exactly 8% on the fixture. I propose 55,000 because how often people look is the better-founded number, and success in the real system is not yet known.

**What it costs.** The first step is then expected at **10.6 s**, above the 10.0 s limit that calls for an architectural review. At 22,000 looks it would be 9.0 s, but people would change jobs half as often as in the evidence.

## 3. What a generated history contains

- Job changes at the rates above, in every year of a career.
- Departures into a spell without work, at the benchmark's standard load: 3,600 a year for 100,000 people, or about 7% of workers.
- Together, about 17% of workers would be in their first year in a job. In the United States it is 20.6% (Bureau of Labor Statistics, January 2026).
- Nobody is in an occupation before its earliest year.

## 4. New posts (step A)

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

- [Job mobility, February 2026, Australian Bureau of Statistics](https://www.abs.gov.au/statistics/labour/jobs/job-mobility/feb-2026)
- [Job switching in the UK, Indeed Hiring Lab](https://hiringlab.indeed.com/uk/blog/2026/03/04/job-switching-in-the-uk-who-stays-put-and-who-moves-on/)
- [On-the-job search in Europe and the U.S., European Central Bank working paper 3267](https://www.ecb.europa.eu/pub/pdf/scpwps/ecb.wp3267~db61249945.en.pdf)
- [Employee tenure, January 2026, Bureau of Labor Statistics](https://www.bls.gov/news.release/tenure.nr0.htm)
