# Stage 1A: speed and memory of social life, step 3

2026-12-28. **Work ordered by Jay that day (CONFIRMED): step 3's speed and memory are solved now, as a whole, before step 4 and before argument subjects.** This changes the order in the [social life plan](../superpowers/specs/2026-12-27-social-life-part-1-plan.md), section 10, which carried the miss to step 5. The limits do not change.

**Result: every limit is met. Accepted by Jay on 2026-12-28, both rounds.** The first, committed as a055c45, is in sections 1 to 5. The second, committed as bc5d485, is in section 6: Python only made faster, then two rules moved to Rust.

| Added by social life | Limit | Before (a055c45) | Now | |
|---|---|---|---|---|
| 2,000 people, a simulated year, **without Rust** | 0.2 s | 0.186 to 0.193 s | **0.150 to 0.162 s** | met |
| 2,000 people, a simulated year, **with Rust** | 0.2 s | 0.101 to 0.109 s | **0.067 to 0.072 s** | met |
| 100,000 people, year ten, with Rust | 6 s | 6.5 s | **5.1 s** (5.6 s was estimated) | met |
| 100,000 people, memory, with Rust | 300 MB | 213 MB | **212 MB** | met |

"Before" and "now" were measured in turn in the same sessions. Before the first round it was 0.27 to 0.34 s without Rust, about 26 s and 328 MB.

**Room for Part 2 is the open problem.** Without Rust, about 0.04 s was left at 2,000 people. Part 2 probably does not fit (estimate, section 6). Jay has not decided what follows: the limit stays, a rough version of Part 2 is measured in Python only before its rules are final, and its content is not cut to fit (2026-12-28). Step 4 has been measured since ([report](stage1a-social-step-4.md)).

**Decided by Jay (CONFIRMED, 2026-12-28):** the 0.2 s applies with and without the Rust part, and still covers Parts 1 and 2 together. The limits for 100,000 people (6 s for Part 1, 300 MB for both parts) are judged with Rust. No limit is raised. Two rules move to Rust: choosing whom to turn to, and choosing what to do with what personality does to it. No third rule moves, nor the loop over moments, without his approval. A third has moved since, with it ([argument subjects](stage1a-argument-subjects.md)).

The worlds are exactly those of before.

Rules for the work (CONFIRMED): Python stays the reference and the social rules are not all moved to Rust. No fewer chances to act, no thinned lives, no dropped history. The same seed gives the same world as before. If a limit is still missed, the costliest rules are listed for Jay, and none is moved without his approval.

## 1. Where the time went

Year ten at 100,000 people: 174,738 free moments, 131,220 choices of whom to turn to, 106,169 small moments saved.

| Part of the added 26 s | About |
|---|---|
| Choosing whom to turn to, what to do and how it is answered, with their keyed draws | 11 s |
| Reading feelings back from the save, because memory is emptied after every 10,000 people | 5 s |
| Single questions to the save, one at a time: whose fault, where the quarrel was | 2 s |
| Python looking for unused objects to free, again and again over everything kept in memory | 3 s |
| Lists of who is in each workplace, class and neighbor group, made anew every page | 2 s |
| Reading people, jobs and schools | 2 s |
| Saving | 1 s |

These are parts of separate runs, so they are rounded. At 2,000 people the same things matter, with the rules taking a larger share and reading feelings a smaller one.

**Memory at 100,000:** people and their families 128 MB, jobs and schools 26 MB, group lists 35 MB, the feelings of 14,000 people 20 MB. The rest is working room.

## 2. The plan, as written before the work

| # | Change | Expected saving at 100,000 | At 2,000 |
|---|---|---|---|
| 1 | Keep all feelings in memory in a compact form, 24 bytes each, so they are read once | 4 s | 0.02 s |
| 2 | Remember whose fault someone thinks a quarrel was, with the feeling itself | 1 s | 0.02 s |
| 3 | Do not look for unused objects during the step, which makes none that need it | 3 s | small |
| 4 | Keep groups, jobs and schools from page to page, and read only what changed | 2 s | 0.03 s |
| 5 | Work out once what each set of traits does to a choice; use only the draws that are needed; smaller steps in choosing | 5 to 6 s | 0.08 s |
| 6 | Sort the lines beforehand by place, month and tie | 1 s | 0.02 s |
| 7 | People and families in smaller objects | 80 MB | |

Together: about 17 s of 26 s at 100,000, which leaves about 9 s, **so the 6 s limit may still be missed.** At 2,000 people the limit should be met.

## 3. What was done

