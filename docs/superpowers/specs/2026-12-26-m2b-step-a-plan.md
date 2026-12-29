# M2B step A: complete plan

**Approved by the owner on 2026-12-26 (CONFIRMED), with one change: part 4, how to leave, moves to after M3 with the rest of M2.** The order is parts 1, 2, 3, then 5. Part 1 is accepted. **Part 2, with the approved [demand rule](2026-12-26-m2b-demand-by-age.md), is accepted, with one change to closures.** The [speed plan](2026-12-26-m2b-speed-plan.md) then brought year ten below 9.4 s. **Part 3 was authorized on 2026-12-27 as promotions only (CONFIRMED): household means and generated closures move to part 5. It is built and awaits review** ([results](../../benchmarks/stage1a-m2b-step-a-part-3.md)). Every later part needs its own yes. Every number is a prototype value.

The results are in the reports of [part 1](../../benchmarks/stage1a-m2b-step-a.md) and [part 2](../../benchmarks/stage1a-m2b-step-a-part-2.md). The owner's answers are in [section 12](#12-the-owners-answers-confirmed-2026-12-26). Sections 5 and 6 are the measurements and estimates made before part 1.

Rules that already have a home are linked, not repeated: [employment](2026-12-25-m2b-employment.md), [job mobility](2026-12-25-m2b-job-mobility.md), [history](2026-12-25-m2b-history.md), [M2 proposal](2026-12-25-m2-architecture-proposal.md), and [what the player sees](2026-12-24-stage1a-ordinary-life-design.md) (section 6.2).

## 1. Summary

- **Order since 2026-12-28 (CONFIRMED):** part 5 comes after families, a runaway child, small crime and Part 2 of social life. Before that it was: part 3, then parts 1 and 2 of M3, then part 5 ([Stage 1A design](2026-12-24-stage1a-ordinary-life-design.md), section 8).
- **Five parts, four of them before the speed check, each playable and each followed by a review.** The first lets children grow up and people leave work. The second makes jobs appear and disappear.
- **Expected result:** about 26% of working-age people with no public change in ten years, instead of 98 to 99% of people today. This is what the approved rates already give in generated lives.
- **Losses, closures and new posts do not reload the job market.** Measured: it is read once for each advance, whatever happens.
- **Year ten still gets slower, and the job load causes it:** 9.1 s against 6.1 s in year one. Without that load it stays near 4 s.
- **Expected cost of step A: 1.0 s a year, 1.8 cautious.** Full M2 stays inside 12.0 s in years one and two. By the cautious figure, year ten does not.
- **The simple choice to retire moves from step B into part 1 (CONFIRMED).** Without it, about 1,000 older workers a year would stay in posts that others need.

## 2. Order

| Part | Contents | What Jay can then see |
|---|---|---|
| **1. Growing up and leaving** | School start and finish, choosing to train, starting work, leaving without a new job, the simple choice to retire from 60 | A bookmarked child finishes school, trains and gets a first job. Adults leave, and others take their posts |
| **2. Jobs lost and created** | Demand, new posts, cuts, closures, giving up a post after 2 years empty | A workplace closes, its people look for work, and another place grows |
| **3. Promotions** | Rising to the experienced grade. High school, further study by name and the privacy fixes were built with it | "Promoted: Nurse (experienced), Millbrook Clinic 1" on a person's page |
| **4. How to leave** (after M3, with the rest of M2) | Leave at once, give notice, or stay to the last day. Withdrawing a notice | People between two jobs, and people who change their mind |
| **5. Posts nobody can fill, and means** | Ask for less experience, then train someone. Household means, and closures and cuts in generated histories (moved from part 3, CONFIRMED, 2026-12-27) | Long-empty posts get filled. Someone learns a trade at work. Means stay private but change later choices |

- **Why part 1 comes first:** it needs the least new machinery and is balanced by itself. At 100,000 people about 1,090 finish school or training each year, and about 1,070 would retire.
- **Why "how to leave" waits:** household means weigh in it, so they must be able to change first.
- **Part 5 keeps the confirmed order:** live training is measured in part 1, then lower requirements, then training on the job. Giving a post up belongs with new posts (CONFIRMED), so it is in part 2. Until part 5 exists, it applies after 2 years empty.

