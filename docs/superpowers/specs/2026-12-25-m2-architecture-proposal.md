# Stage 1A M2 architecture proposal

**Status: M2A is accepted at `860ea96` ([report](../../benchmarks/stage1a-m2a-report.md)). Section 4 (M2B) is revised, including the owner's aspiration decisions of 2026-12-25, and awaits the owner's review. M2B and M2C are PROPOSED and not authorized.** It refines M2 in the [Stage 1A design](2026-12-24-stage1a-ordinary-life-design.md) (section 8); that document and the domain docs win over this one.

## 1. Recommendation

Build M2 in three parts, each with its own review:

| Part | Delivers | Ends when |
|---|---|---|
| **M2A** Scheduler and database | Faster timers with identical outcomes; timers that respond to circumstances | Timers alone take a median of 6 s or less per simulated year at 100,000 people, and the owner has reviewed it |
| **M2B** Education, employment, household resources | Real choices, competition and consequences | Two lives can be explained from the record |
| **M2C** Integration and performance | The 12-second gate, measured with everything on | You accept the gate result, or it goes to architectural review |

**M2A had to come first.** Before it, timers alone took a median 12.1 s, the whole budget before anyone went to school or work.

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

**What is left for life systems.** This early estimate is replaced by section 4.13: with timers at 4.3 s, 7.7 s remained, or about 25 microseconds for each of the 304,000 firings. For scale, on this machine:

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

**Status: PROPOSED, revised 2026-12-25 for the owner's review. M2B is not authorized.** Every number here is a prototype value for `config/prototype-values.json`, not canon, unless it is marked CONFIRMED.

**Waiting for the owner's sections on Memories and Benchmark.** Until they arrive, the parts of this proposal on those subjects may be out of date. One known case: sections 4.13 and 4.14 still use the earlier aspiration mix. The approved mix by age is in [M2B aspirations](2026-12-25-m2b-aspirations.md), section 1.

### 4.1 Decided by the owner (CONFIRMED 2026-12-25)

| Subject | Decision |
|---|---|
| Occupations | 35 from the confirmed catalog (C-003), fixed at 2026 technology |
| Employment | Autonomy at every stage, four vacancies weighed at each look, public notices and household word of mouth, and withdrawal after accepting. Choosing how to leave a job comes in step 1 of 4.15 ([M2B employment](2026-12-25-m2b-employment.md), section 1) |
| Household means | Changed by work, job loss and retirement. No prices and no household splits in M2 |
| Overseer log | Records rule conflicts, suspected exploits and results outside expected limits. The limits are proposed as numbers in 4.11 |
| Loyalty, fear, attraction and temporary emotions | Not in M2 (4.12) |
| Aspirations | Zero to five at once, each with an importance and a commitment (N-010). Regret, parental influence and telling contentment from directionlessness come in M3 |
| Aspiration values | Youngest age, recording threshold, rediscovery, reconsideration, the starting mix and the 12 aspirations are approved for the prototype ([M2B aspirations](2026-12-25-m2b-aspirations.md), section 1) |
| Age rates | Set B of 4.17, for new M2B worlds |
| M2A worlds | Refused with an explanation and left unchanged, as with M1 worlds |
| Limits for the first step | 9.3 s is within plan; over 10.0 s goes to architectural review (4.14). Neither is raised without the owner's agreement |
| A hard limit on a single wait | None yet |
| First step | One complete choice, measured at 100,000 people, then a stop for the owner's review (4.14) |

### 4.2 Records

| Record | Holds |
|---|---|
| School and training place | Settlement, level, capacity |
| Education history | What a person started, finished or left, and when |
| Aptitude and proficiency | Kept apart (N-011). Aptitude is what comes easily; proficiency is earned by training and work |
| Workplace and post | Sector, settlement, occupation, grade, requirements, holder |
| Employment history | Post, start, end and reason |
| Vacancy | Post, its opening number for that post, opening and closing dates, state, and separately its public notice |
| Application and offer | Score, reasons, source of knowledge, offer date, reply date, answer, start date, and any withdrawal with its reasons |
| Notice of resignation (step 1 of 4.15) | Post, date given, date the job ends, reasons, and whether it was withdrawn |
| Household means | A level from 1 to 5, with the cause of each change |
| Aspiration | Zero to five held, and every past one: catalog entry, target, status, importance, commitment, origins, periods, links, and the events behind each change |
| Belief | Topic, position, conviction, and the event behind each change |

