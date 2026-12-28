# Social life, part 1: measurements and plan

2026-12-27. **For Jay's review. No game code is authorized.** The approved parts are the [social life design](2026-12-27-first-century-social-life.md), the [detail tables](2026-12-27-part-1-detail-tables.md) and [how people affect each other](2026-12-27-m3-how-people-affect-each-other.md) (M3). Everything here that they do not already say is PROPOSED, and every number is a first guess that Jay may change before a world is made.

## 1. Result

- **Part 1 fits all three limits.** At 2,000 people it adds 0.05 s and 0.2 MB a year. At 100,000 it adds 4.9 s in year ten.
- **Parts 1 and 2 together also fit, but with little room at 100,000:** 7.3 s more in year ten, against the limit of 9 s. Part 2 is only stood in for. If the real rules cost a quarter more, both parts come to about 9.2 s, just over.
- **It fits only with the rules in Rust and with a tighter way of saving.** My first layout added 10.6 s and missed. Nobody got fewer chances to act in the second one.
- **A person would have about five visible moments in ten years,** and about 1 in 100 would have none.

## 2. Measurements

**How.** A throwaway copy of the engine outside the game, with a rough version of Part 1: who can meet, what they choose, the other's answer, the place, the line, and what each side keeps. It ran inside real worlds, with the real job market. Its odds are first guesses, and it is not game code.

**Provisional limits for Parts 1 and 2 together:** 0.2 s and 1 MB more a year at 2,000 people, 9 s more a year at 100,000.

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
| Save size, year ten, MB | 7.0 | 16.7 (**+9.7**) | 18.3 (**+11.3**) | none set |
| Most memory used, MB | 335 | 570 (**+235**) | 586 (**+251**) | none set |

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
- **More than M3's first guess of three.** That guess came before children from 6 and three quarters of free moments were decided. Question 1 asks which one Jay wants.
- **Two people read the same moment,** so a world of 2,000 has about 520 public moments a year.
- **Children:** seven years give about 4 small moments, plus starting school and high school. That is inside the approved 3 to 11. **Teens:** five years give about 3, plus school. That is at the lower end of 4 to 13, and clubs and friends come in Part 2.
- **About 22 moments each in ten years happen in all,** seen or not.
- **About 4 in 10 public moments would have one of the 264 lines.** For another 4 in 10 no line fits, mostly because help was declined, only one person raised their voice, or the ages differ. The rest get plain wording on purpose.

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

**An apology needs a reason:** a quarrel or a refusal that this person thinks was their fault, or a mishap of that moment (question 3).

**After a quarrel or a refusal,** the two may meet again within three weeks, six times in ten. Either may then apologize, argue again or let it be. This uses nobody's free moment, because they live, study or work near each other anyway. Without it most apologies would come half a year late (question 4).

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

**Neighbors:** adults meet adults, and children meet children (question 6). Children who share a school count as schoolmates.

**Not steered:** nothing reads bookmarks, the page being viewed, or how quiet a life has been.

## 6. The line

1. After the outcome, keep the lines whose people, ages, place, season, answer and earlier event are all true.
2. If some remain, use plain wording a third of the time, and otherwise draw one, keyed to the moment. If none remains, use plain wording.
3. Save the number of the line with the moment. Names are filled in when the page is read: full names first, then given names, as in the approved examples. If both have the same given name, use full names throughout. The page adds the place.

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

**Worlds:** new worlds only. Older worlds keep opening and go on without social life (question 8). The rules version, the save format and the world preset each go up by one.

## 8. Protecting a sibling (C-08)

1. **It starts from something real:** a quarrel, or a refusal to let someone join, outside a school between two pupils.
2. **A brother or sister may be there.** Only someone who lives with one of them and goes to the same school, 1 time in 4 by a keyed draw. If two could be, the elder is asked first. Nobody is made to be present, and it uses no free moment.
3. **They choose:** step in, ask later in private, or stand back.
4. **The sibling answers:** glad of it, or would rather handle it alone. **The third child** backs down or answers back.
5. **What is saved:** a moment of its own, linked in private to the quarrel, with **three sides**. Each holds only what that child saw. The one who stepped in may have misread a friendly game.
6. **What the player reads:** the line on the pages of the two siblings only. The third child's page shows the quarrel, if it was public, and no more (question 7).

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

Each ends with something Jay can look at, and stops there.

| Step | What is built | What Jay checks |
|---|---|---|
| **1. The lines** | The data file, its checks, and a developer page that shows every line with invented names | Reads the lines and tags. No world changes |
| **2. The page** | The save format, the switch, and the player pages, tested with prepared cases marked as such | How moments look on a page and in the bookmark summary, and the test of two private causes |
| **3. Adults and teens** | Help, arguments and apologies for every tie, feelings, meeting again, A-01 to A-06 and T-03 | Plays ten years in a new world. Follows someone retired, out of work, living alone and at school |
| **4. Children** | Playing, asking to join, and C-01 to C-09, with C-08 | Follows a child and a pair of siblings |
| **5. Speed** | The rule step in Rust, whole-world comparisons, and the timings against the limits | The figures |
| **6. Report** | Real numbers beside this forecast, by age, work and household, and three lives to read | Accepts Part 1, or changes the odds for new worlds |

## 11. Found on the way

- **Nothing was attached to Jay's message.** I used `First-Century-Part-1-Details.md` from the design folder. Its counts match the message exactly: 375 lines, 108 held, 3 left out, 264 for Part 1.
- **That folder also has Part 2 lines,** saved later the same day. They match the 108 held lines. I have not used them or copied them here.
- **No line shows help being declined,** so that always gets plain wording. If Jay wants variety there, it is the most useful place for new lines.
- **The tag for CJ10 is unclear.** Nora draws a second circle, which could mean yes or no. I tagged it "none".

## 12. Questions for Jay

| # | Question | Suggested answer |
|---|---|---|
| 1 | How visible should life be? About 5 small moments each in ten years, or about 3 as first guessed? | **5.** Start at 24% of moments in public and judge by play |
| 2 | Keep the provisional limits? The rough version fits, with 1.7 s to spare at 100,000 people | **Yes, make them final,** and add at 100,000 people: 15 MB and 300 MB of memory more. If the real rules go over, I stop and report. I do not thin out lives to fit |
| 3 | 26 apologies are for a small mishap, such as "Sorry about the ink". May a mishap of the moment be a reason to apologize? | **Yes.** Without it those lines would be untrue and could not be used |
| 4 | May two people meet again within three weeks of a quarrel, without using a free moment? | **Yes,** six times in ten |
| 5 | A-05 needs a former coworker, who is not among the five ties. Add that tie? | **Yes, for this case only:** an adult out of work, and people from their last workplace, for five years |
| 6 | May children turn to adult neighbors, or adults to neighbors' children? | **Not in Part 1.** Children meet neighbors under 18, and adults meet adults. Family is not affected |
| 7 | When a child protects a sibling, should the third child's page show it? | **No.** It names only the siblings, so it stays on their pages |
| 8 | What happens to worlds made before this? | **They go on without social life.** Only new worlds have it |
| 9 | How often should a plain line replace a detail that fits? | **A third of the time** |
| 10 | The order of the [initiative rule](2026-12-27-sharing-initiative.md) still awaits an answer: work, then their own direction, then other people. Confirm it? | **Yes.** This plan and the measurements use it |
