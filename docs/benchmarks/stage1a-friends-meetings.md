# Stage 1A: help and arguments when friends meet

**Two trials for new worlds, awaiting Jay's review.** 2027-01-02. It follows [friends in the living world](stage1a-friends.md). Sections 1 to 5 describe the first trial. Jay then chose to let friends make up first: **[section 6](#6-the-second-trial-friends-make-up-first) has the result. It made things worse.**

- **Help and arguments come back.** Help rises from 682 to 1,161 a year, arguments from 467 to 758. Half of all arguments are now between friends, instead of 23%.
- **Both of your reasons to stop are met, so I stopped and changed no value.**
- **Friendships shrink too far.** After 30 years 1,502 pairs of friends are left instead of 2,671, and 22% of adults have no friend instead of 10%.
- **Why they shrink:** most friends who quarrel twice stop meeting, and now they quarrel more often.
- **It costs too much:** ten years take about 1.2 s longer without Rust, and your limit was 1 s. With Rust it is 0.8 s. All of it together still stays under the 10 s.
- **Your decision is in [section 7](#7-your-decision).**

## 1. What is new

When friends meet, one of them may turn to another there. The rule that already decides such moments then says whether they help, argue, apologize for an older quarrel, or do nothing.

| Where | How often |
|---|---|
| At an invitation | One chance each time. The invitation already took a free moment |
| At a gathering | One chance each time, for the same reason |
| At a regular meeting | One chance a year on average, on a day when they really meet |

- **Once a year is my guess.** I chose it before counting and never changed it.
- **Only toward a friend:** whoever begins must count the other as a friend, in their own view.
- **Every one has a saved reason:** why somebody helps, and what an argument is about.
- **What a player can see:** if they meet at a public place, the existing approved lines, at that place. Nothing from meetings at home. No new lines.

## 2. Before and after

Six worlds of 2,000 people, ten years. The middle world, with the lowest and highest. Before is b2edcce.

| | Before | After |
|---|---|---|
| Help, a year | 682 (671 to 695) | **1,161** (1,155 to 1,175) |
| Arguments, a year | 467 (448 to 476) | **758** (749 to 767) |
| Apologies, a year | 243 (237 to 249) | 336 (334 to 340) |
| New friendships, a year | 103 (95 to 110) | 109 (105 to 114) |
| Fallings-out, a year | 11 (9 to 12) | **24** (23 to 26) |
| Drifted apart, a year | 185 (176 to 188) | 212 (205 to 213) |
| People who stop coming after a quarrel, a year | 21 (20 to 22) | **130** (128 to 133) |
| Pairs of friends after ten years (3,117 at the start) | 2,154 (2,137 to 2,294) | **1,846** (1,802 to 1,930) |
| Adults without a friend after ten years (8.7% at the start) | 11.1% (9.8 to 11.3) | **14.4%** (13.2 to 14.9) |

At meetings alone there are 487 times help, 251 arguments and 53 apologies a year.

**World 21 over 30 years.** Before, friendships recover after ten years. Now they keep falling.

| | Year 5 | Year 10 | Year 15 | Year 20 | Year 25 | Year 30 |
|---|---|---|---|---|---|---|
| Pairs of friends, before | 2,275 | 2,251 | 2,322 | 2,444 | 2,586 | 2,671 |
| Pairs of friends, **after** | 2,138 | 1,912 | 1,749 | 1,632 | 1,622 | **1,502** |
| Adults without a friend, before | 11.7% | 9.8% | 10.9% | 10.9% | 9.3% | 9.9% |
| Adults without a friend, **after** | 12.8% | 14.9% | 16.6% | 19.5% | 19.8% | **21.6%** |

| World 21, a year over all 30 | Before | After |
|---|---|---|
| Help | 649 | 1,090 |
| Arguments | 483 | 742 |
| New friendships | 95 | 118 |
| Fallings-out | 8 | 22 |

A falling-out counts here only if the two also argued in the year in which the friendship ended. Affection fades slowly, so many that end because of a quarrel are counted as drifting apart years later.

## 3. Arguments between friends

| Six worlds, ten years | Before | After |
|---|---|---|
| Share of arguments that are between friends | 23% | **50%** |
| Friendships that survive one: still friends a year later | 82% | 86% |
| Still friends five years later | 66% | 63% |
| A first argument ends the regular meeting of the two | 26% | 29% |
| **A later argument ends it** | 68% | **67%** |

**The first rows look better than they are.** Friends who stop meeting still like each other for years, so one year later most count as friends.

**What happens:** every quarrel leaves some resentment, and time alone doesn't take it away. The next one adds to it, and then somebody stops coming. Before, two who met regularly had about 49 arguments a year in the whole world. Now it is 267.

**Making up rarely comes in time.** Two people who quarrel may meet again within three weeks and apologize, but only if they share a home, work, school or neighborhood. Friends who only meet as friends don't count. And whoever stops coming decides that on the day of the quarrel.

## 4. What it costs

Worlds 21 and 22, three runs each in turn, the middle one counted, with nothing else running. The M1 reference was 12.39 s before and 12.66 s after.

| Ten years, 2,000 people | Before | After | Added | Limit |
|---|---|---|---|---|
| Python alone | 7.2 s | 8.3 s | **1.2 s** | 1 s: **missed** |
| With Rust | 4.7 s | 5.5 s | **0.8 s** | 1 s: kept |
| **Everything, Python alone** | 7.2 s | **8.3 s** | | 10 s: kept |

- A save grows by 0.07 MB a year through it.
- **1.7 s are left for partners and secrets** if the trial stays, and 2.8 s without it.
- 100,000 people weren't measured again. That stays the known problem: 22.5 s with Rust for the first year, before this trial.

## 5. One life

**World 2612. The rule was fixed beforehand:** two adults who were friends and met regularly when the world began. They argued at a meeting, one stopped coming because of it, and later the other asked why. The first pair by number. 95 of 821 pairs qualified.

**Kelly Lynch, 55, and Paul Wong, 56.** They have met at the County Line Diner every fourth Sunday since 1998.

- **2027 to 2030:** Paul comes to Kelly's gathering. In February 2028 Kelly helps Paul, who is glad of it. They grow closer (93 and 83).
- **January 2031:** they argue for the first time, about how to do a job. Paul thinks it was Kelly's fault, and Kelly thinks it was their own. They keep meeting, and in May Paul even brings Kelly into a second group.
- **June 2033:** a second quarrel, about the same thing. This time both think it was their own fault. **Paul stops coming to both meetings that day.**
- **January 2034:** Kelly misses Paul and asks why. **Paul comes back to the Sundays at the diner,** but not to the other group.
- **June 2034:** Paul offers help, and Kelly declines.
- **March 2035:** a third quarrel, out of old resentment. Paul stops coming again. At the end of 2035 they still count each other as friends, but no longer meet.

**What the quarrel changed:** 35 years of Sundays stopped for half a year, came back because Kelly asked, and ended with the next one. Nobody ever apologized.

## 6. The second trial: friends make up first

**Chosen by Jay (2027-01-02), at my suggestion.** After a quarrel, two who meet regularly see each other at their next meeting. Either may apologize there, by the rule that coworkers and neighbors already have. Only then does each decide whether to stop coming. If they argue again instead, they decide at once. No value was changed.

| Six worlds, ten years, a year each | Before | First trial | **Now** |
|---|---|---|---|
| Help | 682 | 1,161 | 1,158 |
| Arguments | 467 | 758 | **863** |
| Apologies at meetings | 0 | 53 | **117** |
| New friendships | 103 | 109 | 110 |
| Fallings-out | 11 | 24 | 32 |
| First quarrels after which somebody stops coming | 29% | 30% | **10%** |
| Later quarrels after which somebody stops coming | 71% | 68% | 53% |
| Number of those later quarrels | 17 | 121 | **230** |
| Share of arguments that are between friends | 23% | 50% | 54% |
| Friendships that survive one, a year later | 82% | 86% | 81% |
| Friendships that survive one, five years later | 66% | 63% | 55% |
| Pairs of friends after ten years | 2,154 | 1,846 | **1,745** |
| Adults without a friend after ten years | 11.1% | 14.4% | 15.4% |

| World 21, 30 years | Before | First trial | **Now** |
|---|---|---|---|
| Pairs of friends in the end | 2,671 | 1,502 | **1,278** |
| Adults without a friend in the end | 9.9% | 21.6% | **26.1%** |

**What went right:** a first quarrel now ends a habit in 10% of cases instead of 30%, and friends apologize more than twice as often at their meetings.

**What went wrong:** the same rule also lets them argue again. Only somebody who thinks the quarrel was their own fault can apologize. Everybody else may argue again or say nothing. So there are about 100 more arguments a year, each leaves more resentment, and the later ones still end most of it. I expected this change to help, and I was wrong.

**The cause lies deeper.** Resentment never falls by itself: only an apology, help or another good experience lowers it (CONFIRMED). But a pleasant evening with a friend isn't saved as such an experience, so years of good meetings don't count against one bad one.

**Cost of ten years at 2,000 people,** measured as in section 4. The M1 reference was 12.27 s before and 12.75 s after.

| | Without any of this | Now | Added |
|---|---|---|---|
| Python alone | 7.6 s | **8.7 s** | **1.1 s** |
| With Rust | 4.7 s | 5.6 s | 0.9 s |

**One life, world 2612, by a rule fixed beforehand:** one apologized at a meeting, the other accepted, and they are still friends who meet in the end. The first of 108 pairs that fit. **Manuel Wenger, 57, and Jeffrey Bauer, 57,** have met at the Cornerstone Café every Friday since 2022.

- **June 9, 2028:** they argue about noise. Jeffrey thinks it was their own fault.
- **June 16, 2028:** the next Friday Jeffrey apologizes, and Manuel accepts. The Fridays go on, each comes to the other's gatherings, and Jeffrey helps Manuel in 2031.
- **September 30, 2033:** they argue about whose turn it was. A week later Jeffrey apologizes again, and this time Manuel doesn't accept it. Both keep coming.
- **At the end of 2035** they still meet and are close, but Manuel carries some resentment.

## 7. Your decision

| | Choice | What follows |
|---|---|---|
| **A (suggested)** | **Take both trials out for now.** New worlds go back to b2edcce. The code stays, switched off | Friendships hold: 2,671 pairs after 30 years. Friends seldom help each other or argue, until old hurts have rules of their own |
| **B** | **One more try: good evenings count.** When friends meet and nothing goes wrong, that is saved as a good experience and eases a small hurt a little | It fits the confirmed rule about resentment. It needs a new value from you, saves more and costs more time. I don't know whether it is enough |
| **C** | Go back to the first trial | 1,502 pairs after 30 years, and 22% without a friend |
| **D** | Keep it as it is now | 1,278 pairs after 30 years, and 26% without a friend |

I suggest A because two tries have failed, and the cause belongs to the later step about old hurts. Until you decide, new worlds have the second trial: `at meetings` in `config/prototype-values.json`.

## 8. Checks

- **All 1,460 tests pass in both versions.** None was skipped. In the last full run two theft tests failed, because their worlds followed this trial. They now keep the friends settings of b2edcce, and that file was run again in both versions. Nothing else changed after the full run.
- **Same seed, same world:** skipped, stepped, reopened and killed while saving, with Rust and with Python alone.
- **Older worlds go on unchanged.** A world of b2edcce matches a fingerprint I took from that code beforehand, with all feelings, meetings and gatherings. So does a world of the first trial. The older worlds still match theirs.
- **No Rust code changed.** All of this is Python.
- **One older fault found and fixed:** if somebody died and nothing else happened in that step, they stayed in their regular meeting, and the world could crash later. Ordinary worlds have no deaths yet, so none of them was affected.
- **Three older tests were adjusted** because they assumed friends never help or argue at their meetings.

The counts, timings and the life of the first trial were made just before the fix for deaths. It only matters where somebody dies, and nobody does in those worlds.
