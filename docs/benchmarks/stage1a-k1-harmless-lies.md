# Stage 1A: innocent liars and returned things, without a screen (K1)

2026-12-31, counted again on 2027-01-01 with the three changes Jay approved. For new worlds only. The [design](../superpowers/specs/2026-12-31-case-kinds-and-questions.md) is accepted except for its lines. Nothing new can be played yet. **Nothing here is about the three diner cases,** which are exactly as they were.

- **The rules work.** Every provable case still has exactly one answer, also with two liars.
- **Three of the four aims are now met.** No kind of case is more than half, fewer than one question in three tells nothing new, and there is about one case a year.
- **One is still missed:** the first broken story is the wrong one in 8% of the cases, not 25%. It probably needs the kinds of step 2.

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

| Aim | Before K1 | First count | **Now** | |
|---|---|---|---|---|
| No kind is more than half | 91% | 74% | **43%** | Met |
| The first broken story is the wrong one in at least 1 of 4 | 0% | 5% | **8%** | **Missed** |
| Fewer than 1 in 3 questions tell nothing new | 57% | 55% | **25%** | Met |
| About one provable case a year | 0.95 | 0.95 | **0.97** | Met |

With a theft whenever somebody has a reason, which gives 767 provable cases and steadier figures, it is 43%, 9% and 24%. How often a line returns can't be measured before there are lines.

**What the cases are now,** 223 provable ones:

| Kind | First count | **Now** |
|---|---|---|
| False story | 74% | **43%** |
| Returned thing | 13% | **29%** |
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

## 4. What to know

1. **A reaction gives nothing away.** 71% of those who give in are the thief, and so are 71% of the liars who stand by their story. That is simply their share of all broken stories. It works because both give in equally often, so those two values should stay equal.
2. **Being seen putting something away points to the thief in only 7 to 12% of the cases.** Before, it was always the thief.
3. **The example in the design was wrong.** Ruth was alone, so it was her word against Sam's. I added Ben, who was with her.

**What I decided myself:**

- **Nobody lies by saying they were outside.** It would give the thief away, because outside is what the innocent liars hide.
- **If the innocent lie is about a time when the thing could have been taken, somebody has to place that person outside.** Otherwise the case is not given, not even if the buyer names the thief. The player should be told this rule.
- **Somebody still has to contradict the thief,** except when the buyer names them.
- **A private talk takes place in the hour of the theft.** The save knows only that the two had a private moment in the last 30 days, which nobody else saw.
- **Everybody who has something harmless to hide lies about it,** unless somebody else in that theft already does. Less would stay below one in three.

Apart from those in section 3, all values are first guesses, under `work.theft` in `config/prototype-values.json`.

## 5. Cost

| More than without thefts, a year | Limit | Measured |
|---|---|---|
| 2,000 people, with Rust | 0.05 s | 0.02 to 0.03 s |
| 2,000 people, Python alone | 0.05 s | 0.01 to 0.03 s |
| 100,000 people, with Rust | 1.5 s | **1.4 s** in the whole year, 1.2 s of it inside the step |
| Save size, 2,000 / 100,000 | 0.05 / 1 MB | under 0.01 / 0.06 MB |
| Memory, 100,000 | 20 MB | about 2 MB, within the noise |

100,000 people: three runs each in turn, year two, the middle one, 11.8 s without and 13.2 s with. The three pairs differ by 1.3, 1.6 and 1.3 s, so one is over the limit. **The limit is met, but with little room.** With the values of the first count it was 1.2 s. More things come back now, and each return means working out another hour. The next step that adds work here should make the step faster first. No rule moved to Rust.

## 6. Checks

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
