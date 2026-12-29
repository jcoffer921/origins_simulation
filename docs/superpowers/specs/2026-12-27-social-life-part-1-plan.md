# Social life, part 1: measurements and plan

2026-12-27. **Approved by Jay that day (CONFIRMED), with the answers in section 12. Steps 1 and 2 are accepted (section 13). Step 3 is accepted, pending Jay's play test, with its speed and memory. So is step 4 (Jay, 2026-12-28, section 15). The limits do not change. Step 5 is closed, because its work was done early (Jay, 2026-12-28).** The other approved parts are the [social life design](2026-12-27-first-century-social-life.md), the [detail tables](2026-12-27-part-1-detail-tables.md) and [how people affect each other](2026-12-27-m3-how-people-affect-each-other.md) (M3). Every number is a first guess that Jay may change before a world is made.

## 1. Result

- **Part 1 fits all three limits.** At 2,000 people it adds 0.05 s and 0.2 MB a year. At 100,000 it adds 4.9 s in year ten.
- **Parts 1 and 2 together also fit, but with little room at 100,000:** 7.3 s more in year ten, against the limit of 9 s. Part 2 is only stood in for. If the real rules cost a quarter more, both parts come to about 9.2 s, just over.
- **It fits only with the rules in Rust and with a tighter way of saving.** My first layout added 10.6 s and missed. Nobody got fewer chances to act in the second one.
- **A person would have about five visible moments in ten years,** and about 1 in 100 would have none.

## 2. Measurements

**How.** A throwaway copy of the engine outside the game, with a rough version of Part 1: who can meet, what they choose, the other's answer, the place, the line, and what each side keeps. It ran inside real worlds, with the real job market. Its odds are first guesses, and it is not game code.

**Limits (CONFIRMED, 2026-12-27).** If one is missed, stop and report. Never thin out lives. The 0.2 s applies with and without the Rust part, and the limits for 100,000 people are judged with it (CONFIRMED, 2026-12-28).

| More than today | 2,000 people, a year | 100,000 people, a year |
|---|---|---|
| **Part 1 alone** | | 6 s |
| **Parts 1 and 2 together** | 0.2 s, 1 MB | 9 s, 15 MB, and 300 MB more memory |

### 2,000 people, ten years, middle of three worlds

| Each year | Without | Part 1 | Parts 1 and 2 | Limit for both |
|---|---|---|---|---|
| Seconds | 0.13 | 0.18 (**+0.05**) | 0.21 (**+0.09**) | +0.2 |
| Save size, MB | 0.10 | 0.29 (**+0.19**) | 0.32 (**+0.22**) | +1 |

A century would add about 5 s and 20 MB for Part 1.

### 100,000 people

Tighter layout, rules in Rust, year ten of one run each:

| Each year | Without | Part 1 | Parts 1 and 2 | Limit for both |
|---|---|---|---|---|
| Seconds, year one | 7.2 | 10.2 (**+3.0**) | 11.6 (**+4.4**) | +9 |
| Seconds, year ten | 8.5 | 13.4 (**+4.9**) | 15.8 (**+7.3**) | +9 |
| Save size, year ten, MB | 7.0 | 16.7 (**+9.7**) | 18.3 (**+11.3**) | +15 |
| Most memory used, MB | 335 | 570 (**+235**) | 586 (**+251**) | +300 |

- **The extra time grows for five years, then stays level:** for both parts it was +7.5 s in year five and between +6.9 and +7.4 s after that.
- **The first layout missed the limit.** Year ten took +8.9 s for Part 1 and +10.6 s for both, with 822 MB of memory.
- **Rules in Python only are too slow at this size.** With the first layout, the rule step alone took 11.5 s of year one. In Rust it took 1.5 s, and gave exactly the same rows for Part 1 in a world of 2,000 over five years. With the Python rules, year one took about 16 s longer for Part 1 and 20 s for both. In the test region either would do.
- **What the tighter layout changes:** each person's side is added at the end of the file instead of among older rows, someone's open quarrel is kept beside the feeling it belongs to, and people are read once for each advance. What is kept about each moment is the same. The two layouts saved nearly the same number of moments, about 99,000 in year one for Part 1. They differ by 34 because the date fault in section 7 was corrected in between.
- **Each new advance starts by reading everyone,** about 0.6 s at 100,000 people and 0.01 s at 2,000. Births and deaths must not repeat that ([plan](2026-12-26-births-deaths-memory.md)).

