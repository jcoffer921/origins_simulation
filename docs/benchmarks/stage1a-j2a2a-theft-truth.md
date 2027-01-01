# Stage 1A: theft in real places, the truth (J2a.2a)

2026-12-31. For new worlds only. The [design](../superpowers/specs/2026-12-31-j2a2-theft-in-real-places.md) is Jay's, version 1.2. He accepted the first version (735c484) in principle and asked for changes. **Those are accepted too (aef3137, 2026-12-31).** What he changed with that, two rules about the owner, is measured in the [next report](stage1a-j2a2b-playable-case.md#the-two-small-changes-to-theft); the figures here are those of aef3137. No player page shows anything of it. Cases, naming, customers and shops are not built.

- **About one provable case a year:** 0.94, between 0.4 and 1.6 in 23 worlds. It was 0.33.
- **Every provable case has exactly one answer.** 987 cases in 46 runs of ten years were also solved by trying every possible story.
- **61% of the noticed thefts can be proven,** less than before (68%). Calmer rooms explain most of it ([section 2](#2-what-calmer-rooms-do)).
- **All limits are met,** the one for time at 100,000 people narrowly.

## 1. What happens in a world

Seeds 31 to 33 and 101 to 120, ten years each, 2,000 people. "Certain" is the same with a chance of 100%. It shows the most that these rules can give.

| | First version (30%) | **Now (10%, every 30 days)** | Now, certain (100%) |
|---|---|---|---|
| Thefts a year | 0.55 | **1.70** | 5.90 |
| Noticed | 0.49 | **1.56** | 5.38 |
| **Provable cases a year** | 0.33 (0 to 0.9) | **0.94** (0.4 to 1.6) | 3.35 (2.1 to 4.9) |
| Noticed thefts that can be proven | 68% | **61%** | 62% |
| Items for each money theft (aim: 2) | 1.7 | **1.7** | 1.4 |
| Provable: items | 73% of 74 | **69% of 226** | 67% of 721 |
| Provable: money | 59% of 39 | **47% of 132** | 55% of 516 |
| Thefts by somebody who had done it before, in 230 years | 2 | **8 of 392** | 182 of 1,358 |
| Worlds without one provable case in ten years | 1 of 23 | **0 of 23** | 0 of 23 |

**Where and why,** now, 392 thefts:

| | |
|---|---|
| Places | Diners 253, tavern 44, bakery 42, café 35, evening restaurant 18 |
| Reasons | Resentment 130, somebody at home lost a job 128, their own post is ending 104, not promoted 30 |
| People on duty | 4: 31, 5: 58, 6: 72, 7: 78, 8: 88, 9: 65 |
| What became of it | Taken home 224, hidden 72, put back 59, sold 37 |
| Why it cannot be proven | It could be somebody else 82, nobody contradicts the thief 59 |

**How often each thing is taken**

| Thing | Thefts | Share |
|---|---|---|
| Cash box | 82 | 21% |
| Jacket (new) | 73 | 19% |
| Phone | 63 | 16% |
| Cash envelope | 62 | 16% |
| Case of bottles | 48 | 12% |
| Watch (new) | 31 | 8% |
| Ring | 27 | 7% |
| Set of knives | 4 | 1% |
| Notebook of recipes (new) | 2 | 1% |

- **No single thing is more than a quarter.**
- **The notebook of recipes is rare.** I let only a grudge point to it, because it is hard to sell, and the grudge must then be against a chef or a baker who is there.
- **Lost jobs and quiet lives do not change.** Nothing follows from a theft yet, and a test compares every other table with a world without thefts.

## 2. What calmer rooms do

`stays` is now 0.8 instead of 0.5. **How many different stretches each person's hour has.** A new room or new company begins another:

| Stretches | With 0.5 | **With 0.8** |
|---|---|---|
| 1, the same all hour | 2% | **13%** |
| 2 | 11% | **30%** |
| 3 | 32% | **38%** |
| 4, something new every quarter | 55% | **18%** |
| On average | 3.4 | **2.6** |

**What it costs,** the same 23 seeds:

| | Noticed thefts that can be proven, 0.5 | 0.8 |
|---|---|---|
| First version, chance 100% | 69% | 66% |
| Now, chance 100% | 63% | 62% |
| **Now, chance 10%** | 66% | **61%** |

- **The three points the reviewer found are confirmed** with the rules of the first version. My worlds start a little lower: 69% instead of 72%.
- **With the usual chance I see five points, with the certain one only one.** There are about 360 noticed thefts in each column of the last row, so two or three points either way are luck.
- **Provable cases went from 1.06 to 0.94 a year.** That is still about one.

## 3. What changed

| Change | How it works |
|---|---|
| **Once every 30 days** | Each person has a day of their own, drawn once. If it is a day off, nothing happens that time |
| **A reason ends** | After a year, or for a job lost at home on the day that person starts a new job. Only the saved event is read |
| **New things** | A watch and a notebook in the kitchen, a jacket in the storeroom. Each belongs to somebody on duty. The phone counts for less |
| **The owner never sees it being hidden** | They are left out when the witness is chosen |
| **Cash is money on the developer page** | It was called an item |
| **Calmer rooms** | Section 2 |

**My own change:** money is now taken half the time when both money and an item are possible. It was 40%. The new things are all items, and this keeps the mix near two items for each money theft.

**The experiments with shops, garages and farms** were in the first report (735c484). With the thought once a month at 10% they gave 3.1 provable cases a year, with rooms I had guessed. They are no longer in the tool.

## 4. Ten thefts to read

`py -3.14 tools/theft_report.py read <folder>`, then open `thefts.html`. Ten new ones are in `bench-results/theft/`, which is not committed. It has the newest theft of each of the first ten seeds from 101 on. Nobody chose them. In a world of your own: Diagnostics, then Thefts, with `--developer`.

**Questions while reading:** is the reason strong enough, is what was taken believable, and would you have stolen it then?

## 5. What to know

1. **Some reasons are old.** One of the ten thefts comes ten months after the argument behind it, another almost a year after a refused promotion. Both are within the year he set.
2. **The owner could still be the one who later sees the thing with its buyer.** Fixed for new worlds after this report.
3. **"At a free moment during their shift" is "on a day they work".** The engine has no clock within the day.
4. **A thing can be put back after it was missed.**
5. **One theft a day at a place, and each event is a reason only once.**

`every`, `chance` and `stays` are Jay's. All other numbers are first guesses, under `work.theft` in `config/prototype-values.json`.

## 6. Cost

| More than without thefts, a year | Limit | Measured |
|---|---|---|
| 2,000 people, with Rust | 0.05 s | 0.03 to 0.04 s |
| 2,000 people, Python alone | 0.05 s | 0.01 to 0.03 s |
| 100,000 people, with Rust | 1.5 s | **1.3 s** in the whole year, 1.1 s of it inside the step |
| Save size, 2,000 / 100,000 | 0.05 / 1 MB | under 0.01 / 0.05 MB |
| Memory, 100,000 | 20 MB | about 1 MB, within the noise |

100,000 people: three runs each in turn, year two, the middle one, 12.3 s without and 13.5 s with. The three pairs differ by 1.0, 1.3 and 1.4 s. **This is close to the limit, and the computer's speed varies by more than what is left.** The step is slower than before because more people think of it more often. My first version of the changes missed both limits (about 1.5 s and 22 MB), so the step now reads less. The thefts stayed the same.

**These times include social life, which the M2 limit of 12.0 s does not.** The M1 reference was not run beside it.

No rule moved to Rust.

## 7. Checks

| Check | Result |
|---|---|
| Same seed: in one step, in many, closed and reopened, cut off while saving, with Rust and with Python alone | The same world |
| Everything else in a world with thefts, beside the same world without | The same in every table |
| Everybody in the hour was really on duty for all of it, and nobody else was. Small moments are where they were | True for every theft of three test worlds |
| Every reason is a real saved event from the year before, and serves once | True |
| A job lost at home after that person started another | Never used |
| The owner of a thing as the witness who saw it being hidden | Never |
| Cash on the developer page | Shown as money |
| Swapping everybody's sex, or only whether the one at home has a job | The same thefts; the same reasons |
| Every provable case solved by trying every story, 23 worlds, twice | One answer each time, the thief. In 118 of the 987 it takes the trace of the thing |
| A customer added by hand to a case | The checker takes them, the daily rule gives them no work there |
| No player page reads thefts; all theft records removed from a world | No answer on a player page changes |
| Older worlds, three more years, both versions: three of Jay's, two of J1, three of J2a, two of J2a.1, four of 735c484 | The same as with the code of their time, apart from the rule number on each event and the save's own checksum |
| All tests, 1,257 in 72 files, none skipped | All passed, with Rust and with Python alone |

**Found and fixed on the way,** in the first version: a crash when a small moment happened at the same place that day; a crash when a child had been born, with Rust only; and my file had the same name as the first handwritten case, so it is now `theft_proof.py`.

**Not tested yet:** "no line says that nobody else was there". There were no lines before J2a.2b, which tests it.

New worlds have recipe 21, rules 19 and save format 14. Older worlds keep their own settings: those of 735c484 go on with its thefts, those before it have none. Four of Jay's oldest saves (`jay`, `jay2`, `jay-test3`, `jay-test4`) could not be continued before this step either.
