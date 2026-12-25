# M2B aspirations: proposed details

**Status: 2026-12-25. The values and the 12 aspirations are approved for the prototype. The details in sections 2 to 4 are PROPOSED. Nothing here is authorized for code.** The confirmed rules are in [N-010](../../npc-system.md) and win over this file. It supports section 4.9 of the [M2 proposal](2026-12-25-m2-architecture-proposal.md).

## 1. Values

**Approved by the owner on 2026-12-25 as prototype values, not canon:**

| Subject | Value | Reason |
|---|---|---|
| Youngest age | **10.** Before that, wishes are interests or short-term goals | It leaves six years before the first school choice at 16, and room for parental influence in M3. Reaching 10 makes an aspiration possible, never due |
| Recorded change | **10 points** from the last recorded value, separately for importance and commitment | Smaller steps rarely change a choice. Section 3 covers what happens to them |
| Reconsideration | After 3 setbacks, or 5 years without progress. Completing a stage of training counts as progress | Keeping the aspiration is always an option |
| Progress after rediscovery | **Whatever is still true counts in full; anything measured as an unbroken period starts again** | Section 4 |

**Also approved as a prototype value: the starting mix, by age.** Share of people holding each number of aspirations:

| Age | None | 1 | 2 | 3 | 4 | 5 | Average |
|---|---|---|---|---|---|---|---|
| 10–12 | 75% | 20% | 5% | 0 | 0 | 0 | 0.30 |
| 13–15 | 50% | 30% | 14% | 5% | 1% | 0 | 0.77 |
| 16 and over | 25% | 25% | 20% | 15% | 10% | 5% | 1.75 |
| **Overall, benchmark world** | 27.8% | 25.0% | 19.2% | 14.1% | 9.3% | 4.6% | **1.66** |
| **Overall, test region (seed 2026)** | 30.6% | 24.9% | 18.4% | 13.1% | 8.6% | 4.3% | **1.57** |

- The overall rows cover people aged 10 and over. Younger children hold none.
- The test region has a larger share of children, so its average is lower.
- Adults share one row because nothing yet supports a difference between adult ages.
- The numbers are invented. They set the start only and never steer what follows.

These values are in [design-defaults.json](../../../config/design-defaults.json). They move to `prototype-values.json` when code first reads them, because the engine loads that file.

## 2. How the values are used

| Value | Weighs on |
|---|---|
| Importance | Wanting: how attractive an opening is, and how much success or a setback matters |
| Commitment | Doing: the pull towards the next step, and how much cost the person accepts for it, such as lower pay, long training or a refused offer |

- Someone with high importance and low commitment is drawn to an option but put off by its costs. Someone with low importance and high commitment carries on although it means little to them.
- All of a person's aspirations share one limit on their weight in a choice. Five do not push harder than one, and no level of commitment makes an option certain.
- One option can help one aspiration and harm another. Both effects count, and the strongest are saved as reasons.
- Dormant aspirations add no pull. Blocked ones still do, so the person can take an opening when it appears.
- **Primary** is worked out when needed: the highest importance among the aspirations a person holds, ties included. Someone whose only aspiration matters little still has it as primary.

**What is possible, and what the person thinks.** The engine checks what is possible. An aspiration that is impossible for anyone in the era cannot form. If it is impossible only for this person and they have no way to know, it may form; the engine notes the fact for developers and tells the person nothing. The person's own estimate is worked out from facts they know, their past steps and setbacks, and a keyed draw for misjudgement. It is not stored as another value. A choice uses only the person's estimate.

**Two aspirations can share a catalog entry** if their targets differ, such as mastering nursing and mastering carpentry. The same entry with the same target cannot be held twice. Changing target ends one aspiration and forms a linked one.

## 3. Status and record

| Status | Set when |
|---|---|
| Active | The person is pursuing it, or would take a step if one came up |
| Temporarily blocked | Every step the person knows of is closed by something outside them |
| Dormant | The person has set it aside but still wants it |
| Fulfilled | The achievement test in section 5 is met |
| Abandoned | The person chose to stop, for any reason, including wrongly believing it impossible |
| Permanently unattainable | It truly cannot be achieved, **and** the person has learned or accepted that. This is final |

**Permanent events:** formation, every status change, rediscovery, and each change in importance or commitment of 10 points or more.

**Smaller changes** take effect at once and collect under the aspiration, grouped by cause. Each group keeps its total, its first and last dates and its first and last events. When the value is 10 points from the last recorded one, or the status changes, one event is written with all the groups. Changes that cancel out stay in the groups, so no cause is lost.

**Progress** needs no event of its own. A step is something already recorded, such as a qualification or a new post, and is linked to the aspiration. A stage of training is a completed course, or a completed year of a longer one. It is kept in the education history, not as a permanent event, so long training never looks like five years of inactivity.

**Reasons.** The strongest three are named on the event, as in the Stage 1A design (section 5.3). Every contributing group stays linked.