**Every part:** failing test first; Python, then Rust only where a benchmark shows a cost; whole worlds equal in both versions; the quiet-lives checks; timing; a report; a stop.

## 3. The rules

### School (part 1)

| | |
|---|---|
| **Rule** | The shared calendar and the approved shares: school starts in the year a child turns 6 and ends after 10, 11 or 12 years. About 10% leave before 12 years, as a game value (CONFIRMED, 2026-12-27; it was 40%) ([job mobility](2026-12-25-m2b-job-mobility.md), section 3). Everyone has a place |
| **Who decides** | Nobody decides the start; it is a date. After years 10 and 11 the pupil decides to stay or leave. Belief about learning, aspirations, aptitude and means weigh in, around the approved average |
| **High school (CONFIRMED, 2026-12-27)** | It begins with the ninth school year. After 12 years someone has graduated. Leaving before that is dropping out |
| **Saved** | One row: start, end, completed (only after 12 years). For the choice, its strongest reasons |
| **Public** | "Started school", "Started high school", then "Graduated high school" or "Dropped out of high school". Never the choice or its reasons |
| **OPEN** | Whether school can be full, or interrupted |

### Training (part 1)

| | |
|---|---|
| **Rule** | On leaving school, each person chooses among training now, training later, looking for work, or neither. Approved averages: 62% train, 80% of them that September, 80% finish. Each course has places. If too many apply, the confirmed tie-break decides ([M2 proposal](2026-12-25-m2-architecture-proposal.md), 4.6). Someone refused may choose again |
| **Who decides** | The person, using the same reasons as for a job, plus the length of the course. Leaving early is also their choice |
| **Saved** | One row for each course, skill gained, the strongest reasons, and a refusal as a dated row |
| **Public** | Start, completion and leaving early, with the kind of place and the field: "Started college: nursing". College, trade school or a training program, by occupation (CONFIRMED, 2026-12-27; the list is `_STUDIES` in `src/origin/engine/occupations.py`). Never an application or a refusal |
| **After dropping out (CONFIRMED, 2026-12-27)** | Someone who dropped out of high school may choose a trade school or a training program, not college, in generated histories too. In step B an adult may later finish high school and then go to college |
| **First guess (CONFIRMED)** | Places: 1.2 times the usual yearly intake of each course, fixed when the world is made, so that it never reacts to shortages |
| **Adults returning (CONFIRMED)** | Considered with step B, when aspirations change |
| **OPEN** | Working while training, which happens in generated lives but is not in part 1 |

Before age 16 nobody looks, applies or starts (CONFIRMED). A person starts looking at once in 80% of cases, as approved.

### Leaving work (parts 1 and 4)

| | |
|---|---|
| **Rule** | Part 1: people may leave without a new job, at the approved average rates: 13% a year below 25, 6% from 25, 4.5% from 35, 4% from 45. 35% look at once. Part 4 adds the three ways to leave, and withdrawing a notice ([employment](2026-12-25-m2b-employment.md), section 4, CONFIRMED) |
| **Who decides** | The person, when their own initiative fires. Personality, means, beliefs and aspirations move the chance, as they do for starting to look |
| **Saved** | The job's end and that they left. The reasons, privately. From part 4, the notice and any withdrawal. Household members are recorded as exposed |
| **Public** | "Left job. Reason unknown", whether or not a job follows. A notice stays private until the job ends |
| **Ages 55 to 59 (CONFIRMED)** | The 2% a year who used to retire now leave work instead, so 6% leave in all |

### Retirement (simple version in part 1)