Applications and offers are rows of their own. They become historical events only when they change a life, which keeps history affordable (4.13).

**Needs.** Today a person's needs never move in these worlds. M2 stores a level, a direction and a date, works out the present value when it is read, and schedules the day a threshold will be crossed. Circumstances set the direction: job loss lowers safety, for example. Tests must show that quiet people can reach every threshold a rule uses, as the Stage 1A design requires.

### 4.3 How a choice happens

1. Something makes a person due: a known date, their own initiative, news, or a need crossing a threshold.
2. They consider only options they could know about. Waiting or declining is always one of them.
3. Needs, personality, any aspirations, beliefs, skills and means score the options, with a keyed draw for variation. All of a person's aspirations share one limit on their weight, and they may pull in different directions. No single one can make an option certain or impossible. Only real requirements can rule an option out.
4. The engine rechecks and commits. The strongest reasons are saved with the outcome, so nothing is explained after the fact.

Relationships join the scoring in M3. Sex, orientation, ancestry and other identity traits never enter it. Age decides only what is legally or practically open, such as finishing school.

### 4.4 From vacancy to hiring

| Moment | What happens |
|---|---|
| **Opens** | A post becomes empty. The vacancy stays open for 30 days |
| **Becomes known** | People see public notices in places they can travel to when they next look. They also know of vacancies at the workplace of anyone in their household. This is worked out from reach and dates, not saved; an application records its source |
| **Looking** | Someone without a job who wants one looks every 28 days, so an active seeker sees every notice within reach. Everyone else looks when their own initiative fires |
| **Weighed** | The person fully weighs up to four, rebuilt at each look. For each they apply, wait or drop it. Only applications are saved, with their reasons |
| **Closes** | Applicants who meet the requirements are ranked once, on the closing date. The best gets an offer with 7 days to reply |
| **Answered** | The person accepts or declines (4.5) |
| **Passed on** | After a refusal, the next in rank gets an offer the following day, again with 7 days |
| **Filled** | The post is reserved at acceptance and work starts 14 days later. Everyone else still waiting is told they were not chosen, but the ranking is kept until work starts and the employer may contact them |
| **Withdrawn** | Before the first day the person may withdraw. The next in rank gets an offer the following day |
| **Unfilled** | If nobody suitable is left, the post reopens as a new vacancy at the next 30-day mark after its first deadline |

Ranking uses proficiency, relevant experience and aptitude, never identity. Requirements are checked again when the offer is made and when it is accepted. If something has changed, the offer lapses and passes on.

Someone with a job keeps it until the new one starts. Other ways of leaving come in step 1 of 4.15. Leaving opens another vacancy, so one hiring can set off several. Withdrawal, leaving and cancelled posts are covered in [M2B employment](2026-12-25-m2b-employment.md), sections 2 to 5.

### 4.5 Someone holding two offers

- **One decision covers every offer held.** It falls on the earliest reply date. The options are each offer, or declining them all and staying as they are.
- **Accepting one declines the others.** Applications already sent stay open, unless the person withdraws them. A later offer must be answered before the first job starts. The declined offers pass to the next applicants the following day.
- **Declining all is allowed**, including to wait for an application that has not closed. The person knows it is pending but not how it will end.
- **No reply cannot happen.** The reply date is itself the moment of decision, so no offer is lost because someone was not looked at.

**Order within one second.** Cancelled posts come first, then departures, new jobs, closings and passed-on offers, answers and withdrawals, and last ordinary timers. An answer therefore sees every offer made by that second. Because refused offers pass on the next day, two people answering in the same second cannot affect each other.

### 4.6 Tie-break for each vacancy

Applicants are scored in whole points from 0 to 100, so near-equals really do tie. Ties are settled in this order:

1. The higher score.
2. A draw keyed to the world seed, the post, that post's opening number and the applicant. The lower draw wins.
3. If the draws are identical, a second draw under a different key. If those are also identical, the lower person number. This last case is practically impossible, but the rule is then complete.

The draw belongs to one vacancy, so losing a tie says nothing about the next. It does not use the order of applying, the order of processing or the vacancy's row number, so unrelated vacancies elsewhere cannot change it. The record says when a tie was settled by draw. School and training places use the same rule, keyed to the place and intake year.