### What is measured and what is estimated

| | |
|---|---|
| **Measured** | Time, size and memory of the rough version, for the numbers of moments it produced. At 2,000 people, three worlds for ten years. At 100,000, year one three times with the first layout, and ten years once with each layout, so allow about half a second either way |
| **Estimated** | That the real rules cost the same. They will be more careful: allow a quarter more |
| **Estimated, more loosely** | All of Part 2. It was stood in for by invitations, routines, clubs, and one extra meeting for 8% of people a year at a club or fair. Its real rules are not designed |
| **Not measured** | The engine without the Rust part at 100,000 people. Dated households, births and deaths. Recovery after a crash in the middle of the social step |

Work and job searches came out the same with and without the social step, as the [initiative rule](2026-12-27-sharing-initiative.md) requires.

## 3. What a player might see: forecast

Four worlds of 2,000 people, ten years, by age at the start. **Judge it by play. It is not a target.**

| Age at the start | Visible moments each: low | **Expected** | High | With none, expected |
|---|---|---|---|---|
| 0–5 | 2.5 | **3.7** | 4.6 | 5% |
| 6–12 | 3.8 | **5.8** | 7.2 | 1% |
| 13–17 | 3.5 | **5.6** | 7.0 | under 1% |
| 18–29 | 3.6 | **5.6** | 7.0 | 1% |
| 30–44 | 3.3 | **5.2** | 6.5 | 1% |
| 45–64 | 3.4 | **5.3** | 6.6 | 1% |
| 65–74 | 3.0 | **4.7** | 5.9 | 1% |
| 75 and over | 2.8 | **4.3** | 5.3 | 2% |
| **Everyone from 6** | **3.4** | **5.2** | **6.5** | **1%** |

- **Low, expected and high** are the shares of moments that happen in a public place: 15, 24 and 30%, as in M3 section 9. This share is the strongest guess of all. The share with none is 5% in the low case.
- **More than M3's first guess of three.** That guess came before children from 6 and three quarters of free moments were decided. Jay chose about five (answer 1).
- **Two people read the same moment,** so a world of 2,000 has about 520 public moments a year.
- **Children:** seven years give about 4 small moments, plus starting school and high school. That is inside the approved 3 to 11. **Teens:** five years give about 3, plus school. That is at the lower end of 4 to 13, and clubs and friends come in Part 2.
- **About 22 moments each in ten years happen in all,** seen or not.
- **About 6 in 10 public moments would have one of the 264 lines,** since plain wording by choice is now for apologies only. For nearly 4 in 10 no line fits (section 13).

## 4. What is saved

A moment is saved when it changes something, or when it happened in a public place and is of an approved kind.

| Record | Holds | How many |
|---|---|---|
| **Moment** | Date, what was done, how it was answered, the kind of tie, the place if it was public, the line, and the earlier moment it followed | One for each moment, never changed |
| **Side** | One person's part: their role, their own strongest reasons, what they understood, and how their trust, affection and resentment changed | One for each person, two or three for each moment, never changed |
| **Feeling** | What one person feels now about one other, and the quarrel still open between them | One for each direction, kept up to date |
| **Meeting to come** | Two people who will meet again soon after a quarrel | Removed once it has happened |
| **Lines** | All the detail lines and plain wording, copied into the world when it is made | Once |

- **Each side stays separate.** A person's choices read their own side and feelings, and what the other visibly did or said. No rule may read the other's reasons or feelings. A test changes one person's private side and checks that the other chooses the same until something visible differs.
- **Dana's reason is never saved on Eli's side,** and neither side names the other's.
- **Where these are kept:** in tables of their own, not among the events that feed the news. A new page or search cannot show them by mistake. It also keeps the numbering of other events the same with the social parts on or off.
- **Starting feelings** are worked out the first time two people meet in the simulation, from a keyed draw around their tie. They are not stored for everyone, which would add 26 to 51 MB at 100,000 people. No quarrels before 2026 are invented.
- **Later edits to the lines** reach new worlds only, because each world has its own copy.

## 5. How often people get a chance

People use the moments of their own initiative that work leaves free, from age 6, three quarters of them. Nothing new gives anyone extra moments.

