# M2B employment: decisions and proposed details

**Status: 2026-12-25, updated to the owner's final decisions. The parts marked "First step" are built and accepted. The rest is not authorized for code; how step A builds its parts is in the [step A plan](2026-12-26-m2b-step-a-plan.md).** Each section says what is confirmed, proposed, conditional or open. Lasting rules are in [N-011](../../npc-system.md). The basic path from vacancy to hiring is in sections 4.4 to 4.6 of the [M2 proposal](2026-12-25-m2-architecture-proposal.md); this file covers what the owner's employment decisions add to it.

## 1. Status of each part

| Part | Status | Built in |
|---|---|---|
| Minimum working age of 16 ([N-011](../../npc-system.md#working-life-confirmed-2026-12-25)) | CONFIRMED | First step |
| Autonomy at every stage of work, including leaving, refusing promotion and returning after retirement | CONFIRMED | As each part arrives |
| Four vacancies fully weighed at each look, configurable, and at most four new applications | CONFIRMED prototype value | First step |
| Comparing four with eight | CONFIRMED, reported separately; does not decide the result. Moving to eight needs the owner | Task 2 on invented data, and the first step on the real system |
| Public vacancy notices, and word of mouth within a household | CONFIRMED | First step |
| Withdrawing after accepting | CONFIRMED | First step |
| Keeping the old job until the new one starts | CONFIRMED for the first step | First step |
| Choosing how to leave the old job, and withdrawing a notice | CONFIRMED. Its cost is measured there | Step A |
| 35 occupations, the Facilities sector, and progression | CONFIRMED | Occupations in the first step; rising a grade in step A |
| Grade titles, the 14 days between acceptance and start, and 14 days' notice | PROPOSED | |
| Private recruitment, reputation, employer resentment, damaged relationships | DEFERRED | |

The steps are in the [M2B plan](2026-12-25-m2b-plan.md), section 2.

## 2. Considering vacancies

1. **Known.** On the day they look, a person knows every public notice within reach. Word of mouth within a household covers only jobs the person could travel to, so in M2 it adds no vacancy they would not already see. There is no limit, and nothing is saved: known vacancies are worked out from reach, dates and employment history.
2. **The best four.** They compare the known ones on advertised facts and what they know of themselves: requirements, own proficiency and aptitude, pay, travel, household, aspirations, beliefs and present job. Ties are settled by a draw keyed to the person, the post and its opening number, never by processing order.
3. **Weighed.** For each of the four they apply, wait or drop it. They can apply only for a vacancy they have fully weighed, so at most four new applications come from one look. There is no limit on the total yet; the report gives the most anyone has open at once.
4. **Next time.** The four are rebuilt at each look, so a better vacancy takes the place of a weaker one. The random part of a judgement is keyed to the person and the opening, so looking again does not change their mind by chance.

**Only applications, offers and answers are saved.** An application keeps its reasons and how the person learned of the vacancy until the round ends. It is then summarized ([M2B history](2026-12-25-m2b-history.md)). Rebuilding the four never touches it.

**What this gives up:** history can explain why someone applied, but not why they passed over a vacancy. That can only be seen while a diagnostic run is watching.

Nobody knows who else has applied, how they rank or how a hiring will end.

## 3. After accepting an offer

- **The old job continues** until the new one starts, 14 days after acceptance.
- **Other offers held are declined.** Applications already sent stay open unless the person withdraws them.
- **They stop looking every 28 days.** They may still apply elsewhere, but only on their own initiative.
- **A later offer must be answered before the first job starts.** The decision falls on its reply date or the day before the start, whichever comes first. It covers every offer held and the job already accepted. An offer made once work has started is an ordinary chance to change jobs.
- **Starting a job drops older applications for a lower grade in the same occupation (CONFIRMED, 2026-12-28).** Those for the same or a higher grade, or another occupation, stay open. Nothing is dropped if the job they start already has notice of ending. They then count as no applicant of that round, and the record says they withdrew, not that they were refused. New worlds only ([results](2026-12-28-argument-subjects-plan.md), section 3).
- **One commitment at a time.** Taking another job means withdrawing from the first in the same decision.

**Withdrawing.** Until the day before the start, something new can make the person think again: another offer, a better vacancy found on their own initiative, a change in the household's means or jobs, or a changed aspiration. Nothing checks them daily.

| Step | What happens |
|---|---|
| Someone accepts | The other applicants learn only that they were refused. Applications and the ranking are kept until the person starts or the vacancy ends unfilled, so the employer can still contact the next one |
| The person withdraws | The reasons are recorded privately and the post is released |
| Next day | The next applicant on the ranking gets an offer, after a fresh check of the requirements |
| Nobody suitable is left | The post is advertised again at the next 30-day mark |

Someone who withdrew is not offered that opening again. They may apply if it is advertised later.

## 4. Leaving the old job (step A)

**CONFIRMED for step A.** In the first step everyone keeps the old job until the new one starts. In step A, together with job loss and household means, an employed person who accepts a job also decides how to leave the present one:

| Choice | Old job ends | If the new job disappears |
|---|---|---|
| **A. Leave at once** | The next day | They have neither job |
| **B. Give notice** | After 14 days, the day the new job starts | They may withdraw the notice until the job ends |
| **C. Stay until the new job starts** | The day the new job starts | They keep the old job |

- What weighs: means, personality and risk tolerance, beliefs about work, confidence in the new job, satisfaction with the old one, and aspirations.
- **A notice can be withdrawn until the job ends.** The employer refuses only if the post is being cut.
- The old job always ends before the new one begins, so nobody holds two full-time posts.
- The old post is advertised only once it is empty, so a notice never gives away someone's plan to leave.
- A person may also leave without another job, on their own initiative, by A or B.

**A weakness to know about.** Until reputation exists, C costs the person nothing and is the safest choice on paper. People will choose A or B for other reasons, such as relief at leaving a job they dislike or a belief in fair dealing.

**Both versions are measured in step A:** the free choice, and everyone using C. The report gives time, memory, storage, extra scheduled events, how often each choice is made and how it ends. If the choice costs too much, C is the fallback, but only after the owner has seen the measurements.

## 5. If the new job disappears

A post can be cut, or its workplace can close, before work starts. The hiring is cancelled on the day this is announced, and the person is told. **A workplace that has announced its closure opens no vacancies,** and its open ones close that day.

| Their situation | Result |
|---|---|
| Still in the old job | Stay in it |
| Notice given, not yet left | They may withdraw the notice |
| Already left | Unemployed. The old employer owes them nothing, but they may apply if a post is open |
| Had no job | Still without one |

## 6. Occupations and progress

The five additions are in [C-003](../../npc-catalogs.md), which now has 165 entries. All 35 occupations have three grades: **initial, experienced and senior**. In the first 30, the titles of the first two are trainee and qualified.

| Occupation | Sector | Initial | Experienced | Senior |
|---|---|---|---|---|
| Retail worker | Business | Associate | Senior associate | Supervisor |
| Cleaner | Facilities (new) | Cleaner | Senior cleaner | Cleaning supervisor |
| Warehouse worker | Transportation | Associate | Equipment specialist | Warehouse supervisor |
| Office clerk | Business | Clerk | Senior clerk | Office coordinator |
| Food service worker | Hospitality | Crew member | Senior crew member | Shift supervisor |

**Why a new Facilities sector:** Environmental services in C-003 means conservation, ecology and climate work, so a cleaner does not belong there.

- The initial grade of these five needs no training. All five are found in all three settlements.
- **Initial to experienced** happens in the same post, once proficiency and experience meet the requirements and the person agrees. It is public. Another workplace may hire someone at a higher grade than they hold now.
- **Senior** needs an open senior post, and the person can decline it. Pay can rise with grade.
- Staying in one grade for life is an ordinary outcome. It lowers no need, aspiration or measure of competence by itself.
- Proficiency keeps growing whether or not the grade changes.

## 7. What the player sees

The full table is in the [Stage 1A design](2026-12-24-stage1a-ordinary-life-design.md) (section 6.2). For vacancies:

- **A notice shows** the workplace, settlement, occupation, grade, advertised requirements, pay band when disclosed, opening date and deadline. In M2 every vacancy is public and advertised with its pay band (the band is PROPOSED).
- **It shows only its deadline, "Apply by" (CONFIRMED, owner, 2026-12-27).** It moves to the past notices on that date, whether or not the post was cut, because a cut is private. If the workplace has announced that it will close, the notice may say so. It never says that an offer was made, accepted, withdrawn or refused, or how many applied. A repeat notice appears only at a fixed 30-day mark after the first deadline.
- **A hiring becomes public** on the day work starts.
- **Notices are numbered** by post and public notice only, so a private event cannot leave a gap.
- **Past dates** show only what was public on that day.

**One hint remains, and the owner accepts it.** The time between a deadline and a first day at work is public. A long gap suggests that someone refused first. It names nobody and does not say why.

## 8. Cost against the 0.7 s reserve

At 100,000 people, in seconds for each simulated year. The two columns differ in how many notices each person can see: 25 is what 6,000 vacancies a year give in the benchmark world, and 50 is the cautious case.

| Added work | 25 notices | 50 notices | Basis |
|---|---|---|---|
| Job seekers choosing their four, 34,000 looks | 0.2 | 0.4 | Script, notices not sorted in advance |
| Employed people looking, 11,000 looks | 0.2 | 0.2 | Script; assumes one in ten of their own initiatives is about work |
| Saving the four choices | 0 | 0 | No longer saved; was 0.1 |
| Withdrawing | under 0.05 | under 0.05 | Estimate: about 300 a year |
| More applications, because more jobs need no training | 0.1 | 0.2 | Estimate: 10,000 more |
| **Added to the first step** | **0.5** | **0.8** | |
| Choosing how to leave (step A) | 0.1 | 0.1 | Script, for about 3,000 decisions |
| Rising a grade (step A) | 0.1 | 0.1 | Estimate: 2,000 a year |
| **Added in all** | **0.7** | **1.0** | |
| **Left of the 0.7 s reserve** | **0** | **0.3 short** | |
| Full M2, limit 12.0 | 12.0 | 12.3 | |
| First step, limits 9.3 and 10.0 | 9.8 | 10.1 | |

**The reserve is still used up, and the cautious case still passes both limits.** The limits do not move. The figures come from small throwaway scripts with invented data, medians of three to seven runs, so they show the scale and are not a result.

**These are the estimates from before the measurements, and before history.** The [M2B plan](2026-12-25-m2b-plan.md) replaces the last two rows: 12.3 and 12.6 s for full M2, 9.9 and 10.2 s for the first step. The measured figures are in the [measurement report](../../benchmarks/stage1a-m2b-measurements.md), and the limits in the plan.

**Other effects:**

- **Applications are the main risk.** The plan assumes about one for each look. If every seeker applied to all four, there would be about 136,000 a year, costing roughly 1.5 s more.
- **Eight instead of four** would add roughly 0.4 to 0.5 s.
- **Events** rise by about 3,500 a year to 75,500, still under the 90,000 planned.
- **Storage:** 40,000 applications a year is roughly 2.4 MB a year. Nothing is stored for vacancies people only looked at.

**Four against eight, in the first step,** is run with the same seed, workload and starting world. The report gives time, peak memory, database growth, vacancies known, weighed and applied for, the most applications anyone has open, offers received, accepted and declined, hirings, how evenly chances are spread, and effects on quiet people nobody watches.

## 9. Still open

The owner settled every earlier question on 2026-12-25. What remains is in the [M2B plan](2026-12-25-m2b-plan.md), section 7.

## 10. Conflicts found and how I resolved them

| Conflict | Resolution |
|---|---|
| Accepting an offer withdrew every other application, so no better offer could follow | Other offers are still declined, but applications stay open |
| Accepting meant leaving the old job on the new start date | Unchanged in the first step. One of three choices from step A |
| A better vacancy was to replace a weaker one on a kept list, but the four are no longer saved | Rebuilding the four at each look gives the same result |
| Other applicants are refused at acceptance, yet the next one must be available after a withdrawal | The ranking is kept until work starts |
| A post could reopen 30 days after the last refusal, which reveals how many refused | Fixed 30-day marks |
| Promotions "must depend on available positions", but the experienced grade is reached in the same post | Only a move to a senior post counts as promotion |
| A workplace closes with 60 days' notice, but a hiring may be due to start before then | The hiring is cancelled at the announcement |
| The person hired learns how many qualified applicants there were, while rankings are private | They are told the number alone, on their first day. It never reaches the player |
| The Overseer flags a world where over 10% of adults have no recorded change in 10 years, yet a stable working life is valid | Kept. It flags the world for review and judges nobody |

## 11. Tests

The 20 required tests are EMP-01 to EMP-20, and EMP-21 to EMP-24 cover the later rulings. All are in the [acceptance criteria](../../../qa/design-acceptance.md), each with its milestone.