- **Python first.** Changes 1 to 7 are in. The rules are the same and are still all in Python: `social.py` and `social_rules.py`. Together they took the 26 s to about 15 s, and 2,000 people to about 0.2 s.
- **What the step remembers has its own class,** `social_memory.py`: who is where, who feels what, and which rows to save. It holds facts and decides nothing.
- **Rust has a copy of that class** (`rust/src/memory.rs`), and of the function that takes several random numbers from one hash. No rule about what people do moved. Python answers every question without it.
- **Saving** goes in larger groups: up to 40,000 moments at a time instead of 4,000, and 50 rows a statement.
- **Without the Rust part,** 2,000 people take 0.18 to 0.22 s more a year, where it was 0.29 to 0.31 s.
- No change to the save format, the rules version or any rate.

Two faults were made and found on the way, both by comparing with the old worlds or by the existing tests. Someone between two jobs lost their last workplace, and a workplace could keep someone who left while nobody acted. Each now has its own test.

## 4. Measurements

Year ten at 100,000 people from one saved nine-year world, and ten years at 2,000. Mains power. Middle of three runs. A session counts only if the M1 reference is 11.07 to 13.53 s before and after.

| Session, final code | Reference before, after | 100,000 without | With | Added | 2,000 added, three worlds |
|---|---|---|---|---|---|
| **Counts** | 12.93, 12.77 s | 9.23 s | 16.57 s | **7.34 s** | 0.110, 0.113, 0.112 s |
| Does not count: the computer was just too fast | 11.00, 11.39 s | 8.13 s | 14.47 s | 6.34 s | 0.100, 0.103, 0.100 s |

Both miss. An earlier session that counts (11.61, 11.18 s), before the last changes, gave 7.14 s. In it the old code added 0.27 to 0.28 s at 2,000 people, and took 32.6 s with social life at 100,000 (one run).

Memory at 100,000: 316 MB without, 527 MB with. The save still grows by 9.7 MB more a year.

### One world

Every world below has the same digest as with the code before this work.

| | |
|---|---|
| 2,000 people, four worlds, ten years: skipped, 90-day steps, 7-day steps, reopened every 200 days | All the same, in both versions |
| 100,000 people, year ten in one go | The same, in both versions |
| 100,000 people, 30-day steps, reopened after each | The same (Rust) |
| 100,000 people, killed three times half-way through saving, then carried on | The same, in both versions |
| All 694 tests | Pass in both versions |

New tests ask both versions of the memory class the same questions in made-up towns, and compare it with the save itself on many dates.

## 5. What was left after the first round, and the choice

**Answered by Jay the same day: the first two move.** The figures here are those of a055c45.

Where the added time goes now. The rule rows are timed one by one, which itself adds a little, so they are upper values.

| Rule | Now | Moving it to Rust would save about | Extra upkeep |
|---|---|---|---|
| **Choosing whom to turn to** (who is drawn to whom, a few by chance) | 1.2 s | 0.9 s | About 80 lines |
| **Choosing what to do** (help, argue, apologize, nothing) and what personality does to it | 1.1 s | 0.8 s | About 100 lines, with the table of traits |
| **What an act changes** (feelings, whose fault, open quarrels, meeting again) | 1.1 s | 0.8 s | About 130 lines |
| Going through the moments in order, mishaps | 0.9 s | 0.5 s, only if all of the above move | About 80 lines |
| Choosing the words | 0.4 s | 0.3 s | About 150 lines, and the most often changed |
| Where it happens | 0.25 s | 0.15 s | About 70 lines |
| How the other answers | 0.2 s | 0.15 s | About 50 lines |

The rest is not rules: reading people, jobs and feelings 1.4 s, saving about 1 s, and looking up old quarrels 0.4 s. I see no large saving left there.

The savings are estimates, not measurements. Each moved rule then exists twice: every change to it is written, tested and compared in both.

**Recommendation: move the first two.** Together they should save about 1.7 s and bring 7.3 s to about 5.6 s. They are pure choices, so they are the easiest to compare. One alone would not be enough.

| | Room now | Room if both move (estimate) |
|---|---|---|
| 2,000 people (0.2 s, for Parts 1 and 2 together) | 0.09 s | 0.1 s |
| 100,000 people (6 s, for all of Part 1) | None: 1.3 s over | About 0.4 s |
| Memory (300 MB, for Parts 1 and 2 together) | 89 MB | 89 MB |

- **Argument subjects** were estimated at 0.2 to 0.3 s at 100,000 people. That would just fit.
- **Step 4 has no measured cost yet.** Most of it uses free moments that already exist, but it saves more kinds of acts. With 0.4 s of room it may well need the third rule moved too, for about 1.2 s in all.
- **Later years:** all feelings stay in memory up to 5 million of them. The test world had 0.8 million after nine years. Past the limit they are read again when needed, which is slower but gives the same world.