| Age | Turn to someone, times a year | Someone turns to them |
|---|---|---|
| 6–12 | 1.1 | 1.3 |
| 13–15 | 1.2 | 1.4 |
| 16–17 | 2.3 | 2.2 |
| 18–29 | 1.9 | 1.6 |
| 30–59 | 1.2 | 1.8 |
| 60–74 | 1.4 | 1.4 |
| 75 and over | 1.1 | 1.1 |

Measured in two worlds over three years. The second column includes meetings again after a quarrel.

**One moment, step by step**

1. **Who is in reach today:** household, family elsewhere, neighbors, coworkers or schoolmates, each by the facts of that date. If nobody is, the moment passes.
2. **Whom they turn to:** a few people who happen to be there, and those they know. Affection draws them and resentment keeps them away.
3. **What they do:** play, ask to join, help, argue, apologize, or nothing worth keeping. Only what fits the two ages is possible.
4. **What the other does:** accepts, declines, answers back or walks away, for their own reasons.
5. **Where it happened,** and whether others could see or hear it.
6. **What each side keeps.** Only then is the line drawn.

**An apology needs a reason:** a quarrel or a refusal that this person thinks was their fault, or a mishap that really happened in that moment (answer 3).

**After a quarrel or a refusal,** the two may meet again within three weeks, six times in ten, if they share a home, neighbor group, workplace or school at that time. Either may then apologize, argue again or let it be. This uses nobody's free moment, because they live, study or work near each other anyway. Family living elsewhere need a real occasion (answer 4). **They often meet at the same place** if both still have an ordinary reason to be there. This must not raise the share of moments in public (answer 11).

**Traits shift the odds and never decide,** by the approved first trial: a strong trait doubles a choice, a mild one multiplies it by 1.4, a quality by up to 1.5, and everything together by 3 at most.

| Choice | More likely | Less likely |
|---|---|---|
| Help | Generous, Compassionate; Loyal for family; empathy | Selfish |
| Argue | Impulsive; Stubborn, mildly; aggression; resentment | Patient, Diplomatic |
| Apologize | Diplomatic; Compassionate and Impulsive, mildly; integrity | Stubborn |
| Accept an apology | Forgiving, mildly; empathy | Vindictive and Stubborn, mildly |
| Invite someone to play, or ask to join | Outgoing, mildly; sociability | Reserved |
| Say yes to a game or to help | Outgoing, mildly; affection | Reserved; resentment |
| Stand up for a brother or sister | Loyal; Impulsive, mildly; aggression | Patient, mildly |

**Neighbors:** adults meet adults, and children meet children (answer 6). Children who share a school count as schoolmates.

**Not steered:** nothing reads bookmarks, the page being viewed, or how quiet a life has been.

## 6. The line

1. After the outcome, keep the lines whose people, ages, place, season, answer and earlier event are all true.
2. If some remain, draw one, keyed to the moment. If none remains, use plain wording. **For apologies only,** use plain wording a third of the time even when a line fits. Otherwise prefer the line written for the very argument being apologized for (answer 9).
3. Save the number of the line with the moment. Names are filled in when the page is read: full names first, then given names, as in the approved examples. On their own page and in their bookmark row a person goes by first name only (answer 12). If both have the same given name, use full names throughout. The page adds the place.

**One data file** holds the lines, tags and plain wording. Python checks it when it loads and names the line at fault: unknown place, tag or age, a missing name, a dependency that points nowhere, an earlier act that comes from a private place, or an approved act without plain wording.

## 7. Staying the same

| Case | How |
|---|---|
| **Python and Rust** | Python first, complete and the reference. Then the rule step in Rust, because the measurement shows a real cost. Reading, saving and the lines file stay in Python. Whole worlds are compared, and either version can continue the other's save |
| **Skipped or stepped** | The social step runs at the end of each stretch of work, in the order of dates. It reads the job, school and household **of that date**, never those of the end of the stretch |
| **Closed and reopened** | Nothing that matters is only in memory |
| **Interrupted** | The step is saved together with the stretch it belongs to. After a crash both are worked out again, or neither |
| **Births, deaths and commands** | The step first finishes everything up to that second |
| **Switched off** | The choice is saved when the world is made. Off means no draw at all, and the world of today |

