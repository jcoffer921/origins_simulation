# AGENTS.md

Instructions for coding agents working in this repository.

## Project

Origin is a single-player, 2D civilization simulation set from 2026 to 3026. The player controls one Guardian; everyone else acts on their own.

The Simulation Agent and Overseer Agent in [docs/simulation.md](docs/simulation.md) are parts of the game design, not instructions for coding agents.

**Status: prototype.** Alongside the design documents the repository holds a Python engine and a local browser observer, built through Stage 1A M2A, the first step of M2B and parts 1 to 3 of step A. In the test region children go to school and high school and may study further, people look for work, change jobs, are promoted, lose jobs, leave and retire, and workplaces grow, shrink, close and open; there are no births, deaths or moves yet. The owner accepted M1, M2A and the first step of M2B ([plan](docs/superpowers/specs/2026-12-25-m2b-plan.md)), and approved the [step A plan](docs/superpowers/specs/2026-12-26-m2b-step-a-plan.md). Its part 1 is [accepted](docs/benchmarks/stage1a-m2b-step-a.md). Part 2 is [accepted](docs/benchmarks/stage1a-m2b-step-a-part-2.md). Part 3, promotions only, was built with high school and the first five privacy fixes and is [accepted](docs/benchmarks/stage1a-m2b-step-a-part-3.md). The portraits are approved ([N-014](docs/npc-system.md)) and on the pages. The title screen, menu, settings, town scenes and naming rules are accepted too. Step 1 of the approved [speed plan](docs/superpowers/specs/2026-12-26-m2b-speed-plan.md) is accepted and brought year ten below its 9.4 s mark, so steps 2 and 3 are not to be done now. The [M3 design](docs/superpowers/specs/2026-12-27-m3-how-people-affect-each-other.md) v1.2 is accepted as a design. Steps 1 and 2 of [social life part 1](docs/superpowers/specs/2026-12-27-social-life-part-1-plan.md), the lines and the page, are accepted. Step 3's behavior is accepted, pending Jay's play test, and so are its speed and memory (2026-12-28, bc5d485, [report](docs/benchmarks/stage1a-social-speed.md)). He decided that day (CONFIRMED) that the limit of 0.2 s added a year at 2,000 people, for Parts 1 and 2 together, applies with and without the Rust part, while the limits for 100,000 people are judged with it; and that two rules move to Rust, choosing whom to turn to and choosing what to do. A third, what an act changes, moved with argument subjects under his approval of that day. No other rule, nor the loop over moments, moves without his approval. The limits do not change. In new worlds everyone from age 6 helps, argues and apologizes. Step 4 is accepted too, pending his play test (2026-12-28, [report](docs/benchmarks/stage1a-social-step-4.md)): children play, ask to join and race, and a brother or sister may stand up for a pupil (C-08). Whether Part 2 must fit without Rust is not decided: measure a rough version in Python only before its rules are final, bring Jay the figure, and do not cut its content to fit. From the [plan for argument subjects and new lines](docs/superpowers/specs/2026-12-28-argument-subjects-plan.md), 36 approved lines, dropping older applications for a lower grade, "Stepped down to…" and gender on a person's page are accepted (2026-12-28). Argument subjects are accepted (2026-12-28, 4b25ba3, [report](docs/benchmarks/stage1a-argument-subjects.md)), with their weights, which he may still tune. The 24 lines for declined games, standing up and races are accepted (2026-12-28, a0980d4). Step 5 (speed) is closed, and Part 2 is not authorized. The prototype needs something for the player to do; the first small action to try is asking people about public moments they were part of (CONFIRMED, 2026-12-28). Its [proposal](docs/superpowers/specs/2026-12-28-asking-people.md) and 49 answers are accepted, and so is the first version (2026-12-28, 9a62323, [report](docs/benchmarks/stage1a-asking-people.md)). Asking only reads the world: questions and answers are kept in the player's own file beside the save (`NAME.asked.json`), and its numbers, under `asking` in `config/prototype-values.json`, are never saved with a world. **His play test (2026-12-28):** asking is only slightly more interesting; it still feels like reading, and answers are vague, repetitive and lead nowhere. The game needs a mystery the player can solve. **New order (CONFIRMED, 2026-12-28, after the play test; an order, not an authorization):** two handwritten theft cases to play; theft in the living world; families, first part (births, deaths, leaving home); a child runs away; then as before: step 6 (report) of social life part 1, Part 2, step A part 5, step B, the second privacy check, the M2 speed check, and partners, romance and the rest of M3 ([Stage 1A design](docs/superpowers/specs/2026-12-24-stage1a-ordinary-life-design.md), section 8). Until partners are built no new couples form. He played the first case (`tools/theft_case.py`) on 2026-12-29: entertaining, and following truths and lies works, but there is no graphics or real gameplay. **So before theft is built in the living world, a second handwritten case tests how a case should be played (CONFIRMED, 2026-12-29).** It is accepted as that test (2026-12-29): `tools/kitchen_case.py`. A third, "The Heron Vase" (`tools/heron_case.py`, authorized 2026-12-29), tests whether real graphics make a case more fun. Its look is accepted (2026-12-29). At his order a theory can now be said to somebody, who answers once, before it counts. He played it (2026-12-30): he stayed focused, but ran out of time with incomplete evidence and named the wrong person. So the clock and all costs stay, and a timeline, one notice with half an hour left and a recap were added at his order (2026-12-30), with background music. Theft in the living world was to wait until he had played it (CONFIRMED, 2026-12-29); it is still not authorized. These additions are built and reviewed. He played them on 2026-12-30 and likes the recap and the music; he has not said whether he accepts the timeline and the notice. After that came a small test of people moving in place in the same case. It is built, only with `--moving`, and accepted as a trial, not as final (2026-12-30, 9597c12). His reviewer found no contradiction with the case's texts, and he has played it (2026-12-30): the animation is good, but the room still feels like a screenshot. He wants people to walk between things for sensible reasons, dislikes HOW and WHY in the theory, and likes the recap and the music ([play test](docs/superpowers/specs/2026-12-28-theft-living-world.md#residents-who-act-on-their-own)). Its known flaw, a faint outline above three heads, is not to be fixed yet. A [plan](docs/superpowers/specs/2026-12-30-pottery-more-game.md) for walking, a simpler theory and better close-ups is accepted (2026-12-30, b4491fb). Its parts 1 (people who walk) and 3 (close-ups) are paused, and part 2 (theory: a person and up to four notes, without HOW and WHY) was approved and built that day in The Heron Vase and awaits his play test. The walking trial (`tools/pottery_walk.py`) and a test of the room in 3D (`tools/pottery_3d.py`, three.js for that test only) are built, stopped and kept: do not delete or continue them. He prefers painted, fixed-angle isometric 2D, and the work moves to that view (CONFIRMED, 2026-12-30); the 2D rules stand, and what is built next in it is not decided. Only [one thing](docs/superpowers/specs/2026-12-30-pottery-more-game.md#4-the-visual-direction-a-painted-isometric-room) was authorized: the Millbrook Library to walk around in, without a mystery (`tools/library_room.py`). It is built and accepted as a trial (2026-12-30). Since then his [taller walk](docs/design/animations/README.md#taller-walk) replaced Maya in it, which awaits his play test; build nothing more of it. A [plan for real residents in it](docs/superpowers/specs/2026-12-30-library-residents.md) has two steps. Step 1, a still picture (`tools/library_residents.py`), is built. Step 2, residents who walk and can be talked to, was authorized and built on Phaser (2026-12-30). That day he also approved joining it to the game: it opens from the menu and a world's page, uses the real save, and keeps questions in the player's own file (`src/origin/web/library.py`). He has played the library (told on 2026-12-31); his verdict is open. **Order (CONFIRMED, 2026-12-31):** step 1 of the [plan for daily places and times](docs/superpowers/specs/2026-12-30-daily-places-and-times.md), then [finish jobs](docs/superpowers/specs/2026-12-31-finish-jobs.md) (for new worlds only. J1, schedules and crews, is closed: accepted 2026-12-31, 7a164a4, [report](docs/benchmarks/stage1a-j1-crews.md). [J2a](docs/superpowers/specs/2026-12-31-j2-real-places.md), real places with a kind, staff and hours of their own, is accepted (2026-12-31, 8721a41, [report](docs/benchmarks/stage1a-j2a-places.md)). Its last fix, J2a.1, is accepted with its 29 new names, so J2a is closed (2026-12-31, ebfe7af). Fix schoolmates from Fairmont with the next work on friendships or families. Public places never close through the yearly draw, by their kind and not their sector. J2b, titles, and J3 to J5 are not authorized). **New order (CONFIRMED, 2026-12-31, later that day; an order, not an authorization):** J2a.1, then J2a.2 (theft in the living world), then J2b and J3. It replaces "jobs are finished before theft". J4, J5 and step 2 of the first plan stay later. Jay's [design for J2a.2](docs/superpowers/specs/2026-12-31-j2a2-theft-in-real-places.md) (v1.3) wins over the older theft design where they differ; its nine answers, who can steal and what is taken are CONFIRMED. Its first step, J2a.2a (the truth: `theft.py`, `theft_proof.py`, a developer page and no player page), is for new worlds only and accepted (2026-12-31, aef3137, [report](docs/benchmarks/stage1a-j2a2a-theft-truth.md)). Since then the owner of a stolen thing always talks and never sees it with its buyer, in new worlds. J2a.2b, three cases of the simulation to play in a painted diner, is built as a test outside the game (`tools/diner_cases.py`) and played: not enough to investigate yet (2027-01-01, [report](docs/benchmarks/stage1a-j2a2b-playable-case.md)). Never tell him what its cases are; their `-SPOILER.md` gives them away. CONFIRMED: a thought once every 30 days at 10%, `stays` 0.8, and about one provable case a year for the eight places; three waits for shops, garages and farms. Change no chance, place or reason without him. Worlds of 735c484 keep their own settings and the older path in `theft.py`. **Step K1** of the [kinds of case](docs/superpowers/specs/2026-12-31-case-kinds-and-questions.md), without a screen and for new worlds only, is accepted (2027-01-01, 394ec60, [report](docs/benchmarks/stage1a-k1-harmless-lies.md)): one innocent person may lie too, the hour in which a thing comes back is saved, and innocent people may be seen putting something away. The diner cases keep the settings of rules 20 (`tools/diner_case/theft.json`). On 2027-01-01 he approved three changes after the first count: more is sold and put back, a private talk may go back 30 days, and no separate question whether they noticed anything. With the acceptance, half of those asked about a return leave it out (new worlds only), and the wrong first story stays at about 8%: tune nothing to reach 25%. **Step K2,** the questions, is built as a test outside the game (`tools/diner_questions.py`, three new cases) and played ([report](docs/benchmarks/stage1a-k2-questions.md)). **The gate is not met: theft stops here (CONFIRMED, 2027-01-01).** Build nothing more for it: no K3, no tuning, no plan for new kinds. Keep its code, its tests and both diner tests. All worlds keep the theft rules they have, and no page of the game shows a theft. He may test ideas for cases outside the repository; theft returns only if he says so. The [lesson](docs/superpowers/specs/2026-12-31-case-kinds-and-questions.md#10-what-was-learned): count cases by what the player has to do, not by what happened in them. **Next (CONFIRMED, 2027-01-01, an order, not an authorization; it replaces every older order here):** friends and partners, with who knows and believes what, then families, then the rest of the jobs (J2b, J3). This replaces "births before partners". The [plan](docs/superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md) awaits his review; no step of it is authorized. It starts from [twenty stories](docs/superpowers/specs/2027-01-01-town-stories.md), a direction whose crimes stay ideas while theft is stopped. Telling somebody something can change the world, but doesn't have to; watching and asking still change nothing. The player is a newcomer with no badge, whom people come to trust (both CONFIRMED, 2027-01-01, [W-001](docs/worldbuilding.md)). Places will later be built from separate pieces: Jay lays them out in Tiled and draws moving parts in Aseprite (CONFIRMED, not authorized). The older drafts, the dark town and the empty party, are kept and not continued. [One Millbrook street](docs/superpowers/specs/2027-01-01-millbrook-street.md), a plan, is stopped and kept; what follows the jobs is open. Insides of buildings are separate from the outside, entered through a door; homes stay closed unless somebody lets the player in; towns are joined by a simple map. Its 92 [lines](docs/superpowers/specs/2027-01-01-theft-follow-up-lines.md) are approved. Other rooms and new lines are not authorized. Make thefts faster before the next step that adds work to the engine (CONFIRMED, 2027-01-01). J2a.2c (consequences of naming), cases inside the normal game and the second version (customers, shops) are not authorized. The part of the daily rule about work is frozen for new worlds (CONFIRMED, 2026-12-31). Step 1, the rule (`src/origin/engine/days.py`), is built and awaits his review ([report](docs/benchmarks/stage1a-daily-places-step-1.md)). It is a draft for test worlds only, never saved, and no page of the player may read it. Step 2 is not authorized. A visit is made up by the screen: never saved, never a fact. They must look like the player's figure, not like stickers (CONFIRMED, 2026-12-30). The prototype's screen is built with Phaser, not Unity (CONFIRMED, 2026-12-30). It only draws and plays: every rule stays in the Python engine. The library on Phaser is the main version (CONFIRMED, 2026-12-30), without the four painted people. `tools/library_room.py` is the first version, and the library's tests build on it, so do not delete it. No handwritten mystery is made for the library (CONFIRMED, 2026-12-30). The town scene, walking residents, The Heron Vase in this view, combat, powers and changes to the simulation are not authorized. A character creator is not authorized either: its screen and the [taller-style sheets](docs/design/characters/taller-style/README.md) are references only (2026-12-30). Inside a case, walking and choosing where to go are a [plan only](docs/superpowers/specs/2026-12-28-theft-living-world.md#residents-who-act-on-their-own): not authorized. Movement is never evidence for now (CONFIRMED, 2026-12-30). A [plan for new cases in the same room](docs/superpowers/specs/2026-12-30-pottery-new-cases.md) is accepted as a plan only: do not build the cases or the generator. Never tell Jay what is drawn for the test cases, nor show him their lines: his reviewer checks them. Its `-SPOILER.md` gives its tricks away, so never repeat them elsewhere. All three are examples outside the game that change no rule. The `case.toml` and `SOLUTION.md` in `tools/kitchen_case/` and `tools/heron_case/`, `tools/heron_case.py`, `tests/test_kitchen_case.py` and `tests/test_heron_case.py` give the cases away: never repeat them elsewhere. The third runs on the second's code, so a change to `tools/kitchen_case.py` reaches both. Thefts happen in new worlds since J2a.2a, never in older ones, and no player page may show them. The [older design](docs/superpowers/specs/2026-12-28-theft-living-world.md) gives way to the newer one where they differ. Births and deaths without reloading the job market, and public numbers for people and posts, are accepted (2026-12-28, a317044, [report](docs/benchmarks/stage1a-births-deaths-numbers.md)). No births or deaths happen in ordinary worlds. The [families design](docs/superpowers/specs/2026-12-28-families-part-1.md) is on hold: nothing to build. **No further runtime code is authorized.** Every later part needs its own authorization.

Python 3.14 and SQLite, standard library only. An optional Rust part makes the engine faster ([rust/README.md](rust/README.md)); without it the same world runs in Python. pyo3 and blake2 are its only approved dependencies. The prototype's screen uses Phaser 4.3.0 (approved 2026-12-30), kept in `src/origin/web/assets/library/` as one file with its license. Ask before adding any other.

## Read first

1. [docs/index.md](docs/index.md): document map and rule status.
2. The domain doc for the topic you are changing.
3. [IMPLEMENTATION_HANDOFF.md](IMPLEMENTATION_HANDOFF.md): product definition and documentation work order. Its rule list is partly superseded; domain docs win.

## Layout

| Path | Contents |
|---|---|
| `docs/*.md` | Canonical design, one subject per file |
| `docs/superpowers/specs/` | Draft specs. Not authoritative until the owner approves them |
| `docs/superpowers/plans/` | Task plans |
| `docs/benchmarks/` | Measurement and milestone reports |
| `docs/design/` | Art references and what is still needed. The game never loads from here ([rules](docs/design/README.md)) |
| `config/design-defaults.json` | Proposed numeric tuning |
| `config/prototype-values.json` | Invented values the code runs on. None is canon |
| `config/place-names.toml` | Names for private places. Only Jay approves new ones |
| `qa/design-acceptance.md` | Acceptance criteria in prose, not executable tests |
| `src/origin/engine/` | Time, scheduler, timers, lifecycle, commands. The only writer of world state after generation. `days.py` only reads: where people were on a past day. `shifts.py`: the hours saved with each post, and what they must cover. `places.py`: what each workplace is, by the kind saved with it. Never decide by sector what happens at a place. `theft.py`: who takes what at work and what becomes of it; `theft_proof.py` only reads: whether it can be proven |
| `rust/` | The optional Rust part: source, lock file and build instructions |
| `src/origin/store/` | Save files, schema and migrations, history, digests |
| `src/origin/world/` | Test region and benchmark population generators; the name lists and the blocked names (N-008), which the player never sees; `towns.toml`, the places of the three towns and their staff; `lines.toml`, the lines for small moments, and `answers.toml`, what people say when asked. Only Jay approves either |
| `src/origin/knowledge/` | Read-only player and developer views |
| `src/origin/web/` | Loopback-only page server. `/` is the title screen, `/menu` the menu; `assets/` holds the pictures it serves. `library.py` and `assets/library/` are the Millbrook Library, the only page that runs scripts, and only its own |
| `src/origin/bench/` | Benchmark harness |
| `tests/` | `unittest` suite |
| `tools/` | Test runner, coverage, measurements for M1 to M2B, sample lives, portrait parts, the three handwritten theft cases, the cases in the diner (`diner_told.py` has their rules, `diner_follow.py` the questions of K2, `diner_case/` the room and the approved lines), the walking trial, the stopped 3D trial, the library trial and the real-browser acceptance run |

## Commands

PowerShell, from the repository root:

```powershell
$env:PYTHONPATH = 'src'
py -3.14 -m unittest discover -s tests -t .                 # all tests
py -3.14 tools/run_tests.py 8                               # the same tests, 8 files at a time, on both versions
py -3.14 tools/build_rust.py                                # optional: build the Rust part
py -3.14 tools/coverage.py                                  # line coverage
py -3.14 -m origin new NAME --seed 1                        # headless: new, advance, status, resume, cancel
py -3.14 -m origin upgrade OLD NEW                          # current copy of an older save
py -3.14 -m origin.web [--developer]                        # http://127.0.0.1:8026/
py -3.14 tools/browser_acceptance.py <empty folder>         # needs Edge or Chrome
py -3.14 tools/ownership_stress.py <empty folder>           # processes competing for one world
py -3.14 tools/m2a_report.py same <empty folder>            # also: timed, activity
py -3.14 tools/m2b_first_step.py bases <empty folder>       # then: balance, same, killed, timed, deciding, lives
py -3.14 tools/portrait_sheet.py <empty folder>              # residents and families, light and dark
py -3.14 tools/step_a.py quiet <empty folder>                # quiet lives, lost jobs, posts; also: forty, large, usual, dropped
py -3.14 tools/social_report.py moments <folder>             # small moments by age and more; also: timed, lives, subjects, asking
py -3.14 tools/days_report.py library <empty folder>        # daily places: how full the library gets; also: timed, same
py -3.14 tools/crews_review.py example <folder>             # hours and crews: one week by hand, marked EXAMPLE; also: worlds, stations, hours, timed
py -3.14 tools/theft_report.py worlds <folder>              # thefts and provable cases; also: kinds, read, timed
py -3.14 tools/diner_cases.py                                # play three theft cases the simulation made, in the diner, marked EXAMPLE
py -3.14 tools/diner_questions.py                            # three new ones, with questions that follow from the answers, marked EXAMPLE
py -3.14 tools/places_review.py table <folder>              # real places: starting posts beside Jay's table; also: worlds, long, week, timed
py -3.14 -m origin.world.places                             # check the towns and the names of places after a change
py -3.14 -m origin.world.names                              # check the name lists after a change
py -3.14 -m origin.world.lines                              # check the lines for small moments after a change
py -3.14 -m origin.world.answers                            # check what people say when asked after a change
py -3.14 tools/small_moments_example.py <empty folder>      # a world with hand-written small moments, marked EXAMPLE
py -3.14 tools/theft_case.py <empty folder>                  # play the first handwritten theft case, marked EXAMPLE
py -3.14 tools/kitchen_case.py <empty folder>                # walk through the second one, marked EXAMPLE
py -3.14 tools/heron_case.py <empty folder> [--moving]       # the third, with painted graphics, marked EXAMPLE
py -3.14 tools/pottery_walk.py                              # the walking trial, without a mystery, marked EXAMPLE
py -3.14 tools/pottery_3d.py                                # the same room in 3D, stopped, marked EXAMPLE
py -3.14 tools/library_room.py                              # the painted library to walk around in, marked EXAMPLE
py -3.14 tools/library_phaser.py [--world NAME]             # the game's library by itself, on a copy of saves/NAME.save, marked EXAMPLE
py -3.14 tools/library_residents.py SAVE <empty folder>       # a still picture of residents in the library, marked EXAMPLE
py -3.14 tools/walking_heads.py <empty folder>               # heads and hair for the walking figure, for review
py -3.14 tools/pottery_3d_measure.py <folder>               # its frame rate and pictures, a minute of full screen
py -3.14 -m origin.bench --size N --workload events --out <folder>
```

Saves go to `saves/` and benchmark output to `bench-results/`; neither is committed.

## Code rules

- Write the failing test first.
- A save is never silently deleted or overwritten. Append new migrations; never edit a released schema.
- Player pages are built from allow-lists in `knowledge/`. No internal event ID, or anything computed from one, reaches the player. People and posts are named by their public number (`knowledge/numbers.py`), never the internal one, and lists of people go by name. The one exception to ordering: identical public events are numbered among themselves in creation order.
- The same seed and rules give the same world, however it is stepped. Key random draws to the person and occurrence, never to when the engine looked.
- Write and test every new or changed simulation rule in Python first. Python is the complete reference and runs without Rust.
- Every command says what it changed (`engine/changed.py`). Saying nothing means everything is read again: slow, never wrong.
- Move a rule to Rust only when a recorded benchmark shows it is a real cost. Report the before and after timings.
- Both versions must give exactly the same world. Change them together and compare whole worlds. If they differ, Python is right until the cause is found, and the Rust version is not used.
- Saves must open and continue in both versions.
- Keep the interface separate from the engine.

## Tuning rule (CONFIRMED, 2026-12-27)

The full rule is SIM-011 in [docs/simulation.md](docs/simulation.md). In short:

- Real-world figures are the starting point. The owner may change any rate to make a better game, and gameplay wins when the two clash.
- Change the odds for a whole world, never the outcome for a person, a moment or someone being watched. No rate reacts to boredom, bookmarks or what the player is doing.
- Every event still comes from the ordinary rules, with its real cause saved. Identity never decides ability, hiring or morality. Demand for jobs never reads unemployment.
- For each tuned rate, record the realistic value, the game value and the reason ([list](docs/superpowers/specs/2026-12-27-liveliness-rates.md)). Rates are saved with the world, and a change applies to new worlds only.
- Propose game values; only the owner sets them. Report tests against both values.
- "Never tuned" or "no rate is adjusted" in any document means: never without the owner's decision, and never to hide a fault.

## Rule status

- **CONFIRMED**: explicit owner decision. Change it only when the owner does.
- **PROPOSED**: a suggestion. It may be tuned or replaced; never treat it as mandatory.
- **OPEN**: undecided. Ask the owner instead of filling the gap.

## Editing rules

- Define each rule once, in its domain doc, and link to it elsewhere.
- Keep rule IDs (for example `G-006`, `P-008`, `BP-01`) stable. A prefix does not always tell you the file (`M-` and `GOV-` rules span several), so search `docs/` for the ID.
- Pact clauses are `BP-`; ability rules are `P-`.
- Re-read a file before editing it. Other sessions may be changing the docs.
- When a decision changes, update the domain doc, then any affected entry in `config/` and `qa/`.
- A new design doc also goes in the table in [docs/index.md](docs/index.md).
- Write every new line a player reads in American English ([rule](docs/superpowers/specs/2026-12-27-m3-how-people-affect-each-other.md#rules-for-these-lines)).
- Point out contradictions to the owner rather than silently choosing a side.
- Never score demographic identity as morality, or encode real-world political views as traits of a character, faction or race.

## Not authorized without a separate request

Writing application code beyond the authorized milestone, installing dependencies, deploying, publishing, changing repository visibility or pushing commits.

## Git

- `master` is the main branch; work on a topic branch.
- Commit only when asked.
- Keep secrets, accounts and personal data out of version control.