**Origins.** One aspiration can have several, from the list in N-010. A starting adult's origin is named only when a generated event supports it, and is otherwise "not recorded". Expect "not recorded" for most of them. Generated aspirations are marked as initialization, are possible when generated, and come with no invented past aspirations.

## 4. Reconsidering, ending and returning

- **A sixth aspiration.** The person weighs it against the five they hold. They can decline it, or first end one by their own recorded choice. The new one forms only once a place is free.
- **If the configured maximum is lowered,** nobody loses an aspiration. No new one forms until the person is below it.
- **Reconsideration** can end in keeping, raising or lowering either value, setting aside, or abandoning. Keeping resets the count and writes no permanent event.
- **Rediscovery** opens a new period in the same record and needs a free place. Skills, qualifications, experience and household means count as they stand on that day. Periods such as "three years in post" start again, and so does the setback count. Importance and commitment are set afresh from the reasons for returning. The earlier setbacks stay in history and affect the person's estimate of their chances.
- **A new, linked aspiration** is allowed after a fulfilled one whose result was lost, or after a permanently unattainable one if the world has changed. The old record keeps its status.
- **Fulfilment** changes needs by an amount that may be less than the person expected. No replacement is generated.
- **Tests start at formation.** Time and counts in every achievement test begin on the day the aspiration forms. None is generated, or forms, while its result already stands.
- **After rediscovery,** counts and total years since the first formation still stand. Only unbroken periods restart.
- **Having none** changes no need and lowers nobody's initiative.

**What M2 stores for M3,** where regret and the difference between contentment and directionlessness arrive:

- the change in needs the person expected from fulfilment, and the change they got;
- both values at every recorded event;
- offers, pay and training given up for an aspiration, linked to the choice;
- the dates since when a person has had no aspiration, and why the last one ended.

## 5. M2 list: 12 aspirations

**Approved by the owner on 2026-12-25 as a prototype list.** "Master a profession" takes any of the 35 occupations as its target. Grades are explained in [M2B employment](2026-12-25-m2b-employment.md), section 6: "qualified" here means the experienced grade, and a trainee is anyone in the initial grade.

| Aspiration | Meaning | What the person can do in M2 | Achieved when |
|---|---|---|---|
| **Master a profession** | Become highly skilled in one chosen occupation | Train, take posts in it, seek the senior grade | High proficiency, with either 3 years in a senior post in it or 10 years in the occupation |
| **Achieve professional recognition** | Be chosen for responsibility over others | Gain experience, apply for senior posts | Hired to a senior post against at least 2 other qualified applicants. The employer tells the person hired how many there were |
| **Lead an organization** | Run a workplace | Take senior posts, apply for the leading post | 3 years in the leading post of a workplace |
| **Mentor others** | Help people start in an occupation | Reach a senior or teaching post, stay where trainees work | 3 trainees become qualified while the person is senior or teaching there |
| **Become financially successful** | Live well by one's own work | Choose better-paid work, train for it, change jobs | Household means at 5 for 2 years while the person works |
| **Provide financial security** | Keep the household safe from hardship | Take or keep steady work, return to work, avoid risky changes | Household means at 3 or more for 5 years, with at least one other member |
| **Achieve financial independence** | No longer need a wage | Build up means, then retire | Means at 3 or more for 2 years after retiring |
| **Overcome personal adversity** | Recover from a recorded hardship | Look for work, retrain | After a job loss or means at 1: in work, with means at 3 or more, for 2 years |
| **Improve education** | Help more people finish their education | Train for education posts, seek the senior grade, stay where people are taught | 3 years in a senior education post, and 10 people finish a course there while the person is senior |
| **Expand healthcare** | Give a working life to care | Train for and hold healthcare posts | 10 years in qualified or senior healthcare posts |
| **Protect vulnerable populations** | Work for people at risk | Train for and hold social work, police, fire or paramedic posts | 10 years in those posts, qualified or senior |
| **Improve agriculture** | Give a working life to better farming | Train for and hold agriculture posts | 10 years in qualified or senior agriculture posts |