**The rough version failed this at first,** in two ways that the tests must cover: it used someone's school before they had started, and it kept a passing thought in memory that a reopened world did not have. After both were corrected, the Python rules gave one and the same world over four years when done at once, in stretches of 90 days, in stretches of 7 days, and month by month with a reopening each time. Being killed part way was not tried.

**Worlds:** new worlds only. Older worlds keep opening and go on without social life (answer 8). The save format went up with step 2. The rules version and the world preset go up with step 3.

## 8. Protecting a sibling (C-08)

1. **It starts from something real:** a quarrel, or a refusal to let someone join, outside a school between two pupils.
2. **A brother or sister may be there.** Only someone who lives with one of them and goes to the same school, 1 time in 4 by a keyed draw. If two could be, the elder is asked first. Nobody is made to be present, and it uses no free moment.
3. **They choose:** step in, ask later in private, or stand back.
4. **The sibling answers:** glad of it, or would rather handle it alone. **The third child** backs down or answers back.
5. **What is saved:** a moment of its own, linked in private to the quarrel, with **three sides**. Each holds only what that child saw. The one who stepped in may have misread a friendly game.
6. **What the player reads:** the line on the pages of the two siblings only. The third child's page shows the quarrel, if it was public, and no more (answer 7).

It will be rare: about once or twice a year in a world of 2,000.

## 9. Tests

| Test | Result |
|---|---|
| **Two pairs with different private causes and the same public acts** | Identical pages for all four people, apart from names: words, order, links, addresses, bookmark summary, errors and exports |
| The same, with one act that got a plain line because nothing fitted, and one by choice | Nothing tells them apart |
| Every one of the 264 lines, drawn 1,000 times in worlds made for it | Never shown when its place, age, season, answer or earlier event is untrue. Each line can appear |
| FX03 without FA03, with FA03 at home, with FA03 between other people | Never drawn |
| Every public act of an approved kind | Has words |
| A held or unused line | Never drawn |
| Small moments | On both people's pages and in the bookmark summary. Never in the news, search, counts, or as the reason for anything |
| Clinics, Law offices, Care offices | Only for two people who both work there on that date |
| A date in the past | No later moment, and no sign of one |
| The other person's private side changed | The first person's next choice is the same |
| Many even choices for each trait and quality | The approved shares. Unrelated traits and identity change nothing |
| A person under 6 | No moments. Playing and asking to join never happen between two adults or two teens |
| Work with the social parts on and off | The same searches, hirings and departures |
| Off, beside the world of today | Identical |
| Skipped, stepped, 7-day and 90-day stretches, reopened, killed five times, in both versions | One world |
| Lines file edited after a world was made | That world is unchanged |
| C-08 | Three sides, two pages, and never without a real quarrel |
| Someone watched, bookmarked or never opened | The same world |

## 10. Steps

Each ends with something Jay can look at, and stops there. **The order of steps 3 and 4 is Jay's (CONFIRMED, 2026-12-27):** he follows children, so they must not be empty in step 3.

**Changed again by Jay (CONFIRMED, 2026-12-28):** the speed and memory of step 3 are solved as a whole before step 4 and before argument subjects, not in step 5. Python stays the reference, and no social rule moves to Rust without his approval. The work is in the [speed report](../../benchmarks/stage1a-social-speed.md), accepted that day.

**Decided by Jay (CONFIRMED, 2026-12-28):**

- **The limit of 0.2 s at 2,000 people applies with and without the Rust part.** It still covers Parts 1 and 2 together. The limits for 100,000 people (6 s for Part 1, 300 MB for both parts) are judged with Rust. No limit is raised.
- **Two rules move to Rust:** choosing whom to turn to, and choosing what to do with what personality does to it. Python stays the complete reference. No third rule moves, nor the loop over moments, without his approval. **He approved a third that day, only if needed, and it was:** what an act changes ([argument subjects](../../benchmarks/stage1a-argument-subjects.md), section 5). The copy of the second may gain what it needs for step 4, such as the age condition.
- **Part 2 without Rust is not decided.** The 0.2 s limit stays. Before Part 2's rules are final, a rough version is measured in Python only and Jay gets the figure. Its content is not cut to fit.

