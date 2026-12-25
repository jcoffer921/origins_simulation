# Stage 1A M2 architecture proposal

**Status: M2A is built and awaits the owner's review ([report](../../benchmarks/stage1a-m2a-report.md)). M2B and M2C are PROPOSED and not authorized.** It refines M2 in the [Stage 1A design](2026-12-24-stage1a-ordinary-life-design.md) (section 8); that document and the domain docs win over this one.

## 1. Recommendation

Build M2 in three parts, each with its own review:

| Part | Delivers | Ends when |
|---|---|---|
| **M2A** Scheduler and database | Faster timers with identical outcomes; timers that respond to circumstances | Timers alone take a median of 6 s or less per simulated year at 100,000 people, and the owner has reviewed it |
| **M2B** Education, employment, household resources | Real choices, competition and consequences | Two lives can be explained from the record |
| **M2C** Integration and performance | The 12-second gate, measured with everything on | You accept the gate result, or it goes to architectural review |

**M2A has to come first.** Timers alone now take a median 12.1 s, which is the whole budget before anyone goes to school or work.

## 2. What the investigation found

I tested two designs in a throwaway script outside the repository, on the 100,000-person benchmark world for one year. All versions ended with the same timers, processing levels, level-change history and periodic reviews.

| Design | Seconds per year |
|---|---|
| Today: every firing reads and writes the database four times | 12.7 |
| A. Work through a 30-day page in memory, write once at the end | 7.8, 7.8 |
| B. As A, and stop storing each timer twice | 4.2, 4.5 |
| A with 7-day pages | 14.9 |
| B with 7-day pages | 7.4 |

- Each timer is stored both in its own record and as a queue item. Design B keeps only the record.
- Longer pages are cheaper, because more of a person's activity shares one write. They also use more memory and take longer to stop. 30 days is today's setting.
- The owner has since set the target at 6 s. Design B reached it on the day it was measured, but the same machine later ran about 40% slower ([M1 report](../../benchmarks/stage1a-m1-report.md)), so the margin is thin. **These are one or two runs of a simplified script**, with no crash testing, and the script is not in the repository. They are evidence for the direction, not a result.

**What is left for life systems.** With timers at 4.3 s, 7.7 s remains, or about 25 microseconds for each of the 304,000 firings. For scale, on this machine:

| Operation | Microseconds |
|---|---|
| Read one person from the database | 4.4 |
| Record one historical event with one participant | 16 |

So a decision can afford one recorded event or a few reads, not both in quantity. Rules must work mostly from people already in memory, and only consequential outcomes should become permanent history.

## 3. M2A: scheduler and database

| Change | Why |
|---|---|
| Timers live only in their own table, indexed by due date | Removes the duplicate queue item |
| A page loads the people it touches, works in memory and writes once | Removes most statements |
| Rules read through that page memory | Later actions on the same page see earlier ones |
| Events are written in the order they happened | History and event order stay as they are |

**Circumstance-dependent timers.** Rates should vary with age, work and need without losing replay. Each wait is drawn once, as an amount of exposure, keyed to the person and occurrence. When circumstances change, only the unused part is rescaled to the new rate. The draw never depends on when the engine looked, so stepping and skipping still agree.

**Spontaneous initiative is protected** by a configured longest average wait of one year, a provisional balancing value. It limits the average, not any single wait: some waits will still be longer.

**Saves.** This needs a new schema and rules version. M1 worlds are refused with an explanation and left untouched; there is no converter.

**Event order does not change (CONFIRMED).** Today, work due in the same second for the same person runs in the order it was queued. The experiment used the timer's kind instead, so it must be corrected: each timer record will keep its place in that order. Any exception needs the owner's approval.

**When a timing counts (CONFIRMED 2026-12-25).** The M1 reference runs beside every benchmark. A timing counts towards the 6 s only if the reference median is within 10% of 12.3 s. If the machine cannot reach that, both results go to the owner. Timings are never scaled.

**Done when:**

- The median of three comparable runs is 6 s or less for timers alone. If not, work stops and the profile goes to architectural review.
- Outcomes and event order match the serial reference exactly on fixed-rate worlds, at 2,000 people for a century and 100,000 for a year.
- Three page lengths, stepping, skipping and a kill at any commit give one world.
- Tests cover rate changes in the middle of a wait and of a page, simultaneous events, interruption and recovery.
- Every benchmark reports timer firings, activity distributions, the longest waits and prolonged inactivity in different circumstances, beside a reference run from the same session.
- The performance experiments can be repeated from the repository.
- Saves whose histories have diverged, including files copied by hand, can never silently combine through a leftover log.

