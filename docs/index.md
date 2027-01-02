# Origin design index — v0.1 (2026-12-24)

Updated to v0.5.2 (adds temporal powers, sacrifice, ability scaling, mastery, the two AI agents, mimicry, extraction, tools, mental powers, rehabilitation, governance, pillars, the binding pact and legacy). Also includes the NPC and lineage specification v1.0 and its v1.1 addendum (lifespan, per-ability potential, inheritance, Singularity discovery), and addendum v1.2 (accountability, successor and grant gates, ability classification, population, time and first-playable scope). This is a living design baseline. Read [the handoff](../IMPLEMENTATION_HANDOFF.md) first. Confirmed rules outrank proposed defaults; open issues must not be silently resolved. When the owner changes a decision, update the canonical file and any affected QA cases/config.

## Documents

| File | Canonical subject |
|---|---|
| [Worldbuilding](worldbuilding.md) | player experience, narrative, phase and world goals |
| [Guardian](guardian.md) | Origin Class abilities, restrictions, succession |
| [Eligibility](eligibility.md) | tiers, conduct, context, review and exceptions |
| [Powers](powers.md) | ability taxonomy, genetics, training, energy, equilibrium, AI generator |
| [Tools](tools.md) | tool classes, catalog, manufacturing, counterfeits, external means |
| [Mental powers](mental-powers.md) | consent, detection, resistance, psychic conflict and networks |
| [Singularities](singularities.md) | archetypes, rare emergence, relationships, threat, mortality, discovery and investigation |
| [Mysteries and crime](mysteries.md) | what a mystery is, the Crime milestone, who was present at an incident |
| [NPC system](npc-system.md) | profiles, generation, personality, aspirations, careers, relationships, aging and death |
| [NPC catalogs](npc-catalogs.md) | traits, aspirations and professions |
| [Lineage](lineage.md) | family graph, lineage states and the Lineage Explorer |
| [Governance](governance.md) | pact, council, justice, protection, autonomy |
| [Pillars](pillars.md) | founding mission and ten foundational pillars |
| [Binding pact](binding-pact.md) | clauses, warnings, adjudication and termination |
| [Legacy](legacy.md) | consequences inherited across Guardians |
| [Simulation](simulation.md) | engine boundaries, time, state, UI and persistence proposal |
| [Roadmap](roadmap.md) | work sequencing, decisions still unresolved |
| [First-playable proposal](superpowers/specs/2026-12-24-first-playable-technical-proposal.md) | draft technical plan, not approved |
| [First-playable plan](superpowers/specs/2026-12-24-first-playable-plan.md) | approved scope, stages, AI budget principles and acceptance scenarios |
| [Stage 1A ordinary life](superpowers/specs/2026-12-24-stage1a-ordinary-life-design.md) | one-region ordinary lives and browser observer; M1 rulings approved, later milestones draft |
| [Stage 1A M1 plan](superpowers/plans/2026-12-25-stage1a-m1.md) | approved M1 task list |
| [M2 architecture proposal](superpowers/specs/2026-12-25-m2-architecture-proposal.md) | split of M2 and its performance plan; M2A and the first step of M2B accepted |
| [M2B plan](superpowers/specs/2026-12-25-m2b-plan.md) | the owner's final M2B decisions: order of work, budget, benchmark rules, conflicts and gaps |
| [M2B history](superpowers/specs/2026-12-25-m2b-history.md) | lives before 2026, exposure, refusals and how experience changes people |
| [M2B job mobility](superpowers/specs/2026-12-25-m2b-job-mobility.md) | rates of looking for work, changing and leaving jobs, sample lives, and proposals for new posts and posts nobody can fill |
| [M2B aspirations](superpowers/specs/2026-12-25-m2b-aspirations.md) | approved prototype values and list for N-010, proposed details and costs |
| [M2B employment](superpowers/specs/2026-12-25-m2b-employment.md) | withdrawal, leaving a job, vacancies, progression and costs for N-011; decisions recorded |
| [Births and deaths without reloading](superpowers/specs/2026-12-26-births-deaths-memory.md) | approved plan: keep the job market in memory through a birth or death. Built and accepted |
| [Births, deaths and public numbers: results](benchmarks/stage1a-births-deaths-numbers.md) | times before and after, what a death does to work, what changed in page addresses, checks and limits. Accepted |
| [Families, first part](superpowers/specs/2026-12-28-families-part-1.md) | proposal: births, deaths, carers and leaving home, with questions, lines for approval, a forecast, limits, an example, one page on a runaway child, and what the new order breaks. On hold, with the owner's notes for later |
| [How to run the handwritten theft case](../AGENTS.md#commands) | an example to play in the browser, outside the game and easy to throw away: `tools/theft_case.py`. Played by the owner: entertaining, but only clicking and reading. The solution is kept only beside it in `tools/` |
| [How to run the second handwritten case](../AGENTS.md#commands) | an example that is walked through, to test how a case should be played: `tools/kitchen_case.py`. Accepted by the owner as that test (2026-12-29) |
| [How to run the third handwritten case](../AGENTS.md#commands) | an example, "The Heron Vase", to test whether real graphics make a case more fun: `tools/heron_case.py`. The look is accepted (2026-12-29). Played by the owner (2026-12-30): focused throughout, but out of time. A timeline, a notice, a recap and music were added since. Played again (2026-12-30): he likes the recap and the music, and not HOW and WHY. They are gone since: a theory is a person and up to four notes, which awaits his play test. The solution is kept only beside it in `tools/` and in its test |
| [Making the pottery feel more like a game](superpowers/specs/2026-12-30-pottery-more-game.md) | accepted as a plan (2026-12-30): people who walk for a reason, a theory without HOW and WHY, and better close-ups. Walking people and close-ups are paused, and the theory is built and awaits the owner's play test. It also records the visual direction the owner prefers and moves to, painted fixed-angle isometric 2D: a library to walk around in is built and accepted as a trial |
| [Real residents in the library](superpowers/specs/2026-12-30-library-residents.md) | built on Phaser, joined to the game's menu and saves, and played by the owner, whose verdict is open: adults of the player's world visit the painted library, look like the player's figure, and can be talked to |
| [New cases in the same pottery](superpowers/specs/2026-12-30-pottery-new-cases.md) | accepted as a plan only: can the game make a mystery that is still fun the third time. What is picked, how a solver proves it, what must not leak, lines, a voice sample, the smallest version and what it can show. Its tricks and one complete case are in a [SPOILER file](superpowers/specs/2026-12-30-pottery-new-cases-SPOILER.md). Separate from the living world. Not authorized for code |
| [Finish jobs before theft](superpowers/specs/2026-12-31-finish-jobs.md) | proposal, from the owner's employment design. Despite its title, theft (J2a.2) came after J2a.1, and has stopped. Friends and partners, then families, come before J2b and J3: nine schedules, three levels of essential work, real places and titles, a first set of new occupations and the map on paper. Step J1 is closed. J2 has its own design, below |
| [Real places and job titles, J2](superpowers/specs/2026-12-31-j2-real-places.md) | the towns place by place with their staff, the library as a workplace, hours and services by kind of place, closing and reopening, names. J2a (places) is accepted and closed, with its last fix, J2a.1. J2b (titles) is not authorized |
| [Occupations for Crestwood County](superpowers/specs/2026-12-31-occupation-catalog.md) | proposal: the owner's list of 153 jobs, and which are built, fit as titles or are new |
| [Daily places and times](superpowers/specs/2026-12-30-daily-places-and-times.md) | where everybody really is through the day, worked out when asked and never simulated. Step 1, the rule, is built as a draft (2026-12-31) and awaits review. Step 2, an outing to the library that takes a day, comes later and is not authorized |
| [One Millbrook street](superpowers/specs/2027-01-01-millbrook-street.md) | a plan, no code: who can honestly be on it, doors that are true, time, what to do there, privacy, art, cost, the smallest version and when to stop. Stopped and kept; what follows the jobs is open |
| [Friends, partners, and who knows what](superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md) | a plan, of which step 3, friends, is built: one milestone in eight steps, with slow feelings, guilt, beliefs that can be false, several answers to one hurt, keeping or telling a secret, five examples by hand, a forecast of couples and births, cost, the first test to play and when to stop. Accepted as a direction |
| [The seat: the count](benchmarks/stage1a-seat-count.md) | step 1, outside the game: 300 small circles in which somebody confides in the player. It does not pass: why, what I would change, and what playing it in the painted diner would take. Replaced by the second version below |
| [Two stories played in chat](superpowers/specs/2027-01-01-chat-play-tests.md) | the owner's play tests of the seat and the dented car with his reviewer: what made them work, and what the game cannot copy. Evidence, not a specification |
| [What Jay would say](superpowers/specs/2027-01-01-what-jay-would-say.md) | 30 things he said or did in them, and the kind of move each was. The start of a list |
| [The seat, second version: the count](benchmarks/stage1a-seat-friend-count.md) | step 1 changed after that play test: seven ways to act, people who remember, 300 circles, and one written out evening by evening. It does not pass: why, and what I would do. Replaced by the third version below |
| [The seat, third version: the count](benchmarks/stage1a-seat-answers-count.md) | every move gets a certain answer, eleven ways to act, six people with worries of their own, and a text version to play. One of six reasons to stop is met. Played: it felt like pressing a button. Kept, not tuned |
| [One conversation, two versions](benchmarks/stage1a-one-conversation.md) | the same new person written by hand and with a small model on the owner's computer, outside the game: what Python decides, how a profile becomes a way of talking, how it is checked, which model fits, and the owner's play test: the written version wins clearly |
| [A few written people](superpowers/specs/2027-01-02-a-few-written-people.md) | accepted as a plan, with the owner's answers: who carries a written story, how it fits a world that runs by itself, which stories first, what they cost, and how typing freely could be matched to written choices |
| [A second written story](benchmarks/stage1a-second-written-story.md) | E5 as plain text, outside the game: its lines, paths and endings in figures, how it was checked and what the check can't see, without giving the story away |
| [A third written story](benchmarks/stage1a-third-written-story.md) | E7 as plain text, outside the game: its figures beside the second story's, and how it was checked, without giving the story away |
| [What friends, partners and secrets would cost](benchmarks/stage1a-friends-partners-cost.md) | step 2 of the friends plan: the time a rough version added at 2,000 people, against the limit. The owner chose A: a limit of their own |
| [Friends in the living world](benchmarks/stage1a-friends.md) | step 3 of the friends plan, built for new worlds and awaiting review: how friends work, counts beside the plan, adults without a friend, what it costs (the limit is missed), and three friendships to read. Also thefts switched off in new worlds, and schoolmates from Fairmont |
| [When friends meet](benchmarks/stage1a-friends-meetings.md) | a trial for new worlds, awaiting review: help and arguments at meetings of friends, before and after, why friendships shrink too far with it, what it costs, and one life |
| [New lines for friends](superpowers/specs/2027-01-02-friends-lines.md) | a table for the owner to approve, and the plain facts in use until then. None of the lines is in the game |
| [The seat: lines and typing](superpowers/specs/2027-01-01-seat-lines-and-typing.md) | a table and a format only: how many lines each situation and voice needs, and how the owner's list should look so that typed words can later be matched to a way. No line is written |
| [Twenty stories for the town](superpowers/specs/2027-01-01-town-stories.md) | a direction by the owner, no permission to build: ten dark stories, ten emotional ones and the family business, what each needs, and a proposed order |
| [The empty party](superpowers/specs/2027-01-01-empty-party.md) | an older draft, kept and not continued |
| [The dark town](superpowers/specs/2027-01-01-dark-town.md) | an older draft, replaced by the twenty stories |
| [Theft in real places, J2a.2](superpowers/specs/2026-12-31-j2a2-theft-in-real-places.md) | by the owner, v1.3, its nine answers and his decisions after the first report confirmed: who can steal in three versions, what is taken and from where, what is saved, only provable thefts become cases, a room to walk around in, how an answer fills in the notebook, naming someone, limits, three steps with a gate, tests. Wins over the next one where they differ. Its first step is accepted; the second is played as a test. Theft has stopped (2027-01-01) |
| [Kinds of case and their questions](superpowers/specs/2026-12-31-case-kinds-and-questions.md) | four points confirmed by the owner: 14 kinds of case in steps, the follow-up questions of step 1, innocent people who lie, how to measure redundancy. Step K1, the rules without a screen, is accepted. Step K2, the questions in the diner, is built. Both are played. Theft stops here (CONFIRMED, 2027-01-01), with what was learned from 764 cases |
| [Follow-up lines for theft cases, K2](superpowers/specs/2027-01-01-theft-follow-up-lines.md) | Jay approved all 92 lines: what the player asks, and what people answer when a statement is held against them, about their reasons, the return, a talk, a sale. Only the test `tools/diner_questions.py` uses them, not the game |
| [Theft witness lines, J2a.2b](superpowers/specs/2026-12-31-theft-witness-lines.md) | Jay approved all 64 lines: 40 remarks in four voices, what somebody saw or owned, buyers, and people who will not talk. Only the test `tools/diner_cases.py` uses them, not the game |
| [Theft in the living world](superpowers/specs/2026-12-28-theft-living-world.md) | proposal: why someone takes something, what must be saved, who lies and how it is found out, naming someone, how often, privacy, cost, steps, arguments with real facts, and people who move on their own inside a case. Not authorized for code, except the small movements in place in the third case, which are built |
| [What a crime leaves behind](superpowers/specs/2026-12-31-what-a-crime-leaves-behind.md) | proposal: which traces a theft or, later, a murder leaves, and when a case can be proven. Design only |
| [How people affect each other](superpowers/specs/2026-12-27-m3-how-people-affect-each-other.md) | M3 design v1.2, accepted: the owner's decisions, then proposals for what the player can see, personality, friends, partners, attraction, old hurts, playable parts and costs |
| [First Century: Before Origin — Life in Crestwood County](superpowers/specs/2026-12-27-first-century-social-life.md) | approved social life design: childhood, teens and adults, what comes in Part 1 and what comes later, and four ten-year examples |
| [Part 1 detail tables](superpowers/specs/2026-12-27-part-1-detail-tables.md) | the owner's approved lines for small moments, 264 of them for Part 1, with his changes, tags and plain wording |
| [Part 2 detail tables](superpowers/specs/2026-12-27-part-2-detail-tables.md) | the owner's approved lines for playing and asking to join, 108 of them for Part 2. Not built |
| [Social life, part 1: measurements and plan](superpowers/specs/2026-12-27-social-life-part-1-plan.md) | approved: what Part 1 costs, its limits, what is saved, chances by age, forecast, tests, steps and the owner's answers. Steps 1 to 4 are accepted |
| [Speed and memory of social life](benchmarks/stage1a-social-speed.md) | step 3: all limits are met, at 2,000 people with and without the Rust part. Two rules went to Rust. Part 2 is not expected to fit in Python only. Accepted |
| [Social life, step 4](benchmarks/stage1a-social-step-4.md) | playing, asking to join, competing and protecting a sibling: how often, two lives to read, missing lines, time and memory. Accepted, pending the owner's play test |
| [Argument subjects, new lines and one job move](superpowers/specs/2026-12-28-argument-subjects-plan.md) | answered by the owner: what an argument is about, the new lines and which are approved, and what happens when someone moves to a lower post. 36 lines and the job rule are built and accepted; subjects are built and accepted too |
| [Argument subjects: results](benchmarks/stage1a-argument-subjects.md) | the approved weights, how often each subject comes up, plain wording, three quarrels to read, time and memory, and the 24 lines for declined games, standing up and races. Accepted |
| [Asking people](superpowers/specs/2026-12-28-asking-people.md) | the first small player action: which questions, who answers, what limits asking, the 49 approved answers, cost and tests. Accepted; the first version is built |
| [Daily places, step 1: results](benchmarks/stage1a-daily-places-step-1.md) | how full the library gets at 4 and at 6 visits a year, the small moments somebody had to step out for, time, checks and what looks wrong. Awaits review |
| [Schedules and crews, J1: results](benchmarks/stage1a-j1-crews.md) | hours saved with each post, essential services and what was not covered, one week by hand, work before and after, what fewer closures change, time and checks. Accepted and closed (2026-12-31) |
| [Real places, J2a: results](benchmarks/stage1a-j2a-places.md) | who works where in 23 worlds, what changed against J1, what closes and reopens, the library, one ordinary week, every use of the sector, time, checks, what looks wrong. Accepted and closed, with the last fix (section 11) |
| [Theft in real places, J2a.2a: the truth](benchmarks/stage1a-j2a2a-theft-truth.md) | how many thefts and provable cases there are, items and money, how often each thing is taken, what calmer rooms do, checks, time. Accepted (aef3137) |
| [Theft in real places, J2a.2b: the playable case](benchmarks/stage1a-j2a2b-playable-case.md) | three cases from the simulation to play in a painted diner, what the browser is given, checks. Played: not enough to investigate. Its `-SPOILER.md` gives the cases away |
| [Innocent liars and returned things, K1](benchmarks/stage1a-k1-harmless-lies.md) | the rules without a screen, for new worlds: how varied the cases are, the three changes Jay approved after the first count, the one aim missed, naming by a reaction alone, checks, time. Accepted 2027-01-01 |
| [Questions in the diner, K2](benchmarks/stage1a-k2-questions.md) | three new cases with questions that follow from the answers, how they are chosen, what the browser is given, checks. Played; the gate is not met. Its `-SPOILER.md` gives the cases away |
| [Asking people: results](benchmarks/stage1a-asking-people.md) | ten questions and answers beside what each person thought, how often people tell, hold back and refuse, what six questions a year bring, checks and time. Accepted |
| [Sharing a person's initiative](superpowers/specs/2026-12-27-sharing-initiative.md) | one rule for work, step B and other people. The order, and the starting age and share for turning to others, are decided |
| [Rates that make a world lively](superpowers/specs/2026-12-27-liveliness-rates.md) | realistic and present values of the rates that matter most, and where game values are recorded (SIM-011) |
| [M2B step A plan](superpowers/specs/2026-12-26-m2b-step-a-plan.md) | approved plan; parts 1 to 3 accepted: school, training, leaving and losing jobs, new posts, closures, grades, household means and posts nobody can fill; retirement at 60; targets for M3 |
| [Needs by age](superpowers/specs/2026-12-26-m2b-demand-by-age.md) | approved rule for part 2 of step A: what each age needs, a smoother age mix, three cases compared over 20 years, and the owner's answers |
| [M2B speed plan](superpowers/specs/2026-12-26-m2b-speed-plan.md) | approved; step 1 accepted and enough: saving every three simulated months, its checks and times. Steps 2 and 3 kept for later |
| [Stage 1A M1 report](benchmarks/stage1a-m1-report.md) | M1 results, limits and measurements |
| [Step A results](benchmarks/stage1a-m2b-step-a.md) | part 1 in ordinary worlds: quiet lives, children, seekers and posts over ten years, three lives |
| [Step A results, part 2](benchmarks/stage1a-m2b-step-a-part-2.md) | posts that open and close, closures and new workplaces: lost jobs, empty posts, quiet lives, times, three lives. Accepted |
| [Step A results, part 3](benchmarks/stage1a-m2b-step-a-part-3.md) | high school, further study by name, promotions and the privacy fixes: effects, quiet lives, times, three lives. Accepted |
| [Privacy audit](benchmarks/stage1a-privacy-audit.md) | what a player could learn that they should not. Fixes 1 to 5 accepted; 6 and 7 too |
| [M2B measurements](benchmarks/stage1a-m2b-measurements.md) | the first step measured on the real system; before it, timers and the job search on invented data |
| [Stage 1A M2A report](benchmarks/stage1a-m2a-report.md) | scheduler and database results, accepted |
| [Phase 1 technical design](superpowers/specs/2026-12-24-phase1-technical-design.md) | foundation architecture, awaiting approval |
| [Design folder](design/README.md) | art for every part of the game: what exists, what is approved, what is needed, the final names, and where art the game loads will go |
| [Character references](design/characters/README.md) | provisional character art: purpose, decisions and open points |
| [Walk study](design/animations/README.md) | provisional animation art: Maya's walk, its size, timing and open points |
| [Draft settings](../config/design-defaults.json) | configurable numerical proposals only |
| [Acceptance criteria](../qa/design-acceptance.md) | expected behavior and edge cases |

## Rule status

- CONFIRMED: explicit owner decision or agreement.
- PROPOSED: suggested mechanic, label, or default; owner may approve, tune or replace it.
- OPEN: not decided. Never use a placeholder as a final design requirement.
