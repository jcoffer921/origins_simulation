# Origin — Millennium Simulator

**Stage 1A · Ordinary lives and a browser observer**

**Version 1.3 · December 25, 2026 · For the owner and the coding agent**

**Status:** M1 is approved and authorized ([M1 plan](../plans/2026-12-25-stage1a-m1.md)); the rulings in section 11.1 are confirmed. Later milestones and the open rows of section 11 are not approved. It replaces the earlier text-observer draft of this file. Domain docs win over it.

**Authorization** — M1 runtime work and local commits are authorized (2026-12-25). Pushes, new dependencies, M2 and Unity work each need separate permission.

## 1. What this stage must prove

**Is an ordinary family’s century worth following?** Pick a household in 2026, bookmark its members and advance to 2126. Can you explain the turning points in their lives from evidence a player could see? Do the children’s choices reflect their circumstances while leaving room for surprise? Would you choose another household and run it again? **Until partners are built this cannot be judged over a century,** because no new couples form (section 8).

The engine runs the same experiment with the browser open, closed or never started. The observer lets one local tester control time and inspect records. Nobody needs to intervene to keep the world moving. A family can split up, leave the region under an approved migration policy, or die out. Each is a valid result.

**Deliverable** — A repeatable one-region simulation, a local browser observer, automated regression checks, a reproducible performance report and a short owner review across at least three seeds. Unity and Stage 1B both wait for a successful checkpoint and a separate decision from the owner.

### 1.1 Authority and decisions

The approved domain documents and explicit owner decisions govern the project. This plan uses the supplied Stage 1A draft and the first-playable and budgeted AI plan v1.2. The coding agent must check the repository versions before implementation. Record a conflict for the owner if the documents disagree.

| Status | Meaning for Stage 1A |
|---|---|
| **Confirmed** | The engine validates and writes world state. Individuals retain their own records. NPCs act from their knowledge. The living cap, reservations, autonomy and applicable NPC rules remain in force. |
| **Proposed** | All implementation choices, example values, test fixtures and scope limits below unless explicitly marked otherwise. |
| **Open** | Decisions in section 11. A suggested answer does not approve a rule. |
| **Superseded** | No canon changes in this draft. Approval would replace the Stage 1A text-only observer requirement with the local browser observer. The headless engine and text exports remain available. |

### 1.2 Scope boundaries

| Include in 1A | Defer |
|---|---|
| Three fictional settlements, households, school, work, friendships, partnerships, care, illness, loss, migration policy and family history | Real geography, changing technologies, full career catalog, prices, markets and political institutions |
| Rule-driven choices, saved causes and a view limited to what a player can know | Simulation Agent calls, Overseer inference, budgets and provider integration |
| Local browser controls, family trees, timelines, comparisons and diagnostics | Unity scenes, character art, animated maps, character controls, multiplayer and public hosting |
| Ordinary disagreements, competition, broken promises and separations | Deliberate violence, theft and justice systems, until the Crime milestone ([mysteries.md](../../mysteries.md), MYS-002), which now comes before partners (section 8). Its first step, theft at work without a player page, is built for new worlds (J2a.2a, 2026-12-31). Abuse, ideology and detailed memory distortion |
| Ordinary lives with the supernatural need neutral | Origin, starting power distribution, powers, eligibility, grants, warnings, succession and Singularities |

Existing engine protections continue to apply. Omitted actions have no execution path in this experiment. Power distribution belongs to the Stage 1B discussion. Keep the wider first-playable rules intact.

## 2. The first session the owner should be able to run

1. Launch the local observer and choose **New test world**. Enter a seed or accept a generated one. Save the seed, configuration and rules version with the world.
2. Start in **Player knowledge**. Pick a settlement and a household before seeing the future. Bookmark a person and the family. Note what each adult does and what the children know about their circumstances.
3. Advance a month, then a year. Open a change in the family timeline. Follow links to the people, workplace or earlier events that help explain it.
4. Advance a decade. Compare two relatives’ schooling, relationships, work and moves. Pause a longer run, save, reopen it and continue to the original target.
5. Advance to **2126** (once partners exist, section 8). Read the combined family report, including branches outside the original household. Identify a turning point, its consequences and anything the player cannot know.
6. Record the player-view assessment before opening **Developer**. Inspect the same events and compare actual causes with the explanation the player saw. Distinguish plausible uncertainty from missing evidence or a broken rule.
7. Repeat with at least two other seeds using the same selection method. Keep uneventful runs and extinct families in the review.

**Example of a useful finding** — A teacher loses her job in Millbrook and later relocates to Harbour. The public timeline shows the school closure and the move. Her sister’s offer of a room is a private reason, so the player view never shows it. The developer view shows whether that offer actually affected the decision. If the teacher had no way to know about the room, the choice is a simulation bug. If only the player view omits it, the missing explanation is appropriate. This example is a test case, never a required storyline.

## 3. World and population

### 3.1 Reproducible starting world

| Setting | Proposed fixture | What to verify |
|---|---|---|
| Calendar | 2026 through the same calendar date in 2126 | Age transitions, anniversaries and leap dates follow one engine calendar. |
| Population | About 2,000 living individuals and a cap around 2,600 | One record per person. Starting households, dependants, occupied places and reservations reconcile. |
| Settlements | Three with different sizes, prosperity, schools and job availability | People have real reasons to stay or move. No settlement guarantees success. |
| Work | 35 occupations in a few sectors | A fixed 2026 catalog can support changing vacancies, openings and closures. |
| Starting history | Mixed ages, existing families and relationships, education, jobs and a short recorded past | Starting facts agree with dates, family links and qualifications. Mark generated history as initialization. |
| Configuration | Save a versioned preset, world seed and review policy | A repeat run can be reproduced without relying on the browser’s settings. |

These values describe a synthetic test. They establish neither Earth’s population nor the production cap. Record unmet staffing and housing assumptions explicitly. Avoid generating ideal households just to fill every vacancy.

### 3.2 Population accounting and migration

**Confirmed under W-006** — Count living people individually. Track capacity reserved for expected children and eligible restorations separately. Use the existing engine policy for reservation windows. Moving between locations never frees a global living place.

At every committed change, reconcile living people plus all distinct reserved places against the applicable cap. A successful birth or restoration converts its own reservation to living occupancy once. A household move cannot duplicate reservations. Adoption links an existing child to carers and does not create a person. In development diagnostics, show living, reserved by reason, available and total as separate numbers.

**Proposed first run** — Allow moves among the three settlements. Keep the outer boundary closed for the baseline. This isolates births and deaths and makes population decline easier to diagnose. The supplied draft instead allows departures, retires emigrants and frees a slot. That shortcut needs an explicit regional exception.

**Proposed second experiment, subject to approval** — Test limited arrivals and departures in a separate preset. Define regional residency separately from global living status. Preserve identities, kinship, obligations, pregnancies and history across moves. Count returning people once. Validate capacity before admitting new people. Show out-of-region status separately from death and family extinction. Never create arrivals to rescue a declining story. If the test freezes emigrants, document the loss of information and prohibit unsupported returns until a continuation policy exists.