**Not included:** M2B, M2C, pushes, new dependencies, Unity and external AI.

## 4. M2B: education, employment and household resources

**Required before M2B:** revise this section to cover retirement, aspirations, beliefs, employment offers with acceptance and rejection, and a deterministic tie-break specific to each vacancy.

### Records

| Record | Holds |
|---|---|
| School and training place | Settlement, level, capacity |
| Education history | What a person started, finished or left, and when |
| Workplace and post | Sector, settlement, occupation, requirements, whether open |
| Employment history | Post, start, end and reason |
| Vacancy and application | Opening and closing dates, who could know of it, who applied, the outcome |
| Household means | A level from 1 to 5, with the cause of each change |

Aptitude stays separate from earned proficiency (N-011). Identity never stands in for ability.

### How a choice happens

1. Something makes a person due: a known date, their own initiative, news of a vacancy, or a need crossing a threshold.
2. They consider only options they could know about, always including waiting or declining.
3. Needs, personality, aspiration, skills and means score the options, with a keyed draw for variation.
4. The engine rechecks and commits. The strongest reasons are saved with the event, so nothing is explained after the fact.

**Competition** is settled on the vacancy's closing date, not when an applicant happens to be processed. Applicants are compared in a fixed order, so two can never take one post, and those turned down may try again.

**Different places.** The three settlements get urban, suburban and rural opportunity structures: schools, sectors, posts and travel. All numbers are configurable and labelled as prototype values.

**Privacy.** Applications, offers and refusals stay private. All publishing goes through one function that records what became public, when, and separately whether a causal connection did.

### Also required in M2

- **FP-27 and the Overseer case log.** During a rule-only run, qualifying cases are recorded with date, criterion, rule and event references, and the engine's decision. The log makes no model call, changes no outcome, never appears in player pages and is the same on replay.
- Occupation filter and settlement comparison.
- Expanded performance diagnostics on the developer page.

**Demonstration:** one vacancy with several applicants, one closing workplace, and two people whose different opportunities explain their different outcomes, from the public record and then the full one.

## 5. M2C: integration and performance acceptance

| Check | Pass condition |
|---|---|
| **M2 gate** | 100,000 living people, all M2 systems on, median of three comparable runs at 12 s per simulated year or less |
| Original adaptive benchmark | Reported separately; does not decide the gate |
| Century at 2,000 people | Browser, headless, stepped and killed-and-resumed runs give one world |
| Quality | Rates of initiative, applications, hiring and job changes, and people with no activity, reported beside every timing |
| Storage | Growth per decade by record type |

**Planning budget**, to be replaced by measurements:

| Part | Seconds per simulated year |
|---|---|
| Timers and scheduling | 4.5–6 |
| Decisions | 3 |
| Recorded events, about 100,000 a year | 1.5–2 |
| Reserve | 1–3 |

If the gate is missed, work stops for architectural review before M3, as already decided.

**These do not count as optimizations:** longer average waits, fewer chances, treating people as groups, skipping quiet people, or dropping history that explains a life. Any change to a rate is a design change, reported as one.

**A limit of the gate.** M2 has no births or deaths, so its population only ages and schools empty over time. The gate should therefore measure an early year with a realistic age mix. It will say nothing about the cost of births, deaths and care in M3.

## 6. Risks

| Risk | Response |
|---|---|
| Real choices touch other people, workplaces and households, so pages hold more than timers did | Measure the first complete choice in M2B before building the rest |
| A mistake in page memory loses or reorders a change | Keep the simple one-at-a-time path as a reference and compare worlds in tests |
| History grows faster than expected | Set a growth budget at the first M2B review |
| Many people react to one closure at once | Include a closure surge in the M2C runs |

## 7. Decisions for the owner

Decisions 1 to 3 are settled and recorded above: M2A alone, M1 worlds refused, and a one-year longest average wait.

| # | Decision | Recommendation | Needed before |
|---|---|---|---|
| 4 | Occupations in the test region | About 30 from the confirmed catalog (C-003), fixed at 2026 technology | M2B |
| 5 | What raises or lowers household means | Work, job loss and household splits only; no prices | M2B |
| 6 | What qualifies a case for the Overseer log | Rule conflicts, suspected exploits and results outside expected limits | M2B |
| 7 | Which of loyalty, fear, attraction and temporary emotions (N-012) M2 needs | None; settle for M3 | M2B |
| 8 | Which year the gate measures | The second year from a settled start | M2C |
