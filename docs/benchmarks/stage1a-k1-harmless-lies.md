# Stage 1A: innocent liars and returned things, without a screen (K1)

2026-12-31, counted again on 2027-01-01. **Accepted by Jay (2027-01-01, 394ec60) with one fix, which is in these figures:** in new worlds, half of those asked about the hour of the return leave it out, no longer 30%. For new worlds only. The [design](../superpowers/specs/2026-12-31-case-kinds-and-questions.md) is his. **Nothing here is about any case he plays.**

- **The rules work.** Every provable case still has exactly one answer, also with two liars.
- **Three of the four aims are met.** No kind of case is more than half, fewer than one question in three tells nothing new, and there is about one case a year.
- **One is missed, and Jay accepts it:** the first broken story is the wrong one in 8% of the cases, not 25%. Nothing is tuned to reach it.
- **One claim in the first version of this report was wrong.** Giving in does point to the thief ([section 4](#4-naming-by-the-reaction-alone)).

## 1. What is new in a world

| Rule | How it works |
|---|---|
| **The innocent liar** | At most one in each theft. They were outside for a quarter of an hour and say they were somewhere else |
| **Three reasons** | A call about another job they had really applied for, a private moment with a coworker in the last 30 days, or a break of two quarters |
| **Giving in** | The thief and the innocent liar each change their story half the time. Both then say they were outside. Only the innocent person's reason is true |
| **The return** | The hour in which a thing comes back is saved, with everybody on duty. The thief was alone with its place once more. If there is no such moment within 14 days, they keep it |
| **Putting things away** | Innocent people are seen doing it too. Seeing it no longer proves anything |
| **The buyer** | Their word is enough |

## 2. How varied the cases are

The usual 23 worlds, ten years each, 2,000 people.

| Aim | Before K1 | First count | After three changes | **Now, with the fix** | |
|---|---|---|---|---|---|
| No kind is more than half | 91% | 74% | 43% | **44%** | Met |
| The first broken story is the wrong one in at least 1 of 4 | 0% | 5% | 8% | **8%** | Missed, accepted |
| Fewer than 1 in 3 questions tell nothing new | 57% | 55% | 25% | **28%** | Met |
| About one provable case a year | 0.95 | 0.95 | 0.97 | **0.96** | Met |

With a theft whenever somebody has a reason, which gives 764 provable cases and steadier figures, it is 43%, 9% and 27%.

**What the cases are now,** 221 provable ones:

| Kind | First count | **Now** |
|---|---|---|
| False story | 74% | **44%** |
| Returned thing | 13% | **28%** |
| Innocent liar | 9% | **17%** |
| Trail | 4% | **11%** |

A case of two kinds counts once, as the first that fits: liar, then return, then trail.

**Two limits behind these figures:**

- **Only 19% of the cases need a follow-up or the hour of the return.** The others can also be solved by asking everybody where they were. So a returned thing is often a second way to the answer, not the only one.
- **An innocent liar often costs the case.** 39% of all thefts have one, but only 23% of the provable cases. Of the noticed thefts in which there is one, about two in three can't be proven. In the first count that was nearly always because nobody could say that this person was outside.

## 3. What was changed after the first count

Approved by Jay (2027-01-01):

| | First count | **Now** |
|---|---|---|
| A private talk goes back to a private moment | Of the same day | **Of the last 30 days** |
| Hidden, taken home, sold, put back | 30, 30, 25, 15% | **10, 15, 45, 30%** |
| Somebody sees it with its buyer | 50% | **80%** |
| "Did you notice anything after that?" | A question for everybody | **Dropped.** People say it when asked where they were |

- **Money is still never sold.** And if nobody the thief knows could buy a thing, they keep it. So 20% are really sold, 36% put back, 38% taken home and 6% hidden.
- **I don't suggest adding witnesses to reach the last aim.** That would be a clue put there for the player. The silent witness and the cover of step 2 mislead in other ways.

## 4. Naming by the reaction alone

How often somebody is right who names one of those who show a reaction, at random, beside naming anybody on duty at random. Provable cases only.

| They … | Right | Random guess | Cases |
|---|---|---|---|
| give in | **90%** | 15% | 141 |
| leave out the hour it came back | **44%** | 16% | 73 |
| stand by it | 12% | 15% | 220 |
| were seen putting something away | 3% | 14% | 37 |

With a theft whenever somebody has a reason: 87, 46, 12 and 7%.

- **The fix works.** Leaving it out was right in 61% of the cases before, and in 64% with more thefts. Counted by person instead of by case, it went from 49 to 36%, as the reviewer found.
- **Giving in is still a strong hint, and I said the opposite before.** I had compared the thief with innocent liars only. But most cases that can be proven have no innocent liar, so whoever gives in is nearly always the thief.
- **The thief never tells where they were when it came back.** So whoever does tell is innocent. The design wants it that way.
- **One way to weaken the first hint, only measured and not set:** the thief gives in 25% of the time and an innocent liar 75%. Then naming whoever gives in is right 65% of the time, and standing by it 20%. It costs few cases: 3.15 instead of 3.32 a year with more thefts. Jay decided against any tuning (CONFIRMED, 2027-01-01).

## 5. What to know

1. **Being seen putting something away points to the thief in only 7 to 12% of the cases.** Before, it was always the thief.
2. **The example in the design was wrong.** Ruth was alone, so it was her word against Sam's. I added Ben, who was with her.

**What I decided myself:**

- **Nobody lies by saying they were outside.** It would give the thief away, because outside is what the innocent liars hide.
- **If the innocent lie is about a time when the thing could have been taken, somebody has to place that person outside.** Otherwise the case is not given, not even if the buyer names the thief. The player should be told this rule.
- **Somebody still has to contradict the thief,** except when the buyer names them.
- **A private talk takes place in the hour of the theft.** The save knows only that the two had a private moment in the last 30 days, which nobody else saw.
- **Everybody who has something harmless to hide lies about it,** unless somebody else in that theft already does. Less would stay below one in three.

Apart from those in section 3, all values are first guesses, under `work.theft` in `config/prototype-values.json`.

## 6. Cost

| More than without thefts, a year | Limit | Measured |
|---|---|---|
| 2,000 people, with Rust | 0.05 s | 0.02 to 0.03 s |
| 2,000 people, Python alone | 0.05 s | 0.01 to 0.03 s |
| 100,000 people, with Rust | 1.5 s | **1.4 s** in the whole year, 1.2 s of it inside the step |
| Save size, 2,000 / 100,000 | 0.05 / 1 MB | under 0.01 / 0.06 MB |
| Memory, 100,000 | 20 MB | about 2 MB, within the noise |

100,000 people: three runs each in turn, year two, the middle one, 11.8 s without and 13.2 s with. The three pairs differ by 1.3, 1.6 and 1.3 s, so one is over the limit. **The limit is met, but with little room.** With the values of the first count it was 1.2 s. More things come back now, and each return means working out another hour. The next step that adds work here should make the step faster first. No rule moved to Rust.

## 7. Checks

| Check | Result |
|---|---|
| Same seed: in one step, in many, closed and reopened, cut off while saving, with Rust and with Python alone | The same world |
| Worlds with the settings of rules 20 and of both older versions | The same thefts as with the code of their time |
| The three diner cases | The same, compared with the saved spoiler file |
| Every provable case solved by trying every story, with and without a harmless liar, 23 worlds twice | One answer each time, the thief |
| 300 made-up cases, checker against trying every story | The same suspects each time |
| Every harmless lie | Hides a real application, private moment or break |
| The hour of every return | Everybody was really on duty, and the thief alone with the place for a quarter |
| No player page reads any of it | True. The developer page shows all of it |
| All tests, with Rust and with Python alone | 1,317 each, all passed, none skipped |

**The checks found one mistake of mine.** A case could count as proven by the buyer's word although nobody could place the innocent liar. That is fixed, with a test of its own, and all figures here are from after it.

To repeat: `py -3.14 tools/theft_report.py kinds <folder>`.