### 4.7 Education

- School runs on known dates from 6 to 16. After that a person chooses: continue, train, work or stop.
- Capacity, distance, earlier results and means limit what is open. A capable student may still choose something else.
- Training takes months to years and raises proficiency. Leaving early keeps what was learned.
- Adults can return to training, for example after losing a job.

### 4.8 Work, job loss and retirement

**Job loss** comes from a workplace closing or cutting posts. A yearly draw for each workplace decides, with 60 days' notice. Everyone affected gets their own decision date. Hirings that have not started are cancelled on the day it is announced, and a workplace that has announced its closure opens no vacancies. Dismissal for poor performance is left out of M2.

**Retirement is a choice and is never forced (N-014).**

| Question | Proposal |
|---|---|
| When is it considered? | On each birthday from 55, and when a job is lost after that age. 55 only opens the option |
| What weighs for it? | Household means, years worked, needs, beliefs about work, and an aspiration outside work or for financial independence |
| What weighs against it? | Low means, unfinished career aspirations, valuing work for itself |
| What does it change? | The job ends, a vacancy opens, and the household gets a retirement income below its wage |
| Can it be undone? | Yes. A retired person may look for work again |

Nobody dies in M2, so old people accumulate and retirement figures late in a century will not be realistic. M2 can test the choice, not the totals.

**Household means.** Each household has a target level, worked out from its members' wages (three bands by occupation and grade), retirement incomes and size. If the target differs from the present level for 90 days, the level moves one step towards it, and the cause is recorded. Those 90 days stand in for savings. Household membership does not change in M2.

### 4.9 Aspirations and beliefs

**Aspirations (N-010).** Zero to five at once, each with an importance and a commitment. The details, the full list and the open questions are in [M2B aspirations](2026-12-25-m2b-aspirations.md). In short:

- **In use:** 12 of the 96, approved as a prototype list. Time and counts in every test start on the day the aspiration forms.
- **Held back, not removed:** Supernatural, as already decided, and any aspiration M2 has no way to act on, such as becoming a parent (M3) or leading a nation.
- **Youngest age:** 10. Starting adults may have none, and children start with fewer.
- **Effect:** importance weighs on what a person wants, commitment on the effort and cost they accept. Neither forces a choice.
- **Recorded:** forming, every status change, and a change of 10 points or more in either value. Smaller changes collect with their causes until they reach that.
- **Reconsidered** after three setbacks, five years without progress, or a wish for a sixth. Completing a stage of training counts as progress. Keeping it is always possible, and nothing is abandoned or replaced automatically.

**Beliefs (N-013).** Several per person, from age 13, each with a position and a conviction from 0 to 100. Five everyday topics:

| Topic | From | To |
|---|---|---|
| Work | A way to earn a living | Worth doing for itself |
| Learning | Experience teaches best | Training pays off |
| Risk | Keep what is safe | Take the chance |
| Place | Stay near home | Go where the opportunity is |
| Helping | Look after your own first | Serve the wider community |

- **Effect:** a small, limited weight on related options.
- **Change:** only through recorded experience, such as a layoff or a job that followed training. Open-mindedness sets the size of the step.
- **Start:** drawn for the individual and adjusted by their own history, never inferred from identity or settlement.
- **Left out:** politics, religion and views on Origin. Persuasion between people waits for M3, when relationships exist.

Aspirations and beliefs are private and never shown to the player.

### 4.10 Occupations and places

Thirty-five occupations by C-003 sector:

| Sector | Occupations |
|---|---|
| Healthcare | Physician, Nurse, Pharmacist, Paramedic |
| Education | Teacher, School administrator, Vocational instructor, Librarian |
| Government; Law | Civil servant; Attorney |
| Public safety | Police officer, Firefighter |
| Business | Accountant, Project manager, Retail worker, Office clerk |
| Skilled trades | Electrician, Plumber, Carpenter, Mechanic, Construction worker |
| Agriculture | Farmer, Livestock specialist |
| Transportation | Truck driver, Transit operator, Logistics coordinator, Warehouse worker |
| Hospitality | Chef, Baker, Bartender, Restaurant manager, Food service worker |
| Facilities | Cleaner |
| Social services; Technology | Social worker; Software engineer |

