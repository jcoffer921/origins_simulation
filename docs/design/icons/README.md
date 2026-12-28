# Icons

**What belongs here:** small signs that stand beside a public event. Buttons and panels go in [ui](../ui/README.md).

**Naming:** the event's kind as the code spells it, with hyphens: `job-loss.webp`.

**Size:** not decided. Test at 16 and 32 pixels square (PROPOSED). Use a transparent background and lossless WebP. An icon must be readable on both the light and the dark page.

## What exists

Nothing.

## Needed

The 25 kinds a player can be shown: the 24 in `RULES` in `src/origin/knowledge/player.py`, and `new_post`, which that page makes from a hiring. "Happens now" is from three test worlds run for ten years. Start with the 12 marked "yes".

| Kind | Words on the page | Happens now | Status |
|---|---|---|---|
| `hiring` | Hired | yes | not made |
| `new_post` | Moved to (a new post) | yes | not made |
| `left_job` | Left job | yes | not made |
| `job_loss` | Lost a job | yes | not made |
| `retirement` | Retired | yes | not made |
| `school_start` | Started school | yes | not made |
| `school_finish` | Finished school | yes | not made |
| `training_start` | Started training | yes | not made |
| `training_finish` | Completed training | yes | not made |
| `training_leave` | Left training | yes | not made |
| `closure` | Workplace announced that it will close | yes | not made |
| `workplace_opened` | New workplace | yes | not made |
| `birth` | Born | only before 2026 | not made |
| `partnership` | Became partners | only before 2026 | not made |
| `adoption` | Adopted | only before 2026 | not made |
| `school_leave` | Left school early | not seen | not made |
| `grade` | Rose in grade | not seen | not made |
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
