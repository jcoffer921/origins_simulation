# What friends, partners and secrets would cost

**Step 2 of the [friends plan](../superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md): measured. Jay chose A (CONFIRMED, 2027-01-02).** Friends, the first real part, are [built and measured](stage1a-friends.md). 2027-01-02. Nothing in the engine was changed. The rough version was written outside the repository and has been thrown away, as planned.

**Result: it doesn't fit the limit of 0.2 s a year in Python alone.** With Rust it fits only at the low guess. The plan's estimate was right.

| All social life added to a year, 2,000 people | Low guess | Middle | High guess | Limit |
|---|---|---|---|---|
| **Python alone** | 0.31 s | **0.39 s** | 0.51 s | 0.2 s |
| **With Rust,** the new rules still in Python | 0.18 s | **0.24 s** | 0.33 s | 0.2 s |
| Estimated in the plan, without and with Rust | 0.34 s, 0.17 s | | 0.52 s, 0.24 s | |

Of this, today's social life is 0.18 s without Rust and 0.08 s with it. Thefts add about 0.02 to 0.03 s and aren't counted here.

## 1. What the rough version did

It ran after today's social step, in the same save, for ten years. Its rules were simple, but each did the real work: keyed draws, both sides' feelings, personality, who is within reach, and rows in the save.

| A year, 2,000 people | Low | Middle | High | The plan's guess |
|---|---|---|---|---|
| Two people look at where they stand | 2,650 | 4,730 | 8,050 | |
| Invitations in free moments | 630 | 1,050 | 1,670 | |
| Gatherings | 50 | 90 | 140 | 150 |
| Something heard or noticed | 1,070 | 1,890 | 3,150 | |
| Private matters told | 260 | 460 | 790 | 400 |
| Hurts, and how they are answered | 140 | 260 | 450 | 100 |
| New couples, separations | 6, 11 | 10, 17 | 15, 27 | 23, 12 |

- **About 3,300 to 4,200 friendships and couples** existed after ten years. The plan guessed 3,000 friendships.
- **The numbers of things that happen are not proposals.** They only had to be about as many as in the plan. Couples formed too rarely and separated too often, which hardly matters for the time.
- **Saves** grow by about 0.5 to 0.7 MB a year in all at 2,000 people.

## 2. How it was measured

Worlds 21 and 22, three runs of each case in turn, the middle one counted. Mains power. The M1 reference was 12.62 s before and 12.12 s after, inside its window of 11.07 to 13.53 s, so the timings count. Thefts were timed apart, in world 21 only.

**What it can't say:**

- **The real rules will be finer,** with more exceptions and privacy. They may cost more. Real code is also made faster than a rough version.
- **Dated households, lines and pages** weren't part of it.
- **100,000 people were not measured.** The plan's estimate of 11 to 14 s stands untested.
- **With the new rules in Rust too** it might be about 0.16 to 0.18 s at the middle guess. That is an estimate from what moving two rules saved before.

## 3. What it means for playing

Ten simulated years at 2,000 people take about 4.7 s today without Rust, and about 6.7 s with the new rules. With Rust it is 2.4 s today, and about 4 s then.

## 4. The decision: A (CONFIRMED, Jay, 2027-01-02)

The 0.2 s for what already exists stays. No rule moves to Rust without his approval. If the real rules miss the limit, he is shown, and no content is cut.

| | Choice | What follows |
|---|---|---|
| **A (suggested)** | **Friends, partners and secrets get a limit of their own:** 0.25 s a year without Rust and 0.15 s with it, beside the 0.2 s for what exists | It fits at the middle guess without Rust. With Rust it is on the edge, so one or two rules may have to move, each with Jay's approval |
| **B** | The limit of 0.2 s stays for everything | It only works with Rust and with several rules moved. Without Rust it fails |
| **C** | Less happens | Against his decision that content isn't cut to fit |

**Before step 3:** thefts are not made faster. They are switched off in new worlds until Jay brings them back (CONFIRMED, 2027-01-02, in place of the decision of the day before). Schoolmates from Fairmont are put right in new worlds.