**Gestating parent dies (CONFIRMED)** — The rule is in [worldbuilding.md](../../worldbuilding.md) (W-006, *Pregnancy when the gestating parent dies*): reservations are kept while restoration of the parent or a viable outcome remains possible, surviving children take their places, the pregnancy is lost and its places released if no viable outcome is under way when the restoration window ends, and only the engine decides. The code does not follow it yet: it marks these cases `needs_canon_review`. M3 implements the rule before births are enabled. **Open:** when a pregnancy can medically survive the parent, especially after an irreversible death, which has no restoration window. A browser command cannot decide any of this.

## 4. Building an individual life

### 4.1 Records and boundaries

| Record | Stage 1A representation |
|---|---|
| Identity and continuity | Stable person ID, dates, life status, household and settlement history. Preserve deceased people for lineage and timelines. |
| Personality | Exactly three traits from the approved set of 72 under N-009. Keep temperament hidden. A supported trait replacement records the old trait, new trait and cause. |
| Needs | Physical, safety, social, psychological and developmental needs. Keep the supernatural component neutral. |
| Ambition | Zero to five aspirations under N-010, each with an importance and a commitment, changing with experience. Past ones are kept. Omit supernatural and impossible ones. |
| Learning and work | Distinguish aptitude from earned proficiency. Track school, training, applications, employment and retirement under N-011. |
| Connections | Track affection, trust, respect, resentment and familiarity in each direction under N-012. Keep biological, adoptive, guardian, partner and household links distinct. |
| Resources | A proposed household means level from 1 to 5 with documented changes for work, job loss and retirement. Household splits are not in M2. No price economy. |
| Health and care | Good, ill or chronic as prototype states. Record injuries, recovery, care requirements and support separately where needed. |
| Experience | In M2, an experience changes a person once, when it happens ([M2B history](2026-12-25-m2b-history.md)). From M3, up to 20 salient memories as an initial tuning value. Record why an experience remains influential. Retiring a memory leaves the historical event intact. |
| Knowledge | Track facts the individual has learned, their source and when they became known. Keep NPC knowledge, player knowledge and engine truth separate. |

Children begin with their own histories. They may inherit tendencies and experience consequences of family circumstances. They never inherit guilt, eligibility penalties or a copied personality. Identity characteristics cannot stand in for ability, competence or morality.

### 4.2 Opportunities and choices

Use the draft’s opportunity-based approach. A vacancy, an illness, a new acquaintance or an approaching graduation presents a situation. Each NPC considers feasible actions from their own information. This keeps the reasons inspectable without requiring a long-range planner for every person.

1. Establish the trigger, time, participants and facts each actor could know.
2. Generate feasible actions, including waiting, declining or staying where applicable. Validate age, consent, capacity, qualifications and existing obligations.
3. Score the options using relevant needs, personality, any aspirations, skills, relationships and memories. Keep the contributions that actually influenced the result. Use seeded variation where the rule allows it.
4. Resolve competing claims in a stable order. Recheck constraints at commitment. A vacancy cannot go to two successful applicants. An unsuccessful applicant can reconsider later.
5. Commit the outcome, changes, reasons and follow-up work together. Notify affected people when the information can plausibly reach them. Schedule immediate reviews for consequential changes.
6. Preserve the distinction between an external event, a response and a consequence. An accident may have no choosing actor. A refusal is a legitimate outcome.

### 4.3 Life systems

| System | Minimum playable behavior | Cases to exercise |
|---|---|---|
| Childhood and school | Attachment, schooling, early friends, changes in care | Loss of a carer, new household, interrupted schooling |
| Education | Continue, train, switch paths or stop | A capable student lacks means or chooses another goal |
| Work | Look, apply, compete, accept, withdraw, stay, seek or decline promotion, resign, change jobs, retire, lose work, return | A closure affects multiple households. Business creation uses a limited workplace rule if included. |
| Friendship | Meet through proximity, school or work. Grow closer, drift or quarrel. | One person remains attached while the other withdraws |
| Partnership | Familiar adults can court, commit, separate or reconcile | Formation and reconciliation require mutual agreement. Either person may leave. |
| Parenthood | Try, wait, decline or pursue adoption. Use approved pregnancy rules. | No forced parenthood or automatic marriage. Scarce capacity never dictates a person’s desire for children. |
| Mobility | Weigh a move against work, ties, care and means | Individual wishes conflict with a household move. Dependants retain valid carers. |
| Health and grief | Illness or injury, care choices, help from others, recovery and prolonged grief | A loss affects people differently and can change future choices |
| Personality | Permit an approved change after repeated or severe experience | Exactly three traits remain. The recorded cause predates the change. |
| Death and succession of care | End active obligations, archive facts, handle dependants and apply N-016 | No living relative, simultaneous deaths, outstanding pregnancy or estate |

A child must have a valid care arrangement after loss. Use an approved fallback when relatives are unavailable. If the fallback or a simplified estate rule is missing, seek a domain decision before that path goes live. A simplified means level cannot silently determine legal inheritance.

## 5. Time, evidence and reproducibility

### 5.1 How the clock advances

- Use the existing engine clock, event ordering and seeded draws. Persist the policy version, pending work, occurrence counters and last processed time. Browser refreshes, bookmarks and diagnostics consume no simulation randomness.
- A time control requests a target date. Process due work in the same order whether called once for a century or repeatedly in smaller steps. Review intensity depends only on saved simulation rules and world state. Machine speed controls how long the tester waits.
- Reuse the scheduler’s stable ordering by time, priority, subject and sequence. Interrupt routine intervals for deaths, births, school deadlines, vacancies and other time-sensitive changes. Invalidate stale future work after moves, deaths or changes in eligibility.
- Account for time alive and exposed to each condition. Split an interval when its conditions change. Time spent dead is excluded since M0; keep its regression tests even though restoration is unavailable to the tester in 1A.
- The reported quarterly need values clustered around 0.17–0.83. Measure the current distribution before setting thresholds. Test that every intended response can actually occur, including for quiet people: a processing level sets attention, never what a person can reach. Avoid hard-coding those observed bounds.

**Why quarterly reviews need care** — For an independent monthly event of constant probability *p*, the chance of at least one occurrence over *m* months is **1 − (1 − p)ᵐ**. This says nothing about the date of the first event, repeated events or a later decision that depends on it. A February hiring opportunity that closes in March cannot wait until April. Schedule time-sensitive opportunities at their actual dates or use an equivalent validated event process. Preserve repeated opportunities where they matter.

Require identical world results for stepping and skipping with the same seed, rules, settings and inputs. Across different review policies, compare opportunity rates, waiting times and outcomes. Exact equality between genuinely different policies is a separate design question.

### 5.2 Event-driven processing

**Approved by the owner:** event-driven processing replaces the quarterly review of quiet people, provided individual autonomy, spontaneous opportunities, progression, deterministic replay and historical continuity are preserved ([Phase 1 design, section 16](2026-12-24-phase1-technical-design.md)). The mechanism below is **proposed**.

A quiet person is processed only when something is due for them. A retired person with a stable life costs almost nothing between such dates, yet still acts on their own.

| What makes a person due | Examples |
|---|---|
| A date already known | School start and finish, an age threshold, retirement, the end of a recovery or care period |
| Something others do or the world does | A vacancy they could learn of, a closure, a death, an invitation, a household member's move |
| Their own initiative | Each person holds their own drawn date for next looking for something: company, a change of work, a reconciliation, a new aim |
| The unexpected | Each person holds their own drawn date for the next chance event, such as illness, injury or an encounter |
| A need reaching a threshold | The date is worked out from the saved value and the drift formula |

