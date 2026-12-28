# Icons

**What belongs here:** small signs that stand beside a public event. Buttons and panels go in [ui](../ui/README.md).

**Naming:** the event's kind as the code spells it, with hyphens: `job-loss.webp`.

**Size:** not decided. Test at 16 and 32 pixels square (PROPOSED). Use a transparent background and lossless WebP. An icon must be readable on both the light and the dark page.

## What exists

Nothing.

## Needed

The 27 kinds a player can be shown: the 25 in `RULES` in `src/origin/knowledge/player.py`, and `new_post` and `step_down`, which that page makes from a hiring. "Happens now" is from three test worlds run for ten years. Start with the 16 marked "yes".

| Kind | Words on the page | Happens now | Status |
|---|---|---|---|
| `hiring` | Hired | yes | not made |
| `new_post` | Moved to (a new post) | yes | not made |
| `step_down` | Stepped down to (a lower post) | yes | not made |
| `left_job` | Left job | yes | not made |
| `job_loss` | Lost a job | yes | not made |
| `retirement` | Retired | yes | not made |
| `school_start` | Started school | yes | not made |
| `high_school_start` | Started high school | yes | not made |
| `school_finish` | Graduated high school | yes | not made |
| `training_start` | Started college, trade school or a training program | yes | not made |
| `training_finish` | Graduated from college, or finished the others | yes | not made |
| `training_leave` | Dropped out of any of them | yes | not made |
| `school_leave` | Dropped out of high school | yes | not made |
| `grade` | Promoted | yes | not made |
| `closure` | Workplace announced that it will close | yes | not made |
| `workplace_opened` | New workplace | yes | not made |
| `birth` | Born | only before 2026 | not made |
| `partnership` | Became partners | only before 2026 | not made |
| `adoption` | Adopted | only before 2026 | not made |
| `partnership_end` | Partnership ended | not seen | not made |
| `death` | Died | not seen | not made |
| `move` | Moved | not seen | not made |
| `migration` | Moved away | not seen | not made |
| `illness` | Illness | not seen | not made |
| `injury` | Injury | not seen | not made |
| `carer_change` | Change of carer | not seen | not made |
| `restoration` | Restored to life | not seen | not made |

## An icon must not give anything away

- One icon for each kind, always the same. It says no more than the words beside it.
- Never draw a cause. A lost job looks the same whatever the reason, and an illness never shows which one.
- Never make an icon for a kind that is not in this table. Hidden events stay hidden.
- Keep the words. An icon never replaces them.
