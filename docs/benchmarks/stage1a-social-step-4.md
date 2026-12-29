# Stage 1A: social life, step 4

2026-12-28. **Accepted by Jay that day, pending his play test,** with one change: a declined race is now saved as a race ([argument subjects](stage1a-argument-subjects.md)). The figures here are from before that change. Playing, asking to join, competing, and protecting a sibling (C-08), as ordered that day. The rules are in the [plan](../superpowers/specs/2026-12-27-social-life-part-1-plan.md), sections 8 and 15.

**Every limit is met.** The room at 100,000 people is thin on a slow day, and argument subjects would then no longer fit safely (section 4).

| Added by social life | Limit | bc5d485 | Step 4 |
|---|---|---|---|
| 2,000 people, a year, **without Rust** | 0.2 s | 0.168 to 0.184 s | **0.178 to 0.188 s** |
| 2,000 people, a year, **with Rust** | 0.2 s | 0.075 to 0.079 s | **0.075 to 0.079 s** |
| 100,000 people, year ten, with Rust | 6 s | 5.89 s | **5.79 s** |
| 100,000 people, memory, with Rust | 300 MB | 208 MB | **221 MB** |

Both columns were measured in turn in the same sessions, on slow days. The M1 reference was 11.88 and 12.45 s for 2,000 people, and 12.63 and 13.18 s for 100,000.

## 1. What a player sees

Six worlds of 2,000 people, ten years, by age at the start.

| Age at the start | Moments each, before | **Now** | Forecast | With none, now | Forecast |
|---|---|---|---|---|---|
| 0–5 | 3.3 | **3.6** | 3.7 | 7% | 5% |
| 6–12 | 5.7 | **6.0** | 5.8 | 1% | 1% |
| 13–17 | 6.0 | **6.0** | 5.6 | 1% | under 1% |
| 18–29 | 5.8 | **5.8** | 5.6 | 1% | 1% |
| 30–44 | 5.4 | **5.4** | 5.2 | 1% | 1% |
| 45–64 | 5.5 | **5.5** | 5.3 | 1% | 1% |
| 65–74 | 4.8 | **4.8** | 4.7 | 1% | 1% |
| 75 and over | 4.2 | **4.2** | 4.3 | 2% | 2% |
| **Everyone from 6** | 5.4 | **5.4** | 5.2 | 1% | 1% |

24.0% of all moments are in public, as before.

## 2. What children of 6 to 12 do

How often a child starts each, in ten years at that pace.

| | Before | **Now** | Of these in public, now |
|---|---|---|---|
| Play | 0 | **1.9** | 0.6 |
| Ask to join | 0 | **1.2** | 0.3 |
| Race a brother or sister | 0 | **0.06** | 0.01 |
| Help | 4.7 | **3.3** | 0.8 |
| Argue | 3.3 | **2.4** | 0.6 |
| Apologize | 1.7 | **1.4** | 0.4 |

- **Children argue and help a little over a quarter less often than before,** because the same free moments now also go to games. Nobody got more or fewer free moments.
- **Racing is rare:** about 18 in a world in ten years, and 2 or 3 of them in public. Few children have a brother or sister in reach and choose it.

## 3. Protecting a sibling (C-08)

- **It happened 6, 12, 13, 15, 18 and 20 times in six worlds of 2,000 over ten years: 14 on average.** That is 1.4 a year, and the plan expected one or two.
- A brother or sister asked later in private 2 to 11 times, 7 on average. No page shows that.
- Three sides are saved. Only the two siblings' pages show it.
- At 100,000 people it is far rarer than in the region, once or twice a year. That benchmark population was made without families like the region's: only 32 pairs of young siblings share a home.

## 4. Time and memory

Mains power, middle of three runs, old and new code in turn.

| 100,000 people, year ten, with Rust | Year | Added | Memory added | Save added |
|---|---|---|---|---|
| Without social life | 9.17 s | | | |
| bc5d485 | 15.06 s | 5.89 s | 208 MB | 9.7 MB |
| **Step 4** | 14.96 s | **5.79 s** | 221 MB | 9.9 MB |

- **The reference was 12.63 s before and 13.18 s after, 12.9 s on average.** So the estimate for a session at 12.9 s is the measurement itself: **5.8 s**. In a session at about 11.4 s I estimate 5.1 s.
- The difference of 0.1 s between the two versions is chance. Runs differ by up to 0.4 s.
- **Year ten flatters step 4.** Nobody is born yet, so only 3,900 of the 7,900 children of 6 to 12 are left by then. In year one, with all of them, step 4 took 0.3 s longer than bc5d485 (11.67 s against 11.37 s, three runs each, no reference taken). With the usual number of children, year ten would take about 0.15 s more: **about 5.9 to 6.0 s on a slow day (estimate).**