- **Autonomy.** Initiative dates mean nobody has to prompt a person. No group or cohort stands in for individuals, and each keeps their own record and history.
- **Needs.** Save a value and its time. Work out the current value when read. Reading writes nothing and draws nothing.
- **Draws.** Key each draw to the seed, person, kind and occurrence number, never to when the engine happened to look.
- **Changed circumstances.** When an event changes a rate, such as a move or a new job, replace the affected future dates at that event, in scheduler order. Cancel dates that no longer apply.
- **Levels.** Active and high-impact people keep periodic reviews as well as due events.

The code still reviews quiet people quarterly until M1 is authorized and built. M1 builds the scheduling; each later milestone adds its own due sources. The Stage 0.5 estimate of 9 to 11 seconds per year is withdrawn: it was never built or measured. Measurements of the M1 scheduler are in the [M1 report](../../benchmarks/stage1a-m1-report.md).

### 5.3 What makes events explainable

Build the event record in the first milestone. It is needed long before the final family report.

| Field group | Required information |
|---|---|
| Event identity | Stable event ID, simulation date and ordering key, type, rule version |
| Participants | People and relevant household, workplace or location IDs with roles |
| Causal evidence | Trigger, links to relevant earlier events, chosen action where applicable and up to three contributing reasons. An event that records several small changes together links to all of their causes |
| Consequences | Committed changes and resulting opportunities or obligations |
| Visibility | Which facts or reasons can be revealed, on what evidence and from which date |
| Developer detail | Rule identifier, constraints, relevant scores and seeded outcome where needed for diagnosis |

A significant event must have a recorded cause or rule explanation. The public explanation may say **Reason unknown**. Use factual templates from saved evidence. Never invent motives after the fact. Keep high-volume scoring traces optional and separate from the durable history. Record sufficient evidence to understand a choice after working memories expire.

**Example audit** — A person applies for teaching work. The reasons recorded at application can include training, a stated aspiration and knowing about the opening. The later hiring decision has its own causes. A family timeline should never claim the applicant chose to be hired.

## 6. Browser observer

### 6.1 Design for one local tester

Use a desktop browser with a persistent top bar for world, simulation date, current view, run status and time controls. Keep the selected person or family visible while navigating. Show a clear **PROTOTYPE** label and an unmistakable developer-mode banner. Provide readable lists as an alternative to charts and trees. Use keyboard-accessible controls, legible status text and explicit empty, loading, blocked and error states.

| Surface | What the owner can do | Earliest milestone |
|---|---|---|
| World overview | See the date, population and changes over time. Inspect births, deaths, household counts and appropriate demographic trends. | M1; meaningful trends M3 |
| Settlements | Compare three settlements by population, education, employment, advertised vacancies and moves. Select a settlement to filter the directory. | M2 |
| People | Search known people, filter by settlement, age group or occupation, open a profile and bookmark it. | M1; occupation M2 |
| Family | Follow parents, children, guardians, partners and siblings through a tree or list. Expand one branch at a time. | M3 |
| Life and family timelines | Read events in order, follow causes and participants, filter by decade or person and return to the prior selection. | M1, expanded in M4 |
| Clock and saves | M1: advance by month or year, save and reopen one world. M5: pause, resume, stop, decade, century and target date, save copies. | M1, completed in M5 |
| Developer diagnostics | Inspect reservations, queue length, processed events, rate, memory, CPU, database growth, rule traces and failed checks. | M1, performance measures M2, expanded in M5 |
| Player knowledge | Read only supported facts, known connections and public explanations. Run the formal review without developer access. | M1 |

**Family report** — Anchor a report to the bookmarked people and their family links, independent of household IDs and surnames. Define the included branches and let the tester expand partners, adopted children or guardians. Combine births, partnerships, education, work, moves, illness, loss and deaths chronologically. Show a shared event once with links to each participant. Keep childless branches visible. Distinguish a known end to a branch from an unknown outcome.

**Illustrative interaction** — Select a household in Millbrook, bookmark a child, advance ten years and click the child’s first job. Open the earlier training decision and then the family’s move. Return to the timeline without losing the selected decade. This is the first usability test for navigation.

### 6.2 Two knowledge views

| Question | Player knowledge | Developer |
|---|---|---|
| What is visible? | Public facts, as listed by event type below | Full committed truth, hidden attributes and rule evidence |
| Why did someone act? | Only public reasons, as listed below | Recorded triggers, alternatives and contributing factors |
| How does search work? | Search permitted records and fields only | Search all appropriate world records |
| What if an event is private? | Omit it entirely if its existence is private. Show uncertainty only when the event itself is known. | Display its actual visibility rule and source. |

**Proposed viewpoint** — A well-informed neighbour who is not a person in the world. It sees public facts, including names, kinship and who shares a household. It witnesses nothing private and nobody tells it anything, so what it sees is fixed by the event type. For small moments between people it is fixed by the act and the place ([M3 design](2026-12-27-m3-how-people-affect-each-other.md), section 1; owner, 2026-12-27). A bookmark grants no special knowledge and changes no NPC behavior.

| Event | Player sees the event | Player sees a reason |
|---|---|---|
| Birth | Public | No |
| Death | Public | A broad cause only: old age, illness, injury or unknown. The illness is named only if it was already public |
| Partnership formed or ended | Public | No |
| Friendship, courtship, quarrel, trying for a child | Private. An outward act in a public place is a small moment of its own (below) | No |
| Small moment, from M3: a real outward act in a public setting, which needs no witness. Inside a Trading or Kitchen is public (owner, 2026-12-27) | Public on the pages of the people involved and in the bookmark summary. Never in the news, counts or search | Never, not even "Reason unknown" |
| Public routine, from M3, such as regular lunches (owner, 2026-12-27) | As a small moment: "Often seen together, 2027 to 2029". Private visits never show | Never why it stopped, or that contact ended |
| The newest public moment of two people, from M3 (owner, 2026-12-27) | "Last recorded together in 2029". Left out for people who share a household or workplace | No |
| Attraction preference, neighbor groups (owner, 2026-12-27) | Private: never shown, hinted at or counted | No |
| School start, start of high school, graduating, dropping out (owner, 2026-12-27) | Public | Only a public earlier event |
| Hiring, retirement, job loss | Public | Only a public earlier event, such as a closure |
| Leaving a job, for another or for none | Public, always as "Left job". The wording never tells which, and never says that there was no new job | Only a public earlier event |
| Leaving a post and starting another at the same workplace on the same day (owner, 2026-12-26) | Public, as one event in place of both, such as "Moved to a senior post at Fernhollow Farm 1". It counts as one change | No |
| Gender (owner, 2026-12-28) | Public, on a person's own page only, beside their age, in every world. Not in lists, search filters or news. It is only shown, and no choice reads it from there | No |
| Leaving a job and starting one of a lower grade in the same occupation on the same day (owner, 2026-12-28) | Public, as "Stepped down to an experienced post at Fernhollow Farm 1". At another workplace "Left job" is shown too. Someone who was out of work first is "Hired". New worlds only | No |
| Move | Public | Only a public earlier event, such as a closure, new job, death or partnership |
| Illness or injury | Public from the day it stops work or school, dated that day. The onset date stays private | The illness or injury itself |
| Conception and pregnancy, including after the birth | Private | No |
| Rising from the initial to the experienced grade | Public, as "Promoted" | No |
| A promotion that was offered and declined, or not offered (owner, 2026-12-27) | Private | No |
| Being exposed to an event through one's household | Private | No |
| Advertised vacancy: workplace, settlement, occupation, grade, requirements, pay band when disclosed, opening date, deadline | Public. It shows only its deadline, and moves to the past notices on that date, cut or not (owner, 2026-12-27) | Only an announced closure of that workplace |
| Workplace closure (owner, 2026-12-26) | Public, from its announcement, with the day it closes | No |
| New workplace (owner, 2026-12-26) | Public | No |
| A post being cut (owner, 2026-12-26) | Private. The lost job itself is public | No |
| Job application, applicant, ranking, score or number of applicants | Private | No |
| Job offer, acceptance before work starts, refusal, rejection or withdrawal | Private | No |
| Notice of resignation, until the job ends | Private | No |
| Private recruitment | Private | No |
| Training | As school, with the kind of place and the field, such as "college: nursing" (owner, 2026-12-27) | Only a public earlier event |
| Restoration (test fixtures only) | Public | No |
| Processing levels, placeholders, settings, catastrophe marks | Developer only | No |
| Adoption or change of carer | Public | Only a death |
| Aspiration: forming, any change, ending or return | Private | No |
| Trait change | Private | No |