| Step | What is built | What Jay checks |
|---|---|---|
| **1. The lines** | The data file, its checks, and a developer page that shows every line with invented names | Reads the lines and tags. No world changes |
| **2. The page** | The save format, the switch, and the player pages, tested with prepared cases marked as such | How moments look on a page and in the bookmark summary, and the test of two private causes |
| **3. Everyone from age 6** | Help, arguments and apologies for every tie, feelings, meeting again. The time at 2,000 people, with a new estimate for 100,000 | Plays ten years in a new world. Follows a child, and someone retired, out of work, living alone and at school |
| **4. Playing** | Playing, asking to join, competing, and protecting a sibling (C-08). The time again, with a new estimate | Follows a child and a pair of siblings |
| **5. Speed** (closed, done early) | The rule step in Rust, whole-world comparisons, and the timings against the limits | The figures |
| **6. Report** | Real numbers beside this forecast, by age, work and household, and three lives to read | Accepts Part 1, or changes the odds for new worlds |

**The order after step 4 (CONFIRMED, Jay, 2026-12-28)** is in the [Stage 1A design](2026-12-24-stage1a-ordinary-life-design.md), section 8. **Step 5 (speed) is closed:** its work was done early. **Step 6 (report) now comes after theft, families and the runaway child, and before Part 2** (CONFIRMED, Jay, 2026-12-28, later that day).

## 11. Found on the way

- **Nothing was attached to Jay's message.** I used `First-Century-Part-1-Details.md` from the design folder. Its counts match the message exactly: 375 lines, 108 held, 3 left out, 264 for Part 1.
- **That folder also has Part 2 lines.** With Jay's approval they are now in the [Part 2 detail tables](2026-12-27-part-2-detail-tables.md), and are not built.
- **No line shows help being declined,** so that always gets plain wording. If Jay wants variety there, it is the most useful place for new lines.
- **The tag for CJ10 is unclear.** Nora draws a second circle, which could mean yes or no. I tagged it "none".

## 12. Jay's answers (CONFIRMED, 2026-12-27)

| # | Question | Answer |
|---|---|---|
| 1 | How visible should life be? | **About five small moments each in ten years,** starting with 24% in public. A forecast, never a target |
| 2 | The limits | **Final, as in section 2.** If one is missed, the work stops and is reported. Lives are never thinned out to fit |
| 3 | May a mishap be a reason to apologize? | **Yes.** It must really happen first, in the same moment. Apologizing for one does not settle an older quarrel. It sometimes gets plain wording too |
| 4 | May two people meet again within three weeks of a quarrel, without using a free moment? | **Yes, six times in ten,** but only if they share a home, neighbor group, workplace or school at that time. Family living elsewhere need a real occasion |
| 5 | A tie for a former coworker, for A-05? | **Yes, for this case only:** an adult out of work, and people from their last workplace, for five years |
| 6 | Children and adult neighbors? | **Not in Part 1.** Children meet neighbors under 18, and adults meet adults. Family is not affected |
| 7 | When a child protects a sibling, does the third child's page show it? | **No.** Only the two siblings' pages do |
| 8 | Worlds made before this | **They go on without social life,** and say so when opened |
| 9 | Plain wording by choice | **A third of the time, for apologies only.** For other acts a detail is always used when one fits, because the fit depends only on what the player can see. When an apology's own earlier argument is true, that line is preferred, as with FX03 after FA03 |
| 10 | The order of the [initiative rule](2026-12-27-sharing-initiative.md) | **Yes:** work, then their own direction, then other people |
| 11 | Quarrels taken up again at the same place? | **Often,** if both still have an ordinary reason to be there. It must not raise the 24% share in public |
| 12 | How do small moments look? | **Normal dark text at normal size.** Only the date and place are lighter, and larger events may stay bold. A person's own page and bookmark row use only their first name. The act and its wording otherwise match on both pages |

Jay also changed the order of the steps (section 10).

## 13. Steps 1 and 2 as built

**Accepted by Jay (2026-12-27).** At that point no simulated person acted. The notes below describe that state; section 14 has what changed since.

- **The lines** are in `src/origin/world/lines.toml`, with instructions for editing at the top. The file takes new IDs and any number of lines in a table. A line without Jay's approval is checked and listed as waiting, and is never used. `py -3.14 -m origin.world.lines` checks the file.
- **The save format is 10.** Saves of format 9 open and continue as they are, without being changed. The rules version (8) and the preset (9) do not go up until step 3, because nothing in a world behaves differently.
- **Worlds made now have no social life either,** and say so, until step 3 switches it on for new worlds.
- **The two private causes test passes.** Two worlds with the same public acts and different private reasons, ties, feelings and hidden meetings gave identical pages, summaries, errors and earlier dates. Five leaks planted on purpose were each noticed.