| Aspiration | Progress comes from | Blocked or delayed by | Also reconsidered when | Trade-offs |
|---|---|---|---|---|
| **Master a profession** | Training finished, grade raised, years in the occupation | No training place, no post within reach, low means | A place is refused; work in another occupation goes well | Lower pay while training; better offers elsewhere refused |
| **Achieve professional recognition** | Qualification, experience, reaching a final choice | Few senior posts; stronger applicants | Passed over for a senior post | Leaving a comfortable post; repeated refusals |
| **Lead an organization** | Senior grade, then the leading post | One leading post for each workplace, rarely empty | The workplace closes; someone else is chosen | Time away from mastering a craft; turning down secure posts |
| **Mentor others** | Senior or teaching post; each trainee who qualifies | No trainees; not yet senior | The workplace stops taking trainees | Staying put when a better-paid post is open |
| **Become financially successful** | Higher wage band, means rising | Few well-paid posts; no qualification; one wage for a large household | Means fall, or stop rising | Leaving work the person values |
| **Provide financial security** | Steady work, means reaching 3 | Job loss, low wages | A job is lost; another member starts earning | Giving up training or a riskier, better post |
| **Achieve financial independence** | Means rising; retirement becoming possible | Retirement opens at 55 and pays less than a wage | Each birthday from 55; means fall after retiring | Stopping work that still matters, or working longer than wished |
| **Overcome personal adversity** | A new job, retraining, means recovering | Few vacancies, low means | Another job loss | Accepting a post below the person's skill |
| **Improve education** | Qualification, senior grade; each person who finishes a course there | Few schools and senior posts; few students choosing to go on | The school or college closes; students keep leaving early | Lower means than other work would bring |
| **Expand healthcare** | Qualification, years in post | Long training; few places | A training place is refused | Years of low income while training |
| **Protect vulnerable populations** | Qualification, years in post | Few posts outside the larger settlements | A post is cut | Lower means than other work would bring |
| **Improve agriculture** | Experience, grade, years in post | Posts mostly in Fernhollow, and few of them | A farm closes | Fewer openings and a narrower choice of work |

- **Reasons are recorded the same way for all 12** (section 3): each formation, step, setback and ending points to the event behind it.
- **The last three describe a personal contribution,** not a change in society. Their 10 years, like those of "Master a profession", are a total, so a break in between does not cancel them.
- **"Improve education" counts courses people choose to take,** such as training or study after 16. Leaving school at 16 does not count, because it happens to everyone by date. The count shows the person was there, not that they caused each success.
- **Three need a small addition.** "Improve education" needs a record of who was senior where a course was finished. "Lead an organization" needs one post in each workplace marked as the leading one. "Mentor others" needs a record of when a trainee qualifies and who was senior there.
- **"Achieve financial independence" cannot be fulfilled until retirement is built** (section 4.15 of the M2 proposal, step 2).

### Considered and left out of M2

| Aspirations | What is missing |
|---|---|
| Become a community leader; create a social organization; reform government | Civic roles and institutions. The earlier draft named the first of these as an example |
| Become a respected expert; gain public recognition | Reputation |
| Establish a business | Business creation |
| Find happiness; discover purpose; achieve inner peace | Emotions and memories (M3) |
| Family aspirations other than financial security | Relationships, births and care (M3) |
| Fight discrimination; defend civil rights; eliminate poverty | Effects on society, beyond holding a post |
| Preserve history; inspire younger generations | Each would only repeat an occupation, or "Mentor others" |
| Creative aspirations | No creative occupation among the 35 |
| Accumulate extreme wealth | Means stop at 5, so it would copy "Become financially successful" |
| Supernatural and impossible aspirations | Deferred for all of Stage 1A |

## 6. Cost

**Volumes at 100,000 people.** Ages in the benchmark world run evenly from 0 to 90, so about 89,000 people are 10 or over. The first column uses the approved mix by age, so it replaces the 156,000 in the M2 proposal once the owner's Benchmark section arrives.

| | Stated mix | Everyone 10 and over at five |
|---|---|---|
| Aspirations held | 147,000 | 444,000 |
| Loading them all, once for each advance | 0.34 s | 0.85 s |
| Scoring each one against 3 options at every firing | 0.87 s | 1.96 s |
| Memory | 24 MB | 57 MB |
| Permanent events a year, at 0.15 for each one held | 22,000, or 0.4 s | 67,000, or 1.1 s |

The time and memory rows come from one small throwaway script with invented data, outside the engine and not in the repository. It had 88,000 people and used the earlier mix, about 154,000 aspirations, so the first column's times and memory are slightly high. Times are medians of five. They show the scale, not a result. The 0.15 is an estimate: about 0.03 for forming and ending, 0.04 for other status changes and 0.08 for recorded changes in value.

What follows for the design:

- **Aspirations stay in memory during a run.** Reading them one person at a time took about 21 s for a year in the same script.
- **The cost of a firing must not grow with the number held.** Each person keeps one combined weight for each kind of option, worked out again only when an aspiration changes. The separate contributions are worked out only when a choice is committed, so the reasons are still the real ones.
- **Loading is paid once for each advance,** so many short steps cost more than one long one.

The budget and the benchmark runs, both waiting for the owner's Benchmark section, are in sections 4.13 and 4.14 of the [M2 proposal](2026-12-25-m2-architecture-proposal.md).

## 7. Tests

The 15 required tests are ASP-01 to ASP-15, and ASP-16 to ASP-21 cover the later rulings. All are in the [acceptance criteria](../../../qa/design-acceptance.md), each with its milestone.

## 8. Open questions

None at present.

**A limit to know about.** Nobody dies or falls ill in M2 and technology is fixed, so none of the 12 is likely to become truly impossible. M2 can test "permanently unattainable" only with a prepared case.