**Entry-level work.** The owner added five occupations that need no training: retail worker, cleaner, warehouse worker, office clerk and food service worker. They are found in all three settlements. Every occupation has three grades. Titles, progress and sector placement are in [M2B employment](2026-12-25-m2b-employment.md), section 6.

**Places.** People aged 18 to 64 at the start, with seed 2026:

| Settlement | Structure | People | Aged 18–64 | Opportunities |
|---|---|---|---|---|
| Millbrook | Urban | 1,100 | 535 | All sectors, training college, most senior posts |
| Harbour | Suburban | 600 | 279 | Trades, transport, hospitality, school |
| Fernhollow | Rural | 300 | 137 | Agriculture, small school, few vacancies; travel limits the rest |

### 4.11 FP-27 and the Overseer case log

During a rule-only run, qualifying cases are recorded with date, criterion, rule and event references, and the engine's decision. The log makes no model call, changes no outcome, never appears in player pages and is the same on replay. The engine still refuses an invalid action itself; the log only notes it.

**Rule conflicts: one is enough to open a case.**

- A post with two holders, or a person holding two full-time posts or two commitments to start work.
- A hiring without the requirements, or an application with no recorded source of knowledge.
- Two offers open at once for one vacancy.
- A change of aspiration, belief or means with no recorded cause.
- More aspirations held than the configured maximum, unless the maximum was lowered, or one replaced without a recorded decision.

**Suspected exploits**, counted over the time shown:

| Pattern | Opens a case at |
|---|---|
| One person hired | 4 times in 12 months |
| One post vacated and refilled | 4 times in 12 months |
| One person accepting a job and leaving within 30 days | 3 times in 24 months |
| One person withdrawing after accepting | 3 times in 12 months |
| One household's means rising | 3 levels in 12 months |

**Results outside expected limits**, checked every three months over the previous 12 for the whole region:

| Measure | Expected range |
|---|---|
| People aged 18–64 who want work and have none | 2–15% |
| Posts empty for more than 180 days | Up to 10% |
| Median applicants for each vacancy | 1–15 |
| Hirings a year for each 100 people aged 18–64 | 5–30 |
| Offers declined | 5–50% |
| Largest occupation's share of all workers | Up to 25% |
| Households at means level 1; at level 5 | Up to 25% each |
| Held aspirations abandoned in a year | Up to 25% |
| Beliefs at full conviction | Up to 20% |
| Adults with no recorded change in 10 years | Up to 10% |

A share needs at least 50 people or items behind it. A case stays open until the measure returns to its range, so one long problem is one case. **These ranges are my starting guesses, not findings.** They flag a world for review and never steer it.

### 4.12 Left out of M2

| Left out | What it would affect | Revisit |
|---|---|---|
| Loyalty | Staying with an employer, partner or friend despite a better option; standing by someone in trouble | M3 design |
| Fear of a person | Avoiding someone, staying silent, leaving a job or household | M3 design |
| Attraction | Courtship and partnership, between adults only | M3 design, before partnerships |
| Temporary emotions: happiness, anger, grief, jealousy and others in N-012 | Short-lived changes to choices, conflict, recovery after a loss | M3 for conflict, M4 for grief |
| Professional reputation, employer resentment and private recruitment | What it costs to withdraw or leave without notice. Until then, staying until the last day is the safest choice | A later milestone, not set |
| Regret, and telling contentment from directionlessness | How people look back on a fulfilled or missing aspiration. M2 stores what this will need | M3, with memories |
| Parental and other relationship influence on aspirations | Where a child's aspirations come from. M2 has the record of origins but never fills in these ones | M3 |
| Relationship and health costs of very high commitment | What obsession damages beyond work, training, needs and means | M3 for relationships, M4 for health |

The cost in M2: someone who loses a job reacts through needs, means and beliefs, but feels no anger or grief. Nobody stays in a job out of loyalty to a colleague.

### 4.13 Budget

It starts from the measured 6.1 s for timers whose rates vary by age. That leaves **5.9 s** of the 12, not the 7.7 s in section 2.

