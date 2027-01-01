# Stage 1A: theft in real places, the truth (J2a.2a)

2026-12-31. For new worlds only. The [design](../superpowers/specs/2026-12-31-j2a2-theft-in-real-places.md) is Jay's, version 1.1. **Built, not committed, awaits his review.** No player page shows anything of it. Cases, naming, customers and shops are not built.

- **It works, and every provable case has exactly one answer.** 232 cases in 46 runs of ten years were also solved by trying every possible story.
- **There are far too few cases.** With my guess for the chance there is **one provable case in three years, not three a year.** Even if everybody who could steal did, there would be 0.7 a year. [Section 3](#3-what-could-give-more) has the options. Jay chooses.
- **About two thirds of the noticed thefts can be proven,** well above the limit of 3 in 10. Items more often (about 75%) than money (about 57%).
- **All limits are met.**

## 1. What happens in a world

Seeds 31 to 33 and 101 to 120, ten years each, 2,000 people. "Certain" is the same with a chance of 100%. It shows the most that these rules can give.

| | As built (chance 30%) | Certain (100%) |
|---|---|---|
| Thefts a year | 0.55 | 1.12 |
| Noticed | 0.49 | 0.98 |
| **Provable cases a year** | **0.33** (0 to 0.9) | **0.67** (0.1 to 1.3) |
| Noticed thefts that can be proven | 68% | 69% |
| Items for each money theft (aim: 2) | 1.7 | 2.1 |
| Provable: items | 73% of 74 | 75% of 152 |
| Provable: money | 59% of 39 | 56% of 73 |
| Thefts by somebody who had done it before, in 230 years | 2 | 5 |
| Worlds without one provable case in ten years | 1 of 23 | 0 of 23 |

**Where and why,** chance of 100%, 257 thefts:

| | |
|---|---|
| Places | Diners 164, tavern 32, bakery 24, café 19, evening restaurant 18 |
| Reasons | Somebody at home lost a job 131, resentment 67, their own post is ending 46, not promoted 13 |
| People on duty | Every number from 4 to 9, mostly 7 to 9 |
| Why it cannot be proven | Nobody contradicts the thief 38, it could be somebody else 32 |

- **Spite is not the main reason.** I had told Jay it would be. A job lost at home is: half of all thefts.
- **Money is harder to prove** in part because it is never sold, so nobody sees it with a buyer.
- **Lost jobs and quiet lives do not change.** Nothing follows from a theft yet, and a test compares every other table with a world without thefts.

## 2. Why so few

Measured before version 1.1, with a chance of 100%, in 12 worlds over ten years. For 2,000 people a year:

| | Left |
|---|---|
| Free moments of the 120 to 140 people who work at the eight places | 212 |
| Not spent on another person | 102 |
| With a reason that has not served before | 6.7 |
| By somebody who would, on a day they work | 3.5 |
| With 4 to 9 people on duty for a whole hour | 2.0 |
| And the person they resent is there | 1.3 |
| **Thefts** | **1.2** |

The two large losses are that **few people have a reason,** and that **they think of it less than twice a year.**

## 3. What could give more

Experiments in six seeds over ten years. **None is in the game.** For shops I guessed how people move about, because nobody has designed their rooms.

| | Chance | Thefts a year | **Provable cases a year** | Thefts by repeat thieves |
|---|---|---|---|---|
| **The eight places, as built** | 30% | 0.6 | **0.4** | 0% |
| | 100% | 1.2 | 0.7 | 0% |
| **The eight places, and a thought once a month** | 10% | 2.1 | **1.2** | 2% |
| | 30% | 3.9 | 2.3 | 11% |
| **With shops, garages and farms** | 30% | 1.4 | 1.0 | 1% |
| | 100% | 3.2 | 2.0 | 1% |
| **Both** | 5% | 3.3 | 2.0 | 3% |
| | **10%** | 5.1 | **3.1** | 5% |
| | 30% | 9.2 | 5.7 | 13% |
| Every workplace | 30% | 2.2 | 1.4 | 1% |

"A thought once a month": whoever has a reason thinks of it once in 30 days, instead of only in the free moments they have for everything else.

**Suggested:** the thought once a month, at 10% a month, with the eight places. It gives about one case a year now, and three when shops join in the second version. Raising the chance alone to 30% a month gives 2.3 now, but then one theft in nine is by a repeat thief, and somebody with a reason steals almost as a rule.

**It costs something:** more people have to be looked at, so time and memory must be measured again at 100,000 people.

## 4. Ten thefts to read

`py -3.14 tools/theft_report.py read <folder>`, then open `thefts.html`. It has the newest theft of each of the first ten seeds from 101 on. Nobody chose them. In a world of your own: Diagnostics, then Thefts, with `--developer`.

**Questions while reading:** is the reason strong enough, is what was taken believable, and would you have stolen it then?

## 5. What I chose, and what looks wrong

1. **The tip jar is left out.** No hour after closing has 4 to 9 people on duty at any of the eight places.
2. **A refused promotion points to something of the workplace,** not of a person.
3. **The reason decides what can be taken;** the mix only where both money and an item are possible.
4. **A reason lasts a year,** even if the person at home has found work since. Jay's rule forbids reading whether somebody has a job, so the event alone counts. Some thefts come nine months after it.
5. **"At a free moment during their shift" became "on a day they work".** The engine has no clock within the day.
6. **A thing can be put back after it was missed.** One of the ten is like that.
7. **One theft a day at a place, and each event is a reason only once.**
8. **The part of the daily rule about work is now frozen for new worlds,** as the design says. Accepting this step accepts that, although step 1 of daily places still awaits review.

All numbers are first guesses, under `work.theft` in `config/prototype-values.json`.

## 6. Cost

| More than without thefts, a year | Limit | Measured |
|---|---|---|
| 2,000 people, with Rust | 0.05 s | 0.01 to 0.02 s |
| 2,000 people, Python alone | 0.05 s | 0.01 s |
| 100,000 people, with Rust | 1.5 s | **1.0 s** in the whole year, 0.55 s of it inside the step |
| Save size, 2,000 / 100,000 | 0.05 / 1 MB | under 0.01 / 0.02 MB |
| Memory, 100,000 | 20 MB | **15 MB** |

100,000 people: three runs each in turn, year two, the middle one, 12.2 s without and 13.2 s with. **That includes social life, which the M2 limit of 12.0 s does not.** Without it J2a took 8.5 s, so about 9.5 s with thefts; that sum was not measured. The M1 reference was not run beside it. The first version of this step took 20 to 22 MB. Now it reads first what rules most people out; the thefts are the same.

No rule moved to Rust.

## 7. Checks

| Check | Result |
|---|---|
| Same seed: in one step, in many, closed and reopened, cut off while saving, with Rust and with Python alone | The same world |
| Everything else in a world with thefts, beside the same world without | The same in every table |
| Everybody in the hour was really on duty for all of it, and nobody else was. Small moments are where they were | True for every theft of three test worlds |
| Every reason is a real saved event from the year before, and serves once | True |
| Swapping everybody's sex, or only whether the one at home has a job | The same thefts; the same reasons |
| Every provable case solved by trying every story, 23 worlds, twice | One answer each time, the thief. In 30 of the 232 it takes the trace of the thing |
| A customer added by hand to a case | The checker takes them, the daily rule gives them no work there |
| No player page reads thefts; all theft records removed from a world | No answer on a player page changes |
| Older worlds, three more years, both versions: three of Jay's, two of J1, three of J2a, two of J2a.1 | The same as with the code of their time, apart from the rule number on each event and the save's own checksum |
| All tests, 1,250 in 72 files, none skipped | All passed, with Rust and with Python alone |

**Found and fixed on the way:** a crash when a small moment happened at the same place that day; a crash when a child had been born, with Rust only; and my file had the same name as the first handwritten case, so it is now `theft_proof.py`.

**Not tested yet:** "no line says that nobody else was there". There are no lines before J2a.2b.

New worlds have recipe 20, rules 18 and save format 14. Older worlds keep theirs and have no thefts. Four of Jay's oldest saves (`jay`, `jay2`, `jay-test3`, `jay-test4`) could not be continued before this step either.
