# M2B speed plan, before part 3 of step A

**PROPOSED, 2026-12-26. No code is written, and none is authorized.** The owner asked for this plan if year ten took more than 9.4 s. It took 9.88 s, or 11.16 s by the stricter figure ([times](../../benchmarks/stage1a-m2b-step-a-part-2.md#times)).

## 1. Result

- **The largest cost is writing each month to disk,** not the number of statements: 2.6 s of year ten.
- **One setting removes most of the excess.** Writing every three simulated months instead of every month took year ten from 10.4 s to 8.2 s on a copy, with exactly the same world.
- **Expected after step 1:** about 7.8 s, or 8.8 s by the stricter figure. That is below 9.4 s, so steps 2 and 3 are only needed if it falls short.
- Nothing here saves less history or reduces activity.

## 2. Goal

Year ten at 100,000 people, middle of three runs, at 9.4 s or below by the stricter figure where it applies. In a session as fast as the last one that means 8.3 s measured, so 1.6 s must go.

## 3. Where the time goes

One run of each year with every statement timed, seed 2026. Timing them adds some time, so this is a guide.

| Seconds | Year one | Year ten | |
|---|---|---|---|
| **Writing to disk (COMMIT)** | **1.63** | **2.61** | 14 times a year. Later years change more scattered parts of a larger save |
| Timers: saving the next date | 0.91 | 0.83 | About 297,000 rows |
| Timers: reading those due | 0.47 | 0.48 | About 290,000 rows |
| Queue: adding, removing and reading | 0.57 | 0.66 | |
| Vacancies, applications and refusals | 0.43 | 0.63 | More empty posts advertised again |
| Reading a workplace's posts at its review | 0.17 | 0.39 | It looks through every past advertisement of each empty post |
| Other statements | 1.34 | 1.45 | None above 0.14 s in year ten |
| **All SQLite** | **5.52** | **7.05** | |
| Everything else | 2.6 | 2.8 | The rules themselves, in Rust and Python |
| **The whole advance** | **8.14** | **9.89** | |

- **SQLite is about 70% of the time,** more than the half in the reviewer's profile. COMMIT was not one of the reviewer's two groups.
- **Year ten is 1.75 s slower than year one. COMMIT alone is 1.0 s of that.**
- The 10,000 batch writes are mostly small ones from the reviews. Together they cost about 0.6 s, less than the 13 large timer writes.

## 4. What was tried

Year ten from the same nine-year-old save, on copies, by changing settings only. Three rounds each, in alternating order. Every one gave the same world.

| Setting | Middle, seconds | |
|---|---|---|
| As now: write every month | 10.40 | |
| Write every two months | 9.45 | |
| **Write every three months** | **8.23** | **Proposed** |
| Fold the log into the save only at the end | 9.68 | Small gain. The log could grow very large in a long advance |
| Three months, and fold at the end | 8.09 | Hardly better than three months alone |
| Twice the memory for SQLite | 11.04 | No gain |
| Let the computer delay disk writes | 10.87 | No gain, and less safe in a power cut |

Runs of the same setting differed by up to about 1 s, so small differences mean nothing.

## 5. Steps

Each step is measured before the next one starts. **Stop as soon as the goal is met.**

| Step | What | Expected saving | Risk |
|---|---|---|---|
| **1** | Write every three simulated months. Two settings change: `page_span_seconds` from 30 to 90 days, `page_size` from 50,000 to 150,000 | About 2 s (measured) | After a kill or power cut, up to three simulated months are worked out again instead of one. They come out the same. Cancelling and the progress shown also move in steps of three months, about 2 s at 100,000 people and hardly noticeable in the test region |
| **2** | Keep each workplace's posts, and which of them someone has agreed to start in, in memory. The review then reads neither | About 0.3 s (estimate) | Medium: both versions must hold the same facts. The rule itself stays in Python |
| **3** | Group the statements that run once for each person: cancelled queue rows (16,000 calls), single posts (10,000) and levels (9,400) | 0.1 to 0.2 s (estimate) | Low |

**Not proposed:**

- Copying the workplace reviews to Rust. It saves at most about 0.5 s, and the rule would then exist twice.
- Safer-looking but slower or weaker disk settings, for the reasons in section 4.
- Any change to what is recorded, how often people look, or how often posts are advertised.

## 6. Checks

1. Whole worlds before and after are identical, in both versions, at 2,000, 10,000 and 100,000 people, at several page limits and stepped.
2. Killed five times and resumed: one sound world. Cancelling keeps the date reached and leaves a sound save.
3. An advance of one month still ends on its own day.
4. Memory is reported. Three months are held at once instead of one.
5. Years one, two and ten are timed as before, with the reference beside them, on a quiet computer.

## 7. Question for the owner

**May step 1 be done, and steps 2 and 3 only if step 1 falls short of 9.4 s?** Recommended: yes, before part 3.