**The fit depends only on what the player can see,** with three things to watch:

| Case | What was done |
|---|---|
| Neighbor groups are private | Lines are chosen by the ties both pages show: family, coworkers, schoolmates or "others". Neighbors and former coworkers are both "others" |
| A mishap is not visible | It affects apologies only, and those have the plain third |
| A hidden parent, in a later milestone | Family lines must then follow the family the pages show, not the real one |

### How often a detail line is used

20,398 public acts from the rough version of section 2 (four worlds of 2,000 people, ten years), with the lines chosen by the game's own code. It assumes that a third of requests to join get no visible answer. "Plain by choice" is the third for apologies.

| Act | Detail line | Plain by choice | No line fits |
|---|---|---|---|
| Play | 69% | 0% | 31% |
| Ask to join | 77% | 0% | 23% |
| Help | 65% | 0% | 35% |
| Argue | 55% | 0% | 45% |
| Apologize | 35% | 18% | 47% |
| **All** | **58%** | **3%** | **39%** |

| Age | All acts | Help | Argue | Apologize |
|---|---|---|---|---|
| 6–12 | 55% | 46% | 38% | 37% |
| 13–17 | 45% | 50% | 44% | 31% |
| 18–29 | 58% | 66% | 58% | 33% |
| 30–44 | 57% | 66% | 55% | 32% |
| 45–64 | 59% | 66% | 57% | 34% |
| 65–74 | 62% | 70% | 60% | 39% |
| 75 and over | 63% | 71% | 57% | 43% |

At 6 to 12, play has a detail 69% of the time and asking to join 80%.

**Where new lines would help most:** help that is declined (17% of all public acts), one person raising their voice while the other does not (11%), apologies outside a shop or restaurant with no earlier argument, a child with an adult of the family, and declined games.

**An apology's own argument line is rare:** 23 of 3,075 apologies, because the two seldom meet again at the same place.

### For step 3

- Read workplaces that open or close by date. The rough version read them once and missed new ones.
- Report the time at 2,000 people after step 3 and again after step 4, each with a new estimate for 100,000.

## 14. Step 3 as built

**Jay's review (CONFIRMED, 2026-12-28):** behavior accepted, pending his play test. Speed and memory were not accepted at first; they were solved and accepted later that day (section 10). The limits do not change, and nobody gets fewer chances to act.

**Everyone from age 6 now helps, argues and apologizes, for reasons of their own.** Playing, asking to join, competing and C-08 wait for step 4. New worlds have social life; older ones go on without it.

Rules version 9 and preset 10. The save format is still 10. The rules are in `src/origin/engine/social.py` and `social_rules.py`. All figures below come from `tools/social_report.py`.

### Visible moments, six worlds of 2,000 people over ten years

| At the start | Moments each | Forecast | With none | Forecast |
|---|---|---|---|---|
| 0–5 | **3.4** | 3.7 | 8% | 5% |
| 6–12 | **5.8** | 5.8 | 1% | 1% |
| 13–17 | **6.1** | 5.6 | 1% | under 1% |
| 18–29 | **5.9** | 5.6 | 1% | 1% |
| 30–44 | **5.4** | 5.2 | 1% | 1% |
| 45–64 | **5.5** | 5.3 | 1% | 1% |
| 65–74 | **4.8** | 4.7 | 1% | 1% |
| 75 and over | **4.3** | 4.3 | 2% | 2% |
| **Everyone from 6** | **5.4** | 5.2 | 1% | 1% |
| Retired all ten years | **4.6** | | 2% | |
| Out of work half the time or more, 18 to 55 at the start | **5.4** | | 1% | |
| Living alone | **5.4** | | 1% | |

The forecast had playing and asking to join in it for children. Until step 4 their free moments went to help and arguments instead, so children argued more. The figures since step 4 are in its [report](../../benchmarks/stage1a-social-step-4.md).

### What happens