| Part | Seconds per simulated year | Planned work at 100,000 people |
|---|---|---|
| Timers with varying rates (measured) | 6.1 | About 325,000 firings |
| Considering options when a timer fires | 1.3 | 4 microseconds for each firing |
| Looking, applying, offers and answers | 1.2 | 34,000 looks by seekers, 30,000 applications, 6,000 vacancies |
| School, means, needs, aspirations and beliefs | 0.8 | Mostly known dates |
| Loading aspirations into memory | 0.4 | 156,000 held by 89,000 people aged 10 and over. Paid once for each advance |
| Recorded events | 1.5 | At most 90,000, at 16 microseconds each; about 25,000 are for aspirations |
| Reserve | 0.7 | |
| **Total** | **12.0** | |

Only the first row and the cost of an event are measured. The loading figure comes from a small throwaway script ([M2B aspirations](2026-12-25-m2b-aspirations.md), section 6). The rest are limits to design to. The volumes are estimates: about 52,000 people aged 18–64, 5% of them seeking work, and about one post in eight changing hands each year.

This is tight. One database read costs 4.4 microseconds, which is more than the whole allowance for a firing. So open vacancies and the people on a page must already be in memory, and most firings must end without writing anything.

**Several aspirations for each person.** Scoring each one separately at every firing took 0.87 s in that script, most of the 1.3 s allowed for considering options. So each person keeps one combined weight for each kind of option, worked out again only when an aspiration changes. If that does not work, the 1.3 s will not hold.

**The employment decisions use up the reserve.** They are not in the table above. By estimate they add 0.7 s, or 1.0 s in the cautious case, against 0.7 s in reserve:

| | Expected | Cautious |
|---|---|---|
| Table above without the reserve | 11.3 | 11.3 |
| Employment decisions | 0.7 | 1.0 |
| **Total, limit 12.0** | **12.0** | **12.3** |

The breakdown is in [M2B employment](2026-12-25-m2b-employment.md), section 8. The first two tasks in 4.14 replace the largest estimates with measurements.

**Events, by estimate, before about 3,500 more for the employment decisions:**

| Kind | A year |
|---|---|
| Hiring and leaving | 19,000 |
| School and training | 10,000 |
| Job loss, retirement and means | 8,000 |
| Beliefs | 10,000 |
| Aspirations: 0.15 for each one held | 25,000 |
| **Total** | **72,000 of 90,000** |

With everyone aged 10 and over at five aspirations, theirs would be about 67,000 and the total about 114,000. That is over the limit, by about 0.4 s. It is a stress case, not the plan.

### 4.14 First step: one complete choice, then stop

**Scope:** from learning of a vacancy to being hired or refused, including weighing up to four, declined offers, two offers, passing on, ties and withdrawal. Everyone keeps the old job until the new one starts.

**Tasks 1 and 2 come first and decide whether the rest is built.** If the updated estimate for the first step is over 10.0 s, work stops and returns to the owner.

| # | Task | Checked by |
|---|---|---|
| 1 | Measure M2A with age rates B, by adding them to `tools/m2a_report.py timed` | Three runs beside the M1 reference, under the existing rule for when a timing counts. World rules are unchanged |
| 2 | Measure the job search with notices sorted once by settlement, occupation and grade, on invented data and outside the engine | Three runs at 25 and 50 notices for each person, for four and eight; the same choices as an unsorted search. Then the updated estimate |
| 3 | Add a `silence` mode to `tools/m2a_report.py`: the longest time with neither timer firing, by age, for fixed and chosen rates | It reproduces the table in the M2A report, silences add up to the whole period, and firings match the timers' counters |
| 4 | New schema and rules version; a starting world with workplaces, posts, workers, proficiency, means, aspirations and beliefs | Same seed gives the same world; no identity trait affects any of them |
| 5 | A simple one-at-a-time version of the choice, kept as the reference | Tests for each row of 4.4, each rule in 4.5 and 4.6, and the EMP scenarios marked for the first step |
| 6 | The fast version, in page memory | Same world as the reference, at any page length, stepped, skipped or killed at any commit |
| 7 | Privacy: vacancy notices and hirings are public; applications, offers, refusals and withdrawals are not | Player pages show none of them, nor anything computed from them |
| 8 | Measure at 100,000 people, and four against eight separately ([M2B employment](2026-12-25-m2b-employment.md), section 8) | Below |

Aspirations, beliefs and means are present and scored from the start, so their reading cost is included. They do not change yet, so the cost of recording their changes is not measured here. Other causes of vacancies do not exist yet either, so the benchmark opens 6,000 a year on a fixed schedule. That schedule is used for measuring only.