An event type without a row is hidden from the player view. Profiles show name, age, kinship, household, settlement, school and job; they never show traits, needs, aptitude, aspirations or their importance and commitment, feelings, household means or whether a death was reversible. A birth shows the child and the parents, with the biological, adoptive or guardian distinction. Lineage visibility follows LG-001 and LG-005. Hidden events cannot be discovered through search, statistics, exports, family trees or any other indirect response. Developer inspection changes no simulation state, NPC knowledge or player knowledge. These rules cover the Stage 1A observer; Origin's own gameplay visibility gets a separate specification, and the design must let that knowledge grow from in-world experience and authorized abilities.

A public reason is a link to a public earlier event that actually contributed. It never reveals a private factor, and otherwise the view says **Reason unknown**, but only for a surprising event (owner, 2026-12-26). **The list (CONFIRMED):** left job, job loss, leaving school or training early, move, migration, adoption and change of carer. Other events show no reason unless a public one is linked, whether or not a private one exists. Household events are visible to the people in that household and to developer mode, not to the player view. Where an event becomes public later, keep the date it did. A cause published after its effect is linked only once the connection itself has also been made public, because the link shows that the cause already existed; a death still names only an illness that was already public. Publishing an event never changes the public key of another. Reopening a historical view must not reveal facts before then.

Enforce these rules in the engine-facing read service before sending data. Filter search results, family links, tooltips, counts, charts, exports, error details and event links as well as profile fields. Never send hidden values to player mode for the browser to conceal. A public career change never hints at a private aspiration behind it. A vacancy notice never reveals recruitment activity through its status, number, dates or counts, apart from the limit named in [M2B employment](2026-12-25-m2b-employment.md), section 7, and those below. Seeing a notice gives no NPC knowledge of it. Use separate caches per world, snapshot and view. Discard developer data on a view change. For the formal assessment, start a fresh player-only session with developer routes unavailable. Assess question 2 before unlocking diagnostics.

**Limits accepted (CONFIRMED, owner, 2026-12-27).** A careful reader can work these out from public dates: that "Job: Not known" means no job; that "Retired" with no workplace means no job that day; that a lost job with no closure linked was cut; and, rarely, that a post was about to end because no notice followed. Whether someone is looking for work, and why, stays hidden. Copies of a world showing its future, and a save that other programs can read, are accepted for the prototype. Details: [privacy audit](../../benchmarks/stage1a-privacy-audit.md).

**How the pages keep to this (CONFIRMED, owner, 2026-12-27).** An event's address is made from its date, never the time of day. Each kind of event lists the roles it may name; anyone recorded in another role is left out, and their page does not show the event. Small moments have a list of their own, which news never reads, and none is ever given as a cause. A permanent test removes every private record from a copy of a world and compares every answer (`tests/test_private_records.py`).

**Public numbers (accepted, owner, 2026-12-28).** Every person and post has a public number that follows no order. Pages, addresses, bookmarks' links and searches use only that one, and lists go by name. It is worked out from the save's own identity, so a copy of a world has other numbers ([report](../../benchmarks/stage1a-births-deaths-numbers.md)).

## 7. Engine and browser integration

### 7.1 Proposed implementation

| Component | Responsibility |
|---|---|
| Existing Python engine | Own clock, commands, NPC decisions, rules, persistence, validation and deterministic scheduling |
| SQLite save | Preserve one authoritative world with current state, durable history, reservations and pending work. Reuse existing save and migration conventions. |
| Local page server | Serve plain HTML pages and form controls from Python’s standard library (`http.server`). No new dependencies. |
| Browser | An ordinary desktop browser. No separate client program in the first version. React, TypeScript, FastAPI and a JSON API wait until something needs them. |
| Test harness | Run automated centuries, compare canonical state, produce reports and measure performance independently of the browser |

The simulation and the observer use the existing standard-library setup. Avoid a second simulation implementation in the browser.

The page server binds only to loopback, accepts only its own origin and requires a session token on anything that changes state. It uses controlled save identifiers and exposes no filesystem paths, SQL or general-purpose commands.

### 7.2 Proposed interface contract

These describe capabilities for planning, written as routes relative to `/api/v1`. The first version serves the same capabilities as HTML pages and forms. A versioned JSON interface comes when a second client needs it.

| Request | Purpose and constraints |
|---|---|
| `POST /worlds` | Start a named test world from a seed and approved preset. Return its ID, initial date and configuration version. |
| `GET /worlds/{id}/summary` | Return a committed, view-filtered snapshot with settlement summaries, date and revision. |
| `GET /worlds/{id}/people` | Return a filtered page of people using a stable cursor. |
| `GET /worlds/{id}/people/{person}` | Return the permitted profile with links to related resources. |
| `GET /worlds/{id}/families/{anchor}` | Return permitted relationships for bounded branches, with an expansion cursor. |
| `GET /worlds/{id}/events` | Page through a permitted person or family history by date and type, including visible reasons. |
| `POST /worlds/{id}/runs` | Request advance to a target date. Return an operation ID immediately. |
| `GET /runs/{run}` | Report committed date, target, progress, status and any safe error. Polling never advances time. |
| `POST /runs/{run}/controls` | Request pause, resume or stop. Acknowledge after a safe boundary. |
| `POST /saves` and `POST /saves/{id}/open` | Save a consistent copy or open a validated slot while the world is quiescent. |
| `GET /worlds/{id}/diagnostics` | Return developer-only performance, queue and validation details. |

Store bookmarks, display settings and review notes outside the simulated world, keyed by save identity. A bookmark follows the original person even if a household changes. An unrelated save must never inherit the selection just because it reuses a numerical ID.

### 7.3 Reliability and responsiveness

One writer and safe saves apply from M1. Command IDs, pause and stop, reconnection, paginated revisions and extra save slots are added at M5, or earlier if a long run makes one necessary.