| | |
|---|---|
| **Rule** | From 60, always a choice ([N-011](../../npc-system.md), CONFIRMED). It is considered on each birthday from 60 and after losing a job. Average rates as approved: 7% a year from 60, 25% from 65, 22% from 70. 1.5% a year look for work again |
| **Who decides** | The person. For: enough means, many years worked. Against: low means, unfinished work aspirations, valuing work for itself |
| **Saved** | The date, the choice and its reasons |
| **Public** | "Retired". Below 60 it always reads "Left job" |
| **Stays in step B** | How retiring changes beliefs and aspirations, and "Achieve financial independence" |
| **Out of work (CONFIRMED)** | Someone already out of work at 60 or over may choose it on a birthday |
| **OPEN** | How often they do. Part 1 uses the same average rates as for people in work |

### New posts and demand (part 2)

| | |
|---|---|
| **Rule** | Each workplace compares its posts with the demand of the people within reach, twice a year. Demand follows the ages of those people, not only their number, and never sees unemployment ([job mobility](2026-12-25-m2b-job-mobility.md), section 5) |
| **Who decides** | The workplace, by rule |
| **Saved** | The post, when it was last taken or fell empty, and the workplace's drifting level |
| **Public** | Only the vacancy notice, as for any other post |
| **New workplaces (CONFIRMED)** | Public |
| **Drift (CONFIRMED)** | Its size is set once from the loss rate alone, about 3 a year for each 100 employed, on worlds other than the reported ones ([answers](2026-12-26-m2b-demand-by-age.md#7-the-owners-answers-confirmed-2026-12-26)). It was set to 0.16. Only the owner may change it, and never to hide a fault ([SIM-011](../../simulation.md)) |
| **OPEN** | The speed of the drift |

**Corrected on 2026-12-26 (CONFIRMED).** Demand that counts everyone living cannot react before M3, because that number is fixed. Three cases were compared before any engine code: the first rule, needs by age, and needs by age with a smoother age mix in new worlds. The owner approved [needs by age and the smoother mix](2026-12-26-m2b-demand-by-age.md).

**A limit until M3.** Without births or deaths the people of working age shrink from 52% of the world today to 50% in year 20 and 28% in year 40. The century test in section 5 of job mobility would then fail for a reason that is not this rule. **Proposal:** check posts for each person of working age over ten years now, and over a century in M3. **Since 2026-12-28 births come first, but only from couples who already exist, so they end after about 25 years. The century test waits for partners.**

### Job loss (part 2)

| | |
|---|---|
| **Rule** | Only a cut post or a closure ends a job against someone's will. Both give 60 days' notice. This replaces the separate 3% draw for each worker (CONFIRMED in [history](2026-12-25-m2b-history.md)). Losses should still average about 3 a year for each 100 employed. No dismissal for poor work |
| **Who decides** | The workplace, by the demand rule. If several people hold the same kind of post, the one who has been there for the shortest time goes, and a keyed draw settles ties. Never identity, age or need |
| **Saved** | One event for each cut or closure, linked to every job it ended. The person's row says "lost" |
| **Public** | "Lost a job". The reason is linked only if its cause is public. A person's notice is private until the job ends |
| **CONFIRMED** | A cut is private, so the loss reads "Reason unknown". The shortest-serving person going first is accepted as a first guess |

### Closures (part 2)

| | |
|---|---|
| **Rule** | A yearly keyed draw for each workplace, with 60 days' notice. From the announcement it opens no vacancies, and hirings that have not started are cancelled. Its demand passes to others within reach, who may open posts for it at their next review without the 5% limit, once (CONFIRMED). If none can serve it for 180 days, a new workplace opens |
| **Who decides** | The engine, by the draw. Each person affected then decides for themselves |
| **Saved** | One event, stored once, with everyone it touched linked. Generated histories get closures and cuts too, for new worlds only. **Not built in part 2:** the [history](2026-12-25-m2b-history.md) spec has them generated together with household means, so they wait for part 5 |
| **Public** | The closure, from its announcement (CONFIRMED). "Lost a job" then links to it |
| **First guess (CONFIRMED)** | 1% of workplaces a year. That is about 25 closures and 420 lost jobs at 100,000 people, a third of all losses, and one closure in about two years in the test region |

### Grade rises (part 3)

| | |
|---|---|
| **Rule** | Initial to experienced happens in the same post, after at least 2 years in the occupation. Senior needs an open senior post ([employment](2026-12-25-m2b-employment.md), section 6, CONFIRMED). In generated lives the rise comes after 2 to 6 years, about 1,700 times a year at 100,000 people |
| **Who decides** | The employer may offer it each time the person completes a whole year in the occupation, from the second on. The person accepts or declines (CONFIRMED). Nobody is offered one in a post that is ending, or once they have accepted another job |
| **Saved** | The date on the job row, and one event with its strongest reasons. A refusal is an event of its own, and private (CONFIRMED) |
| **Public** | The rise. Never a refusal, and never that someone is overdue |
| **The first year (CONFIRMED)** | People already past 2 years are not promoted together. Each waits for their own next whole year of work, so the dates spread over the year |
| **PROPOSED values** | The chance after 2, 3, 4, 5 and 6 years: 12.5, 28.6, 40, 66.7 and 100%. Together they give the 2 to 6 years of the generated past. About 10% of offers are declined. More decline who are well off or see work as only a living, and fewer whose aspirations it serves |

### Household means (part 5)

**Known limit, recorded and not to be fixed now (owner, 2026-12-28):** until this part is built, job decisions still use the household means set on the world's first day. They weigh in how much pay counts, what a seeker will accept, and whether a promotion is declined. They do not follow a lost job, a new one or a change in who lives there. For the same reason, money cannot yet be what an argument is about.

| | |
|---|---|
| **Rule** | A level from 1 to 5, worked out from wages, retirement incomes and household size. After 90 days at a different target it moves one step ([M2 proposal](2026-12-25-m2-architecture-proposal.md), 4.8). It is worked out again only when a member's work changes |
| **Who decides** | Nobody. It follows from the members' work |
| **Saved** | The level, since when, and the event behind each change |
| **Public** | Never |
| **OPEN** | Whether someone without work or retirement income brings in anything. If not, a person living alone falls to level 1. The size of a retirement income. First guess: the wage of the lowest band |

### Posts nobody can fill (parts 2 and 5)

| | |
|---|---|
| **Rule** | A: one grade lower after 3 notices with nobody hired. B: a trainee post after 3 more. C: closed after 2 years empty ([job mobility](2026-12-25-m2b-job-mobility.md), section 6). Training on the job, its limit of 3 years and the eight excluded occupations are CONFIRMED |
| **Who decides** | The employer, by counting its own notices. It never sees who is out of work. People decide as for any vacancy, and a trainee may leave |
| **Saved** | What each notice asked for, and why it changed. For a trainee, the start, the end and the qualification |
| **Public** | The changed notice. Training on the job reads like other training, with the workplace |
| **OPEN** | The numbers of notices. The share of people who qualify on the job above which training would be pointless |

## 4. Quiet lives

The checks and their details are CONFIRMED ([plan](2026-12-25-m2b-plan.md), section 2). They run **after every part**, in ordinary worlds.

**What to compare with.** The generated lives already follow the approved rates. Their last ten years, at 100,000 and at 2,000 people:

| Age at the start | No public change, 100,000 | No public change, 2,000 | Changes for each person |
|---|---|---|---|
| 0–5 | 0% | 0% | 1.0 |
| 6–17 | 11% | 11% | 3.4 to 3.5 |
| 18–29 | 13% | 17% | 3.1 to 3.2 |
| 30–44 | 30% | 27% | 1.8 |
| 45–64 | 31% | 32% | 1.4 |
| 65 and over | 72% | 76% | 0.5 |
| **18–64, working age** | **26%** | **26%** | **2.0** |

**Children:** of people aged 25 when the world begins, all finished school, 60% began training and 92% had been hired at least once.

- **"Most people of working age" is therefore a fair expectation:** about three in four.
- A result far from this table is reported and its cause is found. No rate is adjusted to hide it, and no event is forced. The owner may set a game value ([SIM-011](../../simulation.md)).
- **Forty years will look worse for a reason outside step A.** Nobody is born or dies, so by year 20 no child is left at school, and by year 40 only 28% of people are of working age. The report shows each age group alone, so this cannot hide a real fault.

## 5. The job market is not reloaded

A quarter of a year at 100,000 people, seed 2026, one run each. A closure was put together from work the engine already does: every post cut and every job ended in the same second.

| In the quarter | Times the job market was read | Rust part, seconds | Python only, seconds |
|---|---|---|---|
| Nothing added | 1 | 1.46 | 3.21 |
| 1,000 people lose their job | 1 | 1.84 | 3.90 |
| 1,500 people leave | 1 | 1.91 | |
| The largest workplace closes, 40 people | 1 | 1.64 | |
| 25 workplaces close, 448 people | 1 | 1.70 | |
| 100 workplaces close, 1,670 people | 1 | 1.86 | 3.59 |
| 500 new posts | 1 | 1.71 | 3.52 |
| *For comparison, 250 deaths today* | *once for each* | *22.40* | *22.62* |

Every world was sound, and where both versions ran they gave the same one. The Python runs shared the computer, so their times are only a guide. The new posts were written before the run; creating them during it still has to be built.

**What keeps it that way:**

1. Everything in step A is queued work done in page memory, never a command. The command `announce_closure` is gone since part 2: closures are queued work too.
2. The market remembers each person's household means. Part 5 must update that for the members concerned.
3. **A test for each part:** a year with every kind of step A event reads the job market once.

## 6. Cost

Seconds for each simulated year at 100,000 people. The 6.8 s already measured includes 4,490 departures and about 1,090 people finishing school or training, as labelled loads. Step A replaces those with real choices, so only the added work is counted here.

| | Expected | Cautious | Basis |
|---|---|---|---|
| Part 1 | 0.3 | 0.5 | Estimate: 3,500 school and training dates, 1,700 choices, 3,400 people leaving or retiring |
| Part 2 | 0.2 | 0.4 | Estimate: 5,100 reviews by 2,540 workplaces. Section 5 shows that losses themselves are cheap. **Measured: 1.6 to 1.75.** The estimate left out the extra hiring, and does not block part 3 by itself (CONFIRMED, owner, 2026-12-26). Year ten decides: 9.4 s or less by the stricter figure where it applies |
| Part 3 | 0.4 | 0.6 | Estimate: 1,700 rises, and means worked out about 15,000 times |
| Part 4 | 0.1 | 0.2 | Script, about 3,000 decisions |
| Part 5 | 0 | 0.1 | It may save time (below) |
| **Step A** | **1.0** | **1.8** | |
| Step B | 0.9 | 1.4 | Estimate, mostly recorded changes |
| Step C | 0.3 | 0.5 | Estimate, mostly the Overseer log |
| **All that remains of M2** | **2.2** | **3.7** | The expected total is unchanged from the [measurements](../../benchmarks/stage1a-m2b-measurements.md) |

| Against 12.0 s | Now | Full M2, expected | Full M2, cautious |
|---|---|---|---|
| Years one and two, which decide | 6.8 | 9.0 | 10.5 |
| Year ten, which also decides | 9.1 | 11.3 | **12.8** |

**Each part has a limit:** if it costs more than its cautious figure, work stops and it is profiled before the next. **Part 1 missed its limit:** about 0.8 s against 0.5 ([times](../../benchmarks/stage1a-m2b-step-a.md#times)).

### Does year ten still get slower?

**Yes, by 49% in this session.** Ten years at 100,000 people, seed 2026, one run each, with the Rust part. The three M1 references took 11.57, 11.81 and 12.52 s, so the session counts.

| | Year 1 | Year 5 | Year 10 |
|---|---|---|---|
| **With the benchmark's load, seconds** | 6.13 | 7.60 | **9.11** |
| Vacancies opened | 8,442 | 11,506 | 13,191 |
| Rounds that ended with nobody hired | 2,045 | 4,416 | 6,171 |
| Notices each person can see | 36 | 47 | 54 |
| Applications | 53,396 | 61,107 | 74,278 |
| **Without any load, seconds** | 4.59 | 4.07 | 4.23 |

- **Age of the world is not the cause.** Without the load the time stays flat.
- **The likely cause is posts that nobody can fill.** They are advertised again and again, so everyone who looks has more to weigh. Part 5 and giving up posts should reduce this. That is an inference, and part 2 will show whether it holds.
- An earlier session took 8.53 s in year ten. Both are within 9.3 s.
- **After every part,** year ten is timed again beside year one, with these same counts.

**CONFIRMED:** year ten also decides the speed check, at the same 12.0 s, because Jay plays decades.

## 7. Everything that assumes retirement before 60

In the starting world of 100,000 people, 3,775 of 27,074 retirement dates fall before 60, and 209 people aged 55 to 59 stand as retired.

| Where | What it assumes | Change |
|---|---|---|
| `work.retire` in `config/prototype-values.json` | 2% a year from 55 | Part 1: nothing before 60 |
| `work.leave`, same file | 4% from 45 | Part 1: 6% at 55 to 59, if the owner agrees (section 3) |
| `src/origin/world/lives.py`, end of `_work` | From 65, the last job's end counts as retirement if the person was at least 55 | Part 1: at least 60, otherwise a later date between 60 and 65, as now |
| `depart` in `src/origin/engine/hiring.py`, and its Rust copy | Accepts retirement at any age | Part 1: refuses it below 60, in both |
| `src/origin/bench/jobs.py` | Takes its shares from `work.retire` | Part 1: follows the setting. **The benchmark world changes, so its times and balance are measured again first** |
| `tools/m2b_lives.py` | Counts people retired at 55 to 64 | Part 1: 60 to 64 |
| `tools/m2b_first_step.py` | 3,294 departures as "exactly the approved rates" | Part 1: worked out again |
| `tests/test_hiring.py`, `tests/test_work_views.py` | Prepared people who retire at 30 and at 45 | Part 1: older people |
| Rates, gaps and sample lives in [job mobility](2026-12-25-m2b-job-mobility.md) | Figures from the old generator | Part 1: printed again. Its sample person who retired at 63 stays valid |
| Shares out of work at 55 to 64, set to match published figures | Include early retirement | Part 1: checked again. The totals should not move |
| M2 proposal, aspirations and history documents | 55 as the opening age | **Done on 2026-12-26** |
| Measurement reports | Past results | Never changed |
| Existing saves | Retirements at 55 to 59 in generated pasts | Never changed. Their pages still say "Retired" |

**Not affected:** `work.older` also has a step at 55. It lowers the chance of returning to work, and is not about retirement.

## 8. What step C has that others need first

| Step C item | Needed by | Proposal |
|---|---|---|
| Activity counts and cost for each part | Speed check | Build with step A. Section 6 already needs them |
| `silence` mode, which lists people whom nothing reaches | Speed check, to prove that speed does not come from skipping people. Quiet-lives checks | Bring forward to the speed check (CONFIRMED) |
| Overseer log: limits every three months, and conflict checks | Speed check, for its cost | Stays in step C. The check uses 0.3 s, or 0.5 cautious, as its cost |
| Generated history left out of the Overseer's limits | Nobody before the log exists | Stays in step C |
| Privacy audit | M3 part 1 | Before part 1, with a short second check after step B (CONFIRMED, 2026-12-27). [Report](../../benchmarks/stage1a-privacy-audit.md). The non-sequential person numbers come before births, and were built on 2026-12-28 |
| Occupation filter, settlement comparison | Nobody | Stays in step C |

**A conflict:** the full M2 gate asks for "every M2 system on, including the FP-27 case log", but the order puts that log after M3. **CONFIRMED:** the speed check decides timing only. The full M2 gate finishes with step C.

## 9. Setting speed and size targets for M3

**CONFIRMED (owner, 2026-12-27): 12.0 s covers M2 only. M3 gets its own time and save-size limits, set by the owner after measurement, and never met by reducing activity or history.** The table and method below are from before that.

**The numbers did not fit together:**

| Seconds a year at 100,000 people | |
|---|---|
| Full M2, expected in year two | 9.0 |
| Births and deaths at their confirmed limit, 1 s a quarter | 4.0 |
| **Together, before any relationship exists** | **13.0, against 12.0** |

**Proposed method.** Since 2026-12-27 relationships are measured before M3 part 1, and the rest before M3 part 3:

1. ~~What is left below 12.0 s is all that M3 can use.~~ Replaced on 2026-12-27.
2. Make births and deaths fast before M3 part 3, and measure them. ~~They are switched on after partners exist~~ ([M3 design](2026-12-27-m3-how-people-affect-each-other.md), section 7). Since 2026-12-28 they come before partners.
3. Measure relationships on invented data before building them, as was done for the job search.
4. Set one limit for each part of M3 and a total, from those results. The owner sets them.

**CONFIRMED:** births and deaths aim for 0.5 s a quarter. Above 1 s, work stops.

**Save size.** The starting save is 289 MB and grows by 5.0 to 6.3 MB a year. Step A should add about 1 to 2 MB and step B about 3, against an aim of 25. For M3:

1. Measure the bytes for one more person, one relationship and one death.
2. Multiply by the yearly numbers from a century in the test region.
3. Set a target for each decade, by record type. The 25 MB aim and the 50 MB point were set for M2; M3's are the owner's to set.
4. The dead are kept for good, so the target must hold in year 100, not only in year two.

## 10. Tests that matter most

Besides the tests named in the [acceptance criteria](../../../qa/design-acceptance.md) for step A:

- Swapping identities changes no school, training, leaving, loss or grade outcome.
- More or fewer people out of work never change demand, places in training or what a post asks for.
- Every job lost points to one cut or closure. Every retirement is at 60 or later and has a recorded choice.
- Nobody holds two posts when a closure, a hiring and a withdrawn notice fall in the same second.
- Player pages never show a refusal, a notice, a cut, means or a reason that is not public.
- Stepping, skipping, killing and resuming give one world, in both versions.
- **Balance (HIST-11):** the first simulated year is within 25% of the last generated one at 100,000 people, and seekers are between 4 and 6%.
- The 12-point preference for staying put is checked again after part 2.

## 11. Conflicts found

| Conflict | Answer |
|---|---|
| Retirement is in step B, but part 1 needs it to stay balanced | A simple choice in part 1, the rest in step B |
| "Always a choice", but the generator gives a retirement date at 65 to everyone who has stopped working | Keep it for generated pasts, where the date stands for a choice already made. In the simulation only a choice counts |
| Giving a post up comes "if neither A nor B filled it", but it belongs with new posts, which now come first | It applies after 2 years empty until part 5 exists |
| Posts for each person of working age should show no trend over a century, but nobody is born until M3 | Ten years now, a century in M3 |
| The M2 gate needs the Overseer log, which now comes after M3 | Section 8 |
| 1 s a quarter for births and deaths, and 12.0 s a year | Section 9 |

## 12. The owner's answers (CONFIRMED, 2026-12-26)

1. The simple choice to retire from 60 is in part 1. Someone already out of work at 60 or over may choose it on a birthday.
2. Worlds from the first step are refused with a clear explanation. Their files are never changed.
3. The 2% a year who retired at 55 to 59 now leave work instead.
4. Cuts are private. Closures are public from their announcement, and so are new workplaces.
5. Three first guesses are accepted: 1% of workplaces closing a year, the shortest-serving person going first, and 1.2 times the usual intake for training places.
6. Year ten also decides the speed check, at the same 12.0 s.
7. Whether 12.0 s covers M3 was left until after the speed check. **Decided on 2026-12-27: it does not** (section 9).

The other OPEN points in section 3 can be settled when their part begins.

## Reproduce

The figures in sections 4 to 6 came from throwaway scripts outside the repository, using the worlds of `tools/m2b_first_step.py bases`. The years with load are the run of its `tenth` task. The quiet-lives checks are in `tools/step_a.py`.