**Aspirations in the benchmark**

| World | People aged 10 and over holding 0, 1, 2, 3, 4, 5 | Use |
|---|---|---|
| Stated mix | 25, 25, 20, 15, 10, 5% | Decides the result |
| Stress | Everyone at five | Three runs, reported separately; does not decide the result |

Children under 10 hold none in either. Importance and commitment vary independently, and both worlds include ties for the highest importance and aspirations that conflict.

**Measurement.** Three runs at 100,000 people, beside the M1 reference and M2A with the same rates. I propose the same rule for when a timing counts. The first and second simulated years are reported separately, and the slower one decides.

| Result | Meaning |
|---|---|
| 9.3 s or less | Within plan: 6.1 for timers, 1.3 for considering, 0.4 for loading aspirations, 1.2 for hiring and about 0.3 for its events |
| Over 9.3 s and up to 10.0 s | The reserve is being used up. I return with the profile and options |
| Over 10.0 s | The remaining systems cannot fit: they need 0.8 s, and 1.2 s for their events. This goes to architectural review |

**The new employment work is expected to bring the first step to about 9.8 s, or 10.1 s in the cautious case.** The limits stay as they are. Comparing four with eight does not decide the result.

The report also gives applications, the most anyone has open, offers, refusals, withdrawals and hirings, and database growth. If there are fewer than 30,000 applications, the timing is reported as under-loaded and does not count. **Work stops here for the owner's review, whatever the result.**

### 4.15 After that review

Each step needs the owner's approval of the first one:

1. School, training, job loss, cancelled posts, rising a grade and household means. Also choosing how to leave a job, measured with and without the choice.
2. Retirement, and aspirations and beliefs that form, change and end.
3. The Overseer log, occupation filter, settlement comparison and expanded performance diagnostics.

**Demonstration:** one vacancy with several applicants, one person choosing between two offers, one closing workplace, and two people whose different opportunities explain their different outcomes, from the public record and then the full one.

**Privacy.** Hiring, job changes, job loss, retirement and schooling follow the table in the Stage 1A design (section 6.2). All publishing goes through one function that records what became public, when, and separately whether a causal connection did. Belief changes and Overseer cases have no row there, so they stay hidden.

### 4.16 Tests that matter most

- Two people never hold one post, and one person never accepts two offers, including when dates fall in the same second.
- Reversing the order in which applicants are processed changes nothing.
- Among equal applicants, wins over many vacancies are spread evenly and do not follow person number.
- Adding an unrelated vacancy elsewhere does not change who wins a tie.
- Swapping sex, orientation or ancestry between two applicants does not change the ranking.
- Every aspiration, belief and means change points to its recorded causes.
- The aspiration scenarios ASP-01 to ASP-21 and the employment scenarios EMP-01 to EMP-24 in the [acceptance criteria](../../../qa/design-acceptance.md), each at the milestone it names.
- Each Overseer limit opens one case when crossed and none when met, and the world is the same with the log on or off.
- Nobody is retired without a recorded choice.

### 4.17 Age rates

Each multiplier says how often the timer comes, compared with today: initiative about every 180 days and chance about every 365. **The owner chose B on 2026-12-25, for new M2B worlds.** `age_rates` in `prototype-values.json` stays empty until M2B code exists, so current worlds do not change. These tables hold each age group's initiative and chance multipliers.

| Age | A. Even | **B. Life stages (chosen)** | C. Strong contrast |
|---|---|---|---|
| 0–5 | 1, 1 | 0.5, 1 | 0.5, 1 |
| 6–15 | 1, 1 | 0.75, 1 | 0.6, 1 |
| 16–29 | 1, 1 | 1.5, 1.25 | 2, 1.25 |
| 30–59 | 1, 1 | 1, 1 | 1.25, 1 |
| 60–74 | 1, 1 | 1, 1.1 | 0.8, 1.25 |
| 75 and over | 1, 1 | 0.75, 1.25 | 0.5, 1.5 |
| Firings a year at 100,000 people | 303,000 | 308,000 | 328,000 |
| Longest average initiative wait | 180 days | 360 days | 360 days |
| Initiative waits over 2 years, aged 75 and over | 1.7% | 4.8% | 13.2% |
| Neither timer for 2 years, aged 75 and over | 0.2% | 0.4% | 0.7% |