## 6. Second round: Python only, then two rules in Rust

### Python only, 2,000 people

Of the 0.20 s added a year, about 0.15 s was working through the 3,600 free moments, and the rest reading and saving. No single cost stood out: random draws, lists of who is where, choosing, and what each act changes.

| Change | Saved a year, about |
|---|---|
| Feelings looked up directly instead of searched for in a list | 10 ms |
| Groups of coworkers, neighbors and pupils made in one pass | 5 ms |
| Random numbers turned into shares only when they are used, and a shorter way to draw them | 8 ms |
| Weights for every case of who is within reach worked out once | 4 ms |
| Lines, birthdays and neighbor groups remembered from one advance to the next, and two questions to the save fewer | 6 ms |

The split between the rows is a rough estimate. Only the total was measured.

**Further gains in Python are not worth it.** What remains is spread over about 20 small steps for each moment, at 30 to 40 millionths of a second in all, and none is above a tenth of the whole. I would expect another 0.01 s at most, for code that is harder to read. Keeping everything in memory between two advances would look like 0.02 s in this test, but the game opens the save again each time, so a player would gain nothing. It was not done.

**A cost:** feelings take about 90 bytes each without Rust, where it was 24. Without Rust at most 1.5 million now stay in memory, instead of 5 million, so the most they can take is about the same. Beyond that they are read again when needed, which gives the same world. With Rust nothing changes.

### Two rules in Rust

`social_choice.py` holds both, and `rust/src/choosing.rs` is the copy. No other rule moved.

The acts, their weights and the reasons for them come in as data, handed to both versions. **For step 4:** an act that anyone may choose needs no Rust. Playing is only for children of 6 to 12, and an age is a condition that the data does not have yet. That needs a small change in both versions.

### Measurements

Mains power, middle of three runs, old and new code in turn. A session counts if the M1 reference is 11.07 to 13.53 s before and after.

| 2,000 people, three worlds. References 11.12 and 11.30 s: **counts** | Year without social life | Added, a055c45 | Added now |
|---|---|---|---|
| Without Rust | 0.223, 0.224, 0.225 s | 0.193, 0.189, 0.186 s | **0.162, 0.152, 0.150 s** |
| With Rust | 0.122, 0.117, 0.119 s | 0.109, 0.102, 0.101 s | **0.072, 0.071, 0.067 s** |

| 100,000 people, year ten, with Rust | References | Without | Added, a055c45 | Added now |
|---|---|---|---|---|
| **Counts** | 11.18, 11.61 s | 8.21 s | 6.46 s | **5.12 s** |
| Does not count: the computer was just too fast at first | 10.95, 11.12 s | 8.22 s | 6.48 s | 4.80 s |

- **The session matters.** In section 4 the old code took 7.34 s on a day the reference was 12.9 s. At that pace the new code would take about 5.8 s, still under 6 s but with little room.
- **Memory:** 315 MB without, 527 MB with. The save grows as before.

### One world

Compared with a055c45. All the same:

| | Without Rust | With Rust |
|---|---|---|
| 2,000 people, four worlds, ten years: skipped, 90-day steps, 7-day steps, reopened every 200 days | Same | Same |
| 100,000 people, year ten in one go | Same | Same |
| 100,000 people, killed three times half-way through saving, then carried on | Same | Same |
| 100,000 people, 30-day steps, reopened after each | Not asked for | Same |
| All 699 tests | Pass | Pass |

New tests compare both choices, in both versions, with the same rules written out plainly, in made-up towns. One adds an invented act as data only.

### Will step 4 and Part 2 fit without Rust? (ESTIMATE)

| 2,000 people, a year | Without Rust | With Rust |
|---|---|---|
| Now | 0.15 to 0.16 s | 0.07 s |
| Step 4 | + about 0.01 s | + under 0.01 s |
| Part 2 | + 0.08 to 0.13 s | + 0.04 to 0.06 s |
| **Together** | **0.24 to 0.30 s: over by 0.04 to 0.10 s** | **0.12 to 0.14 s: fits** |

- **Step 4 fits.** Children use moments they already have. The additions are more options to weigh, a few more acts, refused children meeting again, and C-08, which is rare.
- **Part 2 probably does not fit without Rust.** In the rough version it cost half as much again as Part 1 at 100,000 people, and four fifths as much at 2,000. Those shares are used here. Its rules are not designed, so this is the loosest figure of all. The estimate with Rust assumes that the costliest new rules move too, which would need approval.
- Moving more rules to Rust does not help the figure without it.