- **One writer.** Route mutations through one engine owner per live save. Reject conflicting handles and concurrent advance requests. Record command IDs so retries cannot duplicate a new world, a time skip or a save operation. Reject stale commands against the wrong world or revision.
- **Responsive controls.** Let a worker advance time while the adapter answers status queries. Pause at committed work boundaries. Resume retains the target. Stop clears the outstanding target and preserves committed progress. Report the actual date and pending work accurately, including unfinished events at the same timestamp.
- **Reconnect.** A dropped browser connection does not repeat a command. Reattach using the operation ID. Show whether the run is active, paused, finished, stopped, blocked or failed. After a worker failure, report only durable progress and require an explicit resume.
- **Consistent reads.** Present a stable committed revision per report. If a revision expires during pagination, refresh explicitly. Never hold a database read open for an entire century skip.
- **Safe saves.** Default to a new slot. Require explicit overwrite intent for an existing slot. Validate replacements before discarding the prior save. Failed writes leave the last valid world usable. Opening an older save is a deliberate load with its own run identity.
- **Bounded data.** Request only visible rows, a chosen branch and a time window. Refresh status separately from the family report. A century run must not stream every NPC review into the browser.

The later Unity client could reuse these operations and data definitions. Whether Unity uses the same local transport, a different process bridge or a revised engine remains open. This stage commits to a clear boundary and a tested contract.

## 8. Build order and review points

**Order of what remains (CONFIRMED, owner, 2026-12-28, after his play test). It replaces the order made earlier that day.** This is an order, not an authorization: each step still needs its own. **Reason:** the game needs a mystery the player can solve.

**Newer order (CONFIRMED, owner, 2027-01-01). Where it differs from the list below, it wins:** friends and partners, with who knows and believes what, then families, then the rest of the jobs (J2b, J3). This replaces "births before partners". [One Millbrook street](2027-01-01-millbrook-street.md) is stopped and kept. **Open:** what follows the jobs, and the place of the steps that stood between friends and partners (step A part 5, step B, the second privacy check, the M2 speed check). None of it is authorized ([plan](2027-01-01-friends-partners-and-who-knows-what.md)).

**The play test (owner, 2026-12-28):** asking is only slightly more interesting. It still feels like reading. Answers are vague and repetitive, and lead nowhere.