These are calculated, not simulated. The `silence` mode will check them.

**Reasons for B:**

- **0–5 and 6–15:** carers make most decisions, and independence grows with age.
- **16–29:** school, training, first jobs and leaving home bring the most open choices close together.
- **30–59:** the baseline.
- **60–74:** initiative does not drop. Retirement and new plans are real choices, and age alone is not a reason to act less.
- **75 and over:** a modest drop, because M2 offers fewer work and training choices at that age. It says nothing about ability. Health should replace age here in M4.

A is the simplest and hides life stages. C shows them most clearly, but makes about one initiative wait in eight exceed two years for the oldest. It also has slightly more firings than the 325,000 in the budget.

### 4.18 Conflicts and gaps found

- The Stage 1A design (section 4.1) lists household splits as a cause of changing means. Your decision removes them from M2, and the design now says so.
- Its choice procedure also scores memories, but no milestone is named for them. M2 links each change to the event behind it and does not build memories.
- N-013 requires beliefs, while the design defers ideology. The five everyday topics satisfy the first without starting the second.
- N-010, the Stage 1A design and this section all required a single primary aspiration. The owner's decisions of 2026-12-25 replace that, and all three now agree.
- The Stage 1A design allows three reasons for each event, but an aspiration change can build up from more. The event names the strongest three and links to all of them.
- Conflicts between the employment decisions and earlier rules are listed in [M2B employment](2026-12-25-m2b-employment.md), section 10.
- Beliefs start at 13 and aspirations at 10. Between those ages, choices are scored without beliefs.

## 5. M2C: integration and performance acceptance

| Check | Pass condition |
|---|---|
| **M2 gate** | 100,000 living people, all M2 systems on, median of three comparable runs at 12 s per simulated year or less |
| Original adaptive benchmark | Reported separately; does not decide the gate |
| Century at 2,000 people | Browser, headless, stepped and killed-and-resumed runs give one world |
| Quality | Rates of initiative, applications, hiring and job changes, and people with no activity, reported beside every timing |
| Storage | Growth per decade by record type |

**Planning budget:** section 4.13, to be replaced by measurements.

If the gate is missed, work stops for architectural review before M3, as already decided.

**These do not count as optimizations:** longer average waits, fewer chances, treating people as groups, skipping quiet people, or dropping history that explains a life. Any change to a rate is a design change, reported as one.

**A limit of the gate.** M2 has no births or deaths, so its population only ages and schools empty over time. The gate should therefore measure an early year with a realistic age mix. It will say nothing about the cost of births, deaths and care in M3.

## 6. Risks

| Risk | Response |
|---|---|
| Real choices touch other people, workplaces and households, so pages hold more than timers did | Measure the first complete choice before building the rest (4.14) |
| A mistake in page memory loses or reorders a change | Keep the simple one-at-a-time path as a reference and compare worlds in tests |
| History grows faster than expected | Set a growth budget at the first M2B review |
| The employment decisions use the whole 0.7 s reserve, or more | Measure first, in tasks 1 and 2, and stop if the estimate passes 10.0 s (4.14) |
| Many people react to one closure at once | Include a closure surge in the M2C runs |

## 7. Decisions for the owner

Decisions 1 to 3 are recorded in section 3: M2A alone, M1 worlds refused, and a one-year longest average wait. Decisions 4 to 7, 9, 11 and the limits in 10 were settled on 2026-12-25 and are in section 4.1.

| # | Decision | Recommendation | Needed before |
|---|---|---|---|
| 8 | Which year the gate measures | The second year from a settled start. The first step will measure both | M2C |
| 10 | When a timing of the first step counts (4.14) | The existing rule: the M1 reference within 10% of 12.3 s | The first step |
| 12 | Whether household word of mouth reaches beyond a person's own area ([M2B employment](2026-12-25-m2b-employment.md), section 9) | Yes | The first step |
| 13 | The five belief topics (4.9) | As proposed | The first step |
| 14 | Retirement considered from 55 (4.8) | As proposed; it opens the option and forces nothing | Step 2 of 4.15 |
| 15 | Overseer limits (4.11) | As proposed, then adjusted after the first full runs | Step 3 of 4.15 |

Approving this section does not authorize runtime code. The first step needs its own authorization.
