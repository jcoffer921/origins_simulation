# One rule for sharing a person's initiative

2026-12-27. **The order is CONFIRMED by the owner (2026-12-27): work, then their own direction, then other people. So are two earlier decisions: turning to others starts at age 6, and takes three quarters of free moments, as a game value. The details below are PROPOSED. Orders 1 and 3 are built for M3 part 1, step 3.** The owner asked for one rule that covers work, step B and other people, to be settled before M3 part 1.

## The rule

A person's own initiative comes about twice a year, more often from 16 to 29 and less often from 75. **Each moment is used for one thing at most.** The person goes through these in order and stops at the first that applies:

| Order | What | When it applies | Status |
|---|---|---|---|
| **1. Work** | Look for a better job, start or stop looking, think again about an accepted job, or give a job up | Today's rates and today's draw, unchanged. From 16 | Built |
| **2. Their own direction** | Think over an aspiration that is due for it. Later, form a new one or return to training | Only if something is due (below) | Step B |
| **3. Other people** | Turn to someone: help, invite, apologize. From M3 part 4, sometimes an old hurt instead | Three quarters of the moments still free (CONFIRMED, game value). From 6 (CONFIRMED) | M3 |
| **Nothing** | The moment passes | Everything else | Built |

- **A moment is never saved up, passed on or repeated.** If nobody is within reach, it passes.
- **Looking for work uses the moment** even if the person applies for nothing.
- **The timer is not made faster.** Social life uses moments that lead nowhere today.

## Why work comes first

Work keeps its own draw, and nothing after it can change that draw. So:

- job searches do not fall when social life arrives;
- with the social parts switched off, the world is exactly the M2 world, and the speed check times M2 alone;
- with them on, jobs still come out the same, until a later part lets relationships weigh in work.

**The cost:** someone who has just left work spends half to three quarters of their moments on work until they start looking, so they turn to others less. That is a side effect, not a claim about people. The reports should show it by work situation.

**Rejected:**

| Other way | Why not |
|---|---|
| A separate timer for social life | It would make people act more often in all, and add its full cost |
| One draw that weighs everything together | Any social change would then change who looks for work, and M2 could not be timed alone |

## Step B: what "due" means

[M2B aspirations](2026-12-25-m2b-aspirations.md) already says when an aspiration is reconsidered: after 3 setbacks, after 5 years without progress, or on wanting a sixth.

- **When that happens, the matter is due.** The person thinks it over at their next free moment. No new rate is needed.
- If work takes that moment, it stays due until the next.
- One matter for each moment, the longest waiting first.
- **An experience still changes a person at once** and uses no moment. A lost job can change a belief the same day.
- **Still OPEN, for step B's own plan:** how often someone forms a new aspiration unprompted, and how adults return to training.
- **CONFIRMED, 2026-12-27:** an adult who dropped out may later finish high school and then go to college.

## What does not use a moment

- Answering someone else: a request, an invitation, an argument.
- Fixed dates: looking every 28 days, birthdays, school, the start and end of a job.
- Chance events.

So someone whose moments all go to work still has a social life through others.

## Where the moments go today

Three ordinary worlds of 2,000 people, ten years each (seeds 11 to 13), counting people from 16:

| In ten years | Three worlds, average | For each person |
|---|---|---|
| Moments of initiative | 34,500 | about 19 |
| Used for work | 5,600 (16%) | about 3 |
| **Free** | **28,900 (84%)** | **about 16** |

**This agrees with a guess in the M3 design.** Section 9 expects 10 moments in ten years that turn to someone, in a range of 6 to 16. Three quarters of 16 is 12, for people from 16. Children from 6 add moments that the design and its cost estimate did not count. I have not changed those figures, because the cost measurement will replace them.

## For the engine

- **Separate draws.** Each step has its own, keyed to the person and the number of the moment. Step 3 must not reuse the work draw, because what is left of it after step 1 is no longer even.
- **Order of building.** M3 parts 1 and 2 come before step B, so step 2 is empty at first. When step B arrives it takes some moments from step 3, and the reports of parts 1 and 2 are run again.
- **The shortcut that skips moments leading nowhere** may skip one only if all three steps do nothing. Only about a quarter of the free moments could then be skipped. The cost measurement must include this.
- **The switch** for the social parts is saved with the world when it is made. Off means step 3 is skipped with no draw.
- Nothing here reads bookmarks, the page being viewed or how quiet a life has been ([SIM-011](../../simulation.md)).

## Tests

| Test | Result |
|---|---|
| One world with the social parts off, beside the same world before M3 | Identical |
| Social parts on and off, in parts 1 and 2 | The same job searches, applications, hirings and departures |
| A moment used for work | No other step happens in it |
| Someone under 16, then under 6 | No work step. Then no step 3 either |
| Something due, but work takes the moment | It is handled at the next free one, once |
| Someone with nobody in reach | The moment passes. Nothing is made up later |
| Skipping, stepping, stopping and resuming | One world, in both versions |

## Answered

**The order is right:** work, then their own direction, then other people (CONFIRMED, 2026-12-27). The share in step 3 is recorded in the [list of rates](2026-12-27-liveliness-rates.md).