1. **Three handwritten theft cases to play,** all examples outside the game and easy to throw away.
   - **The first, played (owner, 2026-12-29):** entertaining. Following truths and lies to an answer works. What is missing is graphics and real gameplay, because the player only clicks questions and reads.
   - **The second (CONFIRMED, owner, 2026-12-29)** tests how a case should be **played**: walking, looking, talking, time, comparing and accusing. Accepted as that test (owner, 2026-12-29): `tools/kitchen_case.py`.
   - **The third (authorized by the owner, 2026-12-29)** tests whether real graphics make a case more fun. Its look is accepted (owner, 2026-12-29). It also tests saying a theory to somebody before it counts. Played (2026-12-30): he stayed focused, but ran out of time and named the wrong person. A timeline, a notice with half an hour left and a recap were added since: `tools/heron_case.py`.
   - **After his replay of the third (CONFIRMED, owner, 2026-12-30):** a small test in that case of people moving in place. Whether walking between spots comes before or after theft, he decides after playing it. The test is built, off unless asked for; walking is not authorized ([plan](2026-12-28-theft-living-world.md#residents-who-act-on-their-own)).
2. **Theft in the living world,** which waited for the result of the second case. It now waits until the owner has played the third (CONFIRMED, owner, 2026-12-29) ([design](2026-12-28-theft-living-world.md), a proposal; [MYS-002](../../mysteries.md)).
   - **Around it (CONFIRMED, owner, 2026-12-31):** step 1 of [daily places and times](2026-12-30-daily-places-and-times.md), the rule, comes before theft. Step 2, going out to the library, comes after it. **Of the [jobs plan](2026-12-31-finish-jobs.md), only J1 and J2a with its fix J2a.1 come before theft, which is now called J2a.2. J2b and J3 come after it (CONFIRMED, owner, 2026-12-31; this replaces "jobs are finished first").** Each needs its own go-ahead. Of J2a.2, the first step, J2a.2a, is accepted ([report](../../benchmarks/stage1a-j2a2a-theft-truth.md)), and the second, three cases to play outside the game, was not enough to investigate yet ([report](../../benchmarks/stage1a-j2a2b-playable-case.md)). Three new ones with more questions, step K2, await his play test ([report](../../benchmarks/stage1a-k2-questions.md)). Step 1 is built and awaits review ([report](../../benchmarks/stage1a-daily-places-step-1.md)).
   - **Theft stops here (CONFIRMED, owner, 2027-01-01):** the gate of its last test is not met. What is built stays, and it returns only if the owner says so. [One Millbrook street](2027-01-01-millbrook-street.md) was to come next, before J2b and J3, until the newer order above.
3. **Families, first part:** births, deaths, and grown children leaving home ([design](2026-12-28-families-part-1.md), on hold: nothing to build). The two jobs it needs are done and accepted: births and deaths without reloading the job market, and public numbers that follow no order ([report](../../benchmarks/stage1a-births-deaths-numbers.md)). No births or deaths happen in ordinary worlds yet.
4. **A child runs away** ([MYS-001](../../mysteries.md)).
5. **The rest as before, in this order:**
   1. step 6 (report) of [social life part 1](2026-12-27-social-life-part-1-plan.md)
   2. Part 2 (friends)
   3. step A, part 5, with household means ([plan](2026-12-26-m2b-step-a-plan.md))
   4. step B
   5. the second privacy check
   6. the M2 speed check, with the social parts switched off, so it times M2 alone. It decides timing only. The `silence` check is brought forward to it
   7. partners, romance and the rest of M3

What followed M3 stays as it was: M4, then the rest of M2 (step A part 4, how to leave a job, and step C, with which the full M2 gate finishes), then M5.

**No new couples until partners are built (CONFIRMED, owner, 2026-12-28).** Babies come only from couples who already exist. **So a century cannot be judged before then:** births end after about 25 years, and in a rough forecast fewer than 25 of 2,000 people are left in 2126 ([forecast](2026-12-28-families-part-1.md#7-how-often-forecast-for-2000-people)).

**What this order breaks in the documents** is listed in the [families design](2026-12-28-families-part-1.md#12-what-the-new-order-breaks) and the [theft design](2026-12-28-theft-living-world.md#10-what-this-touches-in-other-documents), and waits for the owner.

**Done and accepted:** step A parts 1 to 3; steps 1 to 5 of social life part 1; argument subjects; the first version of [asking people](2026-12-28-asking-people.md) (2026-12-28, 9a62323); births and deaths without reloading, and public numbers (2026-12-28, a317044).

- **CONFIRMED:** the parts of M2 that M3 does not need come after it.
- **CONFIRMED (2026-12-28):** a small Crime milestone comes before partners, no longer after M3 ([mysteries.md](../../mysteries.md), MYS-002).
- The speed check includes the expected cost of what comes later. The limit of 12.0 s is unchanged, and year ten decides as well as years one and two. It covers M2 only: M3 gets its own time and save-size limits, set by the owner after measurement (owner, 2026-12-27).

### M0 · Finish Stage 0.5 and obtain Gate B

Gate B is accepted with a temporary exception through M2 ([Phase 1 design, section 16](2026-12-24-phase1-technical-design.md)). The measurements are in the [Stage 0.5 report](../../benchmarks/stage05-report.md): the 12-second target is missed. M0 closes after an independent branch review with no unresolved Critical or Important finding. Stage 1A still needs design approval, a repository-specific task plan and separate implementation authorization.

### M1 · First inspectable world

- Generate the region and coherent people, family links, households, ages and starting history. Validate the cap and dates.
- Establish the event format, knowledge policies, saved settings, command boundary and deterministic replay checks.
- Build event-driven scheduling (section 5.2), with checks that stepping and skipping give identical worlds.
- Deliver plain browser pages for overview, directory, profile, basic timeline, bookmark, advancing by month or year, and saving and reopening. Show a restricted developer page separately.
- **Demonstration** — Pick one person, step, save, reopen and locate the same person. Compare a headless century with the browser-driven run. Label incomplete life systems and placeholder events clearly.

### M2 · School, work and household resources

Proposed split into M2A, M2B and M2C: [M2 architecture proposal](2026-12-25-m2-architecture-proposal.md). M2A is accepted. The first step of M2B is accepted. Part 1 of step A is accepted (2026-12-26, [report](../../benchmarks/stage1a-m2b-step-a.md)). Part 2 is accepted ([report](../../benchmarks/stage1a-m2b-step-a-part-2.md)). The rest of M2B is in the [M2B plan](2026-12-25-m2b-plan.md) and is not authorized for code. FP-27 and the deferred Overseer case log are M2 requirements.

- Implement education choices, training, qualifications, vacancies, job competition, job loss and retirement. Add a minimal household means rule and settlement comparisons.
- Display changes in work and schooling together with their causes. Test one vacancy with multiple applicants and a closing workplace.
- Build a benchmark that generates 100,000 living people with the M2 life systems. At the end of M2, its median of three comparable runs decides the 12-second gate. Run the original adaptive benchmark too, as a separate regression comparison (section 9.1). If the speed check misses its limit, return for architectural review before the rest of M3.
- **Demonstration** — Follow two people who had different opportunities. Explain the outcome from actual records and verify the public account separately.

### M3 · Relationships and generations

- **How people affect each other:** [M3 design](2026-12-27-m3-how-people-affect-each-other.md). Accepted (owner, 2026-12-27). [Part 1](2026-12-27-social-life-part-1-plan.md) is accepted up to its step 4, pending the owner's play test ([report](../../benchmarks/stage1a-social-step-4.md)). Argument subjects are accepted too ([report](../../benchmarks/stage1a-argument-subjects.md)); nothing after that is authorized. Theft, families and a runaway child now come before part 2 and partners (the order above).
- **Before part 3 (CONFIRMED, 2026-12-27):** partnerships with end dates, and dated households. **Since 2026-12-28 families come first, and need dated households.** Whether end dates may wait is a question for the owner.
- **Births and deaths without reloading the job market:** accepted (owner, 2026-12-28). 250 of each add about 0.5 s to a quarter at 100,000 people ([report](../../benchmarks/stage1a-births-deaths-numbers.md)).
- Death is permanent in the prototype, ends a person's working life at once and holds no place under the cap ([N-016](../../npc-system.md)).
- **Simple moves (CONFIRMED, 2026-12-26):** partners moving in together, grown children leaving home, and a child running away ([mysteries.md](../../mysteries.md), MYS-001). **Added 2026-12-27:** one partner moving out within the region when they separate ([N-012](../../npc-system.md)). Larger moves and migration stay in M4.
- Implement encounters, directed relationships, mutual commitments, separation, households, parenting decisions, care, adoption and approved pregnancy outcomes.
- Before births are enabled: make person IDs in page addresses non-sequential (done), refuse a second conception during a pregnancy, and settle the least time between one mother's births (300 days is a fixture value). Multiple births, half-siblings through a father, adopted children and wards are exempt from that spacing.
- Implement the confirmed gestating-parent rule (section 3.2) and settle when a pregnancy can medically survive before enabling births. Establish safe handling of existing deaths and guardianship before creating new dependants.
- Add parental influence on aspirations, consequences of commitment for relationships, regret, and the difference between contentment and having no direction (N-010).
- Add the family tree, direct links between profiles and family histories that survive household changes.
- **Demonstration** — Follow a child into adult life. Inspect both sides of a relationship, an adoption or change of care, and one capacity-constrained case using controlled fixtures when necessary.

### M4 · Health, movement and consequences

- Complete illness, injury, care, recovery, loss, grief, death, estate handling, larger moves, supported trait changes and the health cost of very high commitment (N-010). Exercise approved migration rules separately from the closed baseline.
- Complete the combined report with causal links, date filters, archived relatives and known versus unknown outcomes.
- **Demonstration** — Trace how a loss or move affected later choices. Verify the same event in each view. Demonstrate an ended family branch without creating a replacement heir.

### M5 · Century review and reliability

- Harden interrupted runs, repeated requests, view switching, save handling, report pagination and diagnostics. Complete all automated, performance and manual checks.
- Run the planned seed set. Preserve regression cases and measure storage growth over a complete century.
- **Demonstration** — The owner completes the section 2 session without SQL, logs or terminal commands. Deliver the scorecard, exceptions and recommendation.

**Carried from the Stage 0.5 review**

- Before any M1 or M2 rule uses a need threshold, make sure quiet people can reach it.
- From reading the code, a scheduled death that falls due while the person is already dead is used up and not rescheduled after restoration. Only tests schedule deaths today. Settle and test this before anything else does.
- A pregnancy's due date does not move while the gestating parent is dead. Whether it should is an owner decision, needed by M3.

**At each milestone** — Run a small deterministic scenario and a complete century smoke test with the implemented systems. Compare browser and headless results. Keep a readable family report and a short record of missing behavior. An early century run checks integration only. It cannot establish that unfinished lives are interesting.

## 9. Performance and storage plan

### 9.1 Keep three measurements separate

| Experiment | Method | Decision supported |
|---|---|---|
| Stage 0.5 performance review | 100,000 living people, approved saved review policy, headless, no inference, three comparable runs on an idle machine | Gate B and whether the planned review strategy is fast enough |
| Stage 1A life simulation | About 2,000 initial living people, 100 simulated years, complete life systems and history | Whether a real family story can run, be reconstructed and remain consistent |
| M2 performance gate | 100,000 living NPCs with the M2 life systems, three comparable runs, median target 12 seconds per simulated year | Whether the Gate B exception can end; if not, architectural review before the rest of M3 |
| M2 regression comparison | The original adaptive benchmark, reported separately | Whether the engine has slowed or sped up; it does not decide the gate |
| Observer overhead | Matched runs with no browser, browser idle and browser actively inspecting the same family at defined checkpoints | Whether observation slows processing, blocks controls or changes the world |

**M2 rules** — How the gate, slowdowns, memory, storage and the century are judged: [M2B plan](2026-12-25-m2b-plan.md), section 4.

**Provisional budget** — Twenty minutes for 100 years at 100,000 people equals 12 seconds per simulated year on average. A one-year time is only a screening measurement. Label extrapolations and distinguish them from a measured century. A small-world pass provides no evidence that the larger population meets its target. A Gate B pass measured on today’s placeholder reviews says little about full lives. In Stage 1A, also report processing time per living person per simulated year and compare it with the budget, which is 120 microseconds (12 seconds across 100,000 people).

For each experiment, record hardware, software versions, commit, seed, policy, starting and ending population, date range, cache settings, journal mode, logging level and observer activity. Use equivalent starting saves. Keep profiling runs separate from timing runs. Report each result, the median and the slowest run. Preserve correctness results alongside the timings.

### 9.2 Evidence to collect

| Area | Measurements |
|---|---|
| Throughput | Wall time, simulated years per minute, queued items, significant events, work and processing time per living person-year |
| Responsiveness | Time to acknowledge pause and stop, profile and family-report latency, time to first usable page and failed requests |
| Resources | Engine and browser memory separately, CPU use, save size, journal and temporary file peaks |
| Growth | Baseline and each decade through year 100. Count births, deaths, residents, reserved places, archived people, links, events and stored reasons. |
| Persistence | Save copy, reopen and recovery time. Check old profiles, causal links and family queries after reopening. |
| Correctness | Canonical state and history comparison, invariant results, duplicate or missing events, and any skipped work |

Earlier placeholder runs are useful context only. The reported ten-year growth of about 23 MB at 100,000 people cannot predict a century of family histories. Measure real growth before choosing compression, retention or new storage technology. Preserve required individual and family history. If a run becomes slow, first separate engine work, database operations, browser queries and rendering.

## 10. Acceptance and regression tests

### 10.1 Automated checks

| ID | Scenario | Pass condition |
|---|---|---|
| A01 | Regenerate the same preset twice | Same initial people, links, jobs, dates and canonical state. No impossible ages, ancestry cycles or overfilled jobs. |
| A02 | Advance to the same date by stepping, skipping, pausing and reopening | Identical canonical state, significant history, pending work, reservations and random occurrence counters. Ignore wall-clock metadata and observer preferences. |
| A03 | Observe, search, switch views and bookmark during a matched run | Same world as the headless control. No observer-caused NPC updates or extra random draws. |
| A04 | Submit duplicate advance requests from two tabs and retry after disconnect | One operation advances the clock. A stale handle cannot move time backward or overwrite newer work. |
| A05 | Stop in a busy interval, restart the worker and continue | Resume from a committed boundary. No dropped or repeated events, including ties at the same date. |
| A06 | Simulate a failed save, an existing destination and an invalid load | Last valid slot and current world survive. No accidental overwrite or partially built save opens. |
| A07 | Fill capacity with births, reservations, expiries and eligible restorations | No double counting or unreserved overflow. Verify the exact approved one-day and seven-day deadlines and adjacent instants using engine fixtures. |
| A08 | Exercise a multiple birth, a reservation mismatch and a gestating parent’s death | Every expected child is accounted for once. A mismatch fails safely. The confirmed rule (section 3.2) resolves the case; nothing stays reserved indefinitely. |
| A09 | Create a refusal, a unilateral separation, an adoption and a carer’s death | No forced partnership or childbearing. Legal links and care arrangements remain valid. Adoption adds no population. |
| A10 | Compete for a single vacancy that opens and closes between routine reviews | Eligible people receive the intended opportunity. Only one appointment succeeds. Nobody acts on future knowledge. |
| A11 | End a life with pending reviews and significant relationships | No dead actor takes an action. History, dependants and permitted grief effects remain. A restored person accrues no needs during death (fixed in M0). |
| A12 | Trigger a major life change and later retire its working memory | Trace a genuine rule cause after reopening. No invented motives. A change in traits preserves the approved count. |
| A13 | Hide a relationship, an event and one reason for a public event | No leakage in responses, search, counts, exports, trees or cached views. Show “Reason unknown” only for a known event. |
| A14 | View an event before and after the date it becomes public | Facts appear only from the date they became public. Developer inspection cannot grant knowledge. |
| A15 | Move a household, split it and follow a branching family | Stable identities, valid carers and reservations, no duplicate events. Migration never masquerades as a death. |
| A16 | Run offline with no provider configuration | A full century completes with zero model calls or provider dependencies. Unavailable actions cannot change the world. |
| A17 | Compare review policies on controlled exposures | Check repeated opportunities, waiting times and reachable need thresholds. Investigate systematic losses before accepting a faster policy. |
| A18 | Inspect decade-old records while processing a long run | Reports use consistent revisions, pagination has no gaps or duplicates, and time controls remain reachable. |
| A19 | Run quiet people for a century with no outside prompting | They still take initiatives, form relationships and meet unexpected events at the expected rates. None goes unprocessed because nothing external happened. |
| A20 | Run the aspiration scenarios ASP-01 to ASP-21 and the employment scenarios EMP-01 to EMP-24 and the history scenarios HIST-01 to HIST-19 of the [acceptance criteria](../../../qa/design-acceptance.md) | Each passes at the milestone it names. |

Use controlled fixtures for rare boundary conditions. Keep forced cases separate from natural seed reviews. Existing Stage 0 and Stage 0.5 regression suites must remain green.

### 10.2 Population sanity review

Use ten declared seeds. At each decade record population, births, deaths, household sizes, age distribution, employment among working-age adults available for work, partnership and parenthood histories, moves, vacancy duration and time at capacity. Check whether employment is common, some completed adult lives remain unpartnered or childless, and whether the region repeatedly empties or stays full.

Treat extreme patterns as prompts to investigate. Inspect whether missing opportunities, invalid constraints or distribution errors explain them. Publish the observed range before picking numeric bands. Never force employment, births, partners, migration or survival to make the report look better.

### 10.3 Owner scorecard

Choose at least three of the declared seeds before reading their outcomes. Copy this scorecard once per seed. Use **Pass**, **Needs work** or **Accepted limitation**, with the event or interaction that supports the result. Record question 2 in a player-only session before consulting developer evidence.

| First-playable question | What to assess in Stage 1A | Result and evidence |
|---|---|---|
| 1 | Did a person feel like an individual whose decisions I wanted to follow? | |
| 2 | Could I explain meaningful turning points from player knowledge alone and recognize what remained unknown? | |
| 3 | Did different seeds produce distinct, surprising and plausible family histories? | |
| 4 | How did powers change a life? | Deferred to the powered checkpoint |
| 5 | Did the world continue independently and leave a meaningful record, even if my chosen family ended? | |
| 6 | Could I navigate, follow relatives, control time and read a century comfortably without terminal commands, SQL or logs? | |

For each seed retain the starting family, bookmarked IDs, observed turning points, one confusing event if any, and a brief explanation of what the developer evidence revealed. Score variation across seeds once all reviews are complete.

**Exit rule** — Resolve every failing invariant, hidden-data leak, save failure or replay mismatch. No scorecard exception can waive these. Return any missed performance target to the owner with evidence. Each applicable owner question needs a pass or an explicitly accepted limitation. A **Needs work** result leads to a targeted revision and a repeat review. The owner decides whether Stage 1A passes.

## 11. Decisions

### 11.1 Ruled on 2026-12-25 (CONFIRMED)

| Subject | Ruling |
|---|---|
| Interface | A local browser is the main testing surface. Headless runs and text reporting remain. |
| Dependencies | Python standard library, the existing SQLite implementation, server-rendered HTML, CSS and optional vanilla JavaScript. Nothing new for M1. The interface stays separate from the engine so a later Unity client can reuse the services. Revisit only on a demonstrated limitation. |
| Player viewpoint | The well-informed neighbour and the section 6.2 table and rules. |
| Test world | One synthetic region, three settlements of about 1,100, 600 and 300 people, 2,000 living, capacity 2,600, internal moves only, versioned invented name lists with duplicates allowed, reproducible generation, persistent identities and coherent genealogies. A fixture only: it sets no global limit. Keep room for geographical Earth, chosen start locations, international migration and independent regions. |
| Deferred from M1 | Occupations, education, aspirations and beliefs until M2 (N-008 stays confirmed). Natural mortality and births until M3. |
| Saves | M1 saves may be disposable for compatibility, but a save is never silently deleted or overwritten. Overwriting needs explicit confirmation; a failed save keeps the existing one. |
| Calendar | Whole seconds from 2026-01-01 00:00 UTC, Gregorian calendar, age by completed birthdays. A missing anniversary date uses the last valid day of the month and keeps the original date for later years. Restoration windows, cooldowns and other durations stay exact elapsed time. The legacy benchmark keeps its labelled 365.25-day year. Verify across 2026 to 3026. |
| Scheduling | M1 builds the event-driven core (section 5.2). New worlds have no quarterly review of quiet people. Active and high-impact people keep periodic reviews, which in M1 manage processing levels only. Processing serially comes before batching. Existing saves and benchmarks keep the quarterly policy. |
| Placeholders | Written only when the diagnostic log is on. Labelled, developer-only, never character history, never an influence on personality, skills, relationships, memories or aspirations. |
| Overseer case log | Deferred to M2 together with FP-27 of the first-playable plan. |
| M1 interface | The thinner interface is accepted. Occupation filters move to M2, meaningful demographic trends to M3 and expanded performance diagnostics to M2. |
| Timer averages | The configurable prototype values stay for baseline comparisons. They are not permanent gameplay rules. M2 investigates circumstance-dependent scheduling without sacrificing spontaneous NPC initiative. |
| Player identifiers | They must not reveal that a hidden event exists, or internal sequencing. |
| Timer history | Compact counters replace permanent placeholder events; a detailed diagnostic log is optional. |
| A19 | Partly tested in M1 with timers. It stays open until real autonomous behaviour and relationships can be verified. |
| Interrupted advances | A shorter command never authorizes finishing a longer interrupted advance. The tester inspects it, resumes to the original date, or cancels the rest. Cancelling keeps the exact simulation date reached. |
| Same-sex share of generated starting couples | 2% (`p_same_sex_partnership`), a configurable fixture value. |
| Death disclosure | Unchanged: a death names an illness only if it was already public, even if the illness is disclosed later (section 6.2). |
| Older saves | They open only after an upgraded copy is written to a new file. The old file is never changed. |
| One process at a time | While one process moves a world, advance, resume and cancel from any other are refused, including between commits. |
| M1 | Accepted on 2026-12-25, at `31105eb` with documents at `b021925`. |
| M2A | Accepted on 2026-12-25, at `860ea96`, with the results in the [M2A report](../../benchmarks/stage1a-m2a-report.md). M2B is not authorized. |
| M2B scope | Occupations, household means, the Overseer log, what is left out and the first step: [M2 proposal](2026-12-25-m2-architecture-proposal.md), section 4.1. |
| Aspirations | Zero to five at once, with importance and commitment, replacing the single primary aspiration (N-010). Parental influence, regret and telling contentment from directionlessness come in M3. |
| Employment | Autonomy at every stage, 35 occupations, four vacancies considered at once, public notices ([N-011](../../npc-system.md)). Choosing how to leave a job comes after the first step and depends on its measured cost ([M2B employment](2026-12-25-m2b-employment.md)). |
| M1 worlds after M1 | Refused with an explanation, files preserved, no converter. The schema 3 upgrade stays. Save compatibility becomes a higher priority once generations are simulated. |
| Longest average initiative wait | One year for prototype tests: a configurable balancing value, not canon and not a limit on any single wait. |
| Second-parent adoption | In generated same-sex couples, one biological and one adoptive parent is a temporary fixture shortcut. Automatic adoption is not simulation canon. |
| Bookmarks | They follow the identity of the save file, never the world seed. |
| Public person IDs | The redesign comes before births are enabled. Built on 2026-12-28, for people and for posts, and accepted ([report](../../benchmarks/stage1a-births-deaths-numbers.md)). |
| M2B first step | Accepted on 2026-12-26, with the pages, the "Reason unknown" list and the ages of the life stages as they stand at `9a39fd6`. |
| Life stages on a person's page | Infancy from 0, childhood 3, adolescence 13, early adulthood 18, adulthood 30, later adulthood 45, elderhood 65. For reading only: N-014 still sets no ages for the simulation. |
| Tuning rates | Real figures first, the owner may change any rate for a better game, odds never outcomes: SIM-011 in [simulation.md](../../simulation.md) (2026-12-27). |
| Relationships in M3 | The owner's decisions are listed in the [M3 design](2026-12-27-m3-how-people-affect-each-other.md). |
| Deliberate harm | Theft, robbery and murder come in a Crime milestone, starting small with theft. Since 2026-12-28 it comes before partners, not after M3. Violence, theft and justice systems stay excluded until then ([mysteries.md](../../mysteries.md), MYS-002). |
| M2 direction | Meaningful needs progression and consequences, circumstance-dependent rates, education, employment, competition and performance. The owner proposes distinct urban, suburban and rural opportunity structures, numbers configurable and tested. |

### 11.2 Still open

| Decision | Recommendation for the owner | Needed before |
|---|---|---|
| A hard limit on any single initiative wait | The owner has ruled none for now. The measured waits are in the [M2A report](../../benchmarks/stage1a-m2a-report.md). | Not set |
| Gaps in the M2B decisions | [M2B plan](2026-12-25-m2b-plan.md), section 7. | M2B first step |
| Two-way migration or the departure-only shortcut | Test separately from the closed baseline. | M4 external movement |
| Loyalty, fear and temporary emotions (N-012). Attraction and its shares are decided (N-012, 2026-12-27) | Not in M2 (decided). Proposed milestones are in the [M2 proposal](2026-12-25-m2-architecture-proposal.md), section 4.12. | M3 |
| Surviving a parent's death | The reservation rule is decided (section 3.2). Settle when a pregnancy can medically survive the parent. | M3 births |
| Care and estates | Verify N-016 covers the no-carer case and simplified estate handling. A rule for carers is proposed in the [families design](2026-12-28-families-part-1.md), section 3. | Births, M4 estates |

The 12-second performance target was decided at Gate B and is tested at the end of M2.

## 12. Handoff to the coding agent

1. Read the repository instructions, current Phase 1 design, Stage 0.5 report, first-playable plan v1.2 and relevant domain sections W-006, N-008 through N-016, SIM-005 and SIM-006. Verify revisions and the current branch. Identify conflicts before changing the rules.
2. Return a short implementation task list mapped to M0–M5, with affected modules, migration needs, tests, dependencies and a demonstration for each milestone. Reuse existing engine commands and persistence checks. Resolve only the decisions blocking the next milestone.
3. Wait for the owner’s approval of the design and task plan, and explicit runtime authorization. Obtain separate permission for commits if it has not already been granted for this work.
4. Once authorized, deliver one inspectable milestone at a time. Keep the headless runner operational and the browser optional. Include reproduction instructions and evidence with each review.
5. At completion, hand over the local launch guide, preset and seeds, compatibility notes for saves, regression results, performance and storage tables, representative player and developer reports, and the owner scorecards. Identify remaining limitations and request a Stage 1A decision.

**Stop at the checkpoint.** If an ordinary family’s history is difficult to understand, first investigate opportunities, causality, visibility and navigation. Bring the evidence back to the owner before adding powers, AI or Unity.