| | |
|---|---|
| **In public** | 24.1% of all moments with the same-place rule, 24.0% without it (the same six worlds) |
| **After a public quarrel** | 45% of what follows happens at the same place. Without the rule: 11% |
| **Arguments followed by an apology** | 32%, of which 58% are accepted. Whoever apologizes is never told if it was not |
| **Public arguments followed by an apology that a player can see** | 17% |
| **Apologies for a mishap** | 82% accepted |

### Detail lines

| Act | Detail | Plain by choice | No line fits |
|---|---|---|---|
| Help | 66% | 0% | 34% |
| Argue | 56% | 0% | 44% |
| Apologize | 47% | 22% | 31% |
| **All** | **59%** | **4%** | **37%** |

**Most repeated in one world,** of 5,321 public moments with 182 different lines: "offered to help … No, thanks" 770 times, one person raising their voice 716, a plain "I'm sorry" 519. The most used detail line is NH14 (loose papers), 140 times. New lines for declined help and for one raised voice would do the most.

### Cost

**Superseded on 2026-12-28 by the [speed report](../../benchmarks/stage1a-social-speed.md).** The figures here are those of the first version.

**With the rules in Python, step 3 misses the limits for time and memory.** Nobody gets fewer chances to act because of it. Step 5 (Rust) is where the plan solves this, and it has to do more than move the rules.

| Added each year | Now, rules in Python | Limit |
|---|---|---|
| 2,000 people, seconds | **+0.29** (0.12 to 0.41, three worlds) | +0.2 for Parts 1 and 2 |
| 2,000 people, MB | +0.19 | +1 for both |
| 100,000 people, seconds in year ten | **about +26** (8.5 to 34.3, one run) | +6 for Part 1 |
| 100,000 people, MB in year ten | +9.7 | +15 for both |
| 100,000 people, most memory, MB | **+328** (334 to 662) | +300 for both |

**Estimate for 100,000 people after step 5: about 6 s, right at the limit.** That is the rough version's measured 4.9 s with a quarter added for the more careful real rules. It is not yet shown by this code. Of the 26 s, about 16 s is the rules, which Rust should bring to about 2 s, as in the rough version. The other 10 s is mostly reading feelings back (6 s), people, jobs and schools (2 s) and saving (1 s). **If only the rules move to Rust, the result is about 12 s, twice the limit.** The reading must also get faster, as it was in the rough version.

### Values

All are in `config/prototype-values.json` under `social`, and are saved with each world. **Only two are Jay's:** three quarters of free moments, and meeting again six times in ten. The rest are first guesses: how often each act is chosen, whom people turn to, how answers fall, how feelings change, and a mishap in 8% of meetings. "Often at the same place" is set at 6 in 10.

### How it stays the same

- One world whether skipped, stepped, reopened after every stretch, or in either version. Killed five times while saving, it still gives that world.
- Work, hirings and searches are the same with social life on and off.
- Nothing reads bookmarks or how quiet a life is.
- **Found and corrected:** at first a passing thought about someone stayed in memory but not in the save, so a reopened world drifted apart. The test caught it.

## 15. Step 4 as built

**Built and accepted by Jay on 2026-12-28, pending his play test.** Figures and two lives to read are in the [report](../../benchmarks/stage1a-social-step-4.md).

- **Children of 6 to 12 play, ask to join and race,** and so do brothers and sisters when one of them is 6 to 12. Only brothers and sisters race (C-07).
- **A brother or sister may stand up for a pupil** as in section 8.
- **New worlds only:** rules version 11 and preset 12. The save format is still 10. An older world has no rates for this and goes on as before.

**Where the plan left room, these were chosen. Approved by Jay on 2026-12-28 (CONFIRMED), with one change to the race. The rates stay first guesses:**

| Question | Choice |
|---|---|
| Which refusals leave something to settle? | Only not being let join, as section 8 says. A game that is turned down hurts a little and is over |
| A race that the other does not want | **Changed by Jay: saved as a race that was refused.** The page may still show it as a declined game. Worlds made before this change go on saving it as a game |
| Asking to join, when others see no answer | A third of the time, as in the forecast. The two of them always know |
| Who counts as a pupil in C-08? | Anyone at the school, so teens too. Not a brother or sister of both children |
| Asking later in private | An offer of help the same day, seen by nobody. The other may turn it down |
| The rates | First guesses, from the rough version where it had them. All are under `social` in `config/prototype-values.json` and are saved with each world. Only "there 1 time in 4" is Jay's |