### Do argument subjects still fit?

They were estimated at 0.2 to 0.3 s.

| M1 reference | Added now | With subjects (estimate) | Limit 6 s |
|---|---|---|---|
| About 11.4 s (estimate) | 5.1 s | 5.3 to 5.4 s | **Fits** |
| 12.9 s (measured) | 5.8 s | 6.0 to 6.1 s | **Does not fit safely** |

They need about 0.3 s saved elsewhere first, or more once births keep the number of children up. At 2,000 people without Rust, only 0.01 to 0.02 s is left, for argument subjects and all of Part 2.

## 5. Two lives to read

As their pages show them after ten years. World 2612, public moments only. The first two cases were picked by a rule set beforehand (`tools/social_report.py`).

**A child: Emmanuel Rosario, 6 at the start.**

| Date | Age | |
|---|---|---|
| 2028-10-30 | 8 | Emmanuel clapped twice. Jonathan Nakamura answered with three claps, and the two kept going. |
| 2030-01-05 | 10 | Layla Boyer held Emmanuel's bag open while he packed away a model. |
| 2032-05-25 | 12 | Emmanuel asked for a turn with Jonathan Nakamura's jump rope. "After ten," he said. |
| 2033-03-26 | 13 | "Sorry," Layla Boyer said, sliding over to give Emmanuel room on the bench. |
| 2034-02-20 | 14 | "Want me to hold that?" Harper Perry asked. Emmanuel moved the folder to the other arm. "No, I'm good." |

**A pair of siblings: Savannah and Benjamin Walker, 7 and 9.** The rule picked a pair with nothing public between them. Between the two there were three arguments, an apology and some help in ten years, all in private, so neither page mentions the other.

**A second pair, chosen because C-08 happened: Alan and Noel Ramirez, 15 and 7 on that day.** It is the first case in that world.

| Date | On whose page | |
|---|---|---|
| 2027-09-07 | Noel and Kit | "I picked that leaf!" Noel said. Kit Choi held up the red maple leaf. "I did." |
| 2027-09-07 | Noel and Alan | Alan Ramirez stood beside Noel outside Millbrook School 1 and said "Leave her alone." |
| 2028-02-05 | Noel and Kit | Noel asked Kit Choi to play at Millbrook Trading 2. Kit said "No." |

**What no page says:** Noel thought the quarrel was her own fault and would rather have handled it alone. Kit backed down, and likes Alan less since. Alan thinks he misread it. The brother and sister helped each other four more times by 2035, always in private.

## 6. Missing lines

Plain wording was used in these cases. Four worlds, ten years, 689 public moments of these kinds.

| What happened | Without a line | Of |
|---|---|---|
| **A game turned down** | about 112 | all of them |
| **Standing up for a brother or sister** | 51 | all of them |
| **Asking to join and being let in, mostly outside a shop or restaurant** | about 20 | |
| **Asking to join and being refused,** away from the few places that have a line | about 21 | |
| **A child of 6 to 12 playing with a grown brother or sister** | about 19 | |
| **A race** | 9 | all of them |

The first two would do the most. No line for a race or for standing up can be written yet: the lines file has no letter for those two acts.

## 7. Checks

| | Without Rust | With Rust |
|---|---|---|
| All 730 tests | Pass | Pass |
| 2,000 people, four worlds, ten years: skipped, 90-day steps, 7-day steps, reopened every 200 days | One world each | The same worlds |
| 100,000 people, year ten in one go | One world | The same |
| 100,000 people, killed three times while saving, then carried on | The same | The same |
| 100,000 people, 30-day steps, reopened after each | Not run | The same |
| Three worlds that bc5d485 made and lived for three years, carried on to year ten | As with bc5d485 | As with bc5d485 |

- **In an older world one thing differs:** each new event is stamped with the number of the rules that wrote it, now 11 instead of 10. It was so at every earlier change of rules. Nothing reads it.
- **Moved to Rust:** the condition for playing together, and one more quality (sociability) for choosing what to do. Rust's memory of people also answers who somebody's brothers and sisters are. That is a fact and not a rule. Asking to join, C-08 and everything else decided in this step is in Python only.
