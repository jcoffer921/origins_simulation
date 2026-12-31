# Making the pottery feel more like a game

2026-12-30. Asked for by Jay after his play test that day ([what he said](2026-12-28-theft-living-world.md#residents-who-act-on-their-own)). **Accepted by Jay that day (b4491fb). Later that day he paused parts 1 and 3, and approved part 2, which is built and awaits his play test.** He then chose another [visual direction](#4-the-visual-direction-a-painted-isometric-room) to test. What is not marked CONFIRMED is PROPOSED. It says nothing about who took the heron vase.

## In short

| Part | What changes | Smallest thing to play |
|---|---|---|
| **1. People who walk** | The four people become separate figures, like the player, and walk for a reason | The room without a mystery, with four people going about their work. **Paused** (Jay, 2026-12-30) |
| **2. A simpler theory** | A person and up to four notes. HOW and WHY go | The Heron Vase with the new theory panel. **Built (2026-12-30), awaits his play test** |
| **3. Better close-ups** | What is drawn over the close-ups becomes finer and matches the painting | Four of them, old and new side by side. **Paused** (Jay, 2026-12-30) |

Each part is built, played and judged alone, in this order, so that Jay can tell which one helped. Each needs its own authorization.

## What is decided

All CONFIRMED (Jay, 2026-12-30).

| # | Question | Answer |
|---|---|---|
| 1 | May walking first be tried in the room without a mystery? | **Yes** |
| 2 | May the four look like the player for now: chunkier than the painted room? | **Yes, for the trial** |
| 3 | What is a theory? | **One person and up to four notes,** not three as suggested: under today's rules some winning sets need four |
| 4 | Who makes the better close-ups? | **Code first,** four of them. New paintings only if those are not good enough |

**Part 1 was authorized in two stages, and is now paused:**

1. **A still picture first:** the four figures at their places in the empty room, beside the player, with the four short lines. Visible gaps where the painted people were are pointed out. Made, and good enough to test with (Jay, 2026-12-30). The gaps stay for the trial.
2. **Walking, only after he approves the picture and the lines.** Built as described below, with its checks, as a separate trial that does not change The Heron Vase. **Built (2026-12-30): `py -3.14 tools/pottery_walk.py`.** It is kept, and nothing more is built.

**The look can get better:** if walking is worth keeping, painted figures in the style of the room would replace these (PROPOSED). They need new art.

## 1. People who walk

**The problem.** The people are painted into the room, and only the player is a separate figure. That is why it still feels like a screenshot.

**Why not in The Heron Vase at once.** Several of its answers say that somebody has been in one place all evening. Somebody who then walks off contradicts them, and somebody who alone stays seated stands out. Both break the rule that movement never contradicts the case or hints at the answer. So walking is tried without a case first. If it is good, the next case is written for people who walk.

**What they look like.** The empty room, with four figures in the player's size and style. The second case already draws such people from the front, standing still. Code would add the side, the back and the steps, on the player's walk. They stand at their work instead of sitting. The shared body in the style of the room ([N-014](../../npc-system.md#walking-animation)) would replace them later, and needs new art.

**What they do.** Everybody has a place of work and three errands. An errand has a reason, a place, something to do there and a way back:

| Person | Place | Errands |
|---|---|---|
| Imani | The table | Rinse her hands at the sink. Fetch a tool from the front shelf. Look at how Nora is doing |
| Theo | The sink | Put a cup on the shelf. Check the kiln. Fetch a cup from the rack |
| Nora | Her wheel | Rinse her hands at the sink. Fetch clay from the front shelf. Put a pot on the rack |
| Edith | The packing table | Weigh a parcel. Fetch paper from the shelf. Bring a box to the main room |

- **An errand follows from the work:** hands are rinsed after shaping clay, and a cup goes on the shelf after it was washed. Nobody walks for the sake of walking.
- **How often:** everybody about every 30 seconds, and at most two people walk at once.
- **Things they carry** are small and drawn by code: a cup, a tool, a box.

**The three questions left open before:**

| Question | Answer |
|---|---|
| What moves people when the case clock stands still? | Time on the screen, as with the rain. It never moves the case clock |
| How do they avoid blocking the player? | They find their way around the player. Whoever is walking can be walked through; only somebody standing is in the way. Nobody stops in a doorway |
| How do they stay easy to reach? | Clicking somebody makes them stop and wait. They turn to the player, talk, and then finish the errand |

**Not in the trial:** a case, a clock, notes, or people talking to each other. A person says one short line when spoken to; the four lines need Jay's approval first.

**Checks:** everybody reaches every place; nobody gets stuck in ten minutes at any place where the player may stand; everybody does errands equally often; with "reduced motion" they stay at their work.

**What it can show:** whether the room feels like a game. It cannot show whether a case works with walking people.

## 2. A simpler theory

**Approved by Jay and built (2026-12-30): `py -3.14 tools/heron_case.py <empty folder>`. It awaits his play test.**

Before, a theory had WHO, HOW and WHY, with five places for notes. **New:** choose a person, then up to four notes that show it was them. Say it, hear one answer, then accuse or step back, as now.

- **Little changes underneath.** The game already looks at all notes together, whichever line they are on, and the best ending needs no WHY.
- **The endings stay.** The lines that mention WHY are rewritten or dropped, and Help and the half-hour notice change with them. The notice says only whether a person and any notes are chosen.
- **Recap, timeline and music** stay as they are. The recap shows the person and the notes.
- **Checked first:** every way to win with five notes also wins with four of them.
- **A wrong reason no longer costs the best ending.** There is no place left to give one.
- **Guessing** did not become easier: 3 of 5,000 random evenings are won, and it was 13.
- **Games already begun** still open. The first four notes from the old lines are kept, and finished games keep their ending and all their notes.

## 3. Better close-ups

**What is wrong now.** There are 31 close-ups. 11 are the painting itself, enlarged, and only a little soft. The other 20 have something drawn over them in large, flat squares: signs, papers, a camera, tools. They look like another game, writing is shown as plain bars, and some look the same when looked at again.

**What changes, by code:**

- **Finer:** squares half as wide and half as high, so four times as many.
- **In the light of the room:** dark outline, a light and a shaded side, a shadow underneath, and colors taken from the painting.
- **Real words** on signs, labels and papers, readable, taken only from what the text beside them already says.
- **A second look is closer,** not the same picture again.
- **In the room as well:** a small thing that can be examined but cannot be seen in the room is drawn there, small.

**What must stay true:** every close-up gets the same care, whether it matters or not; none shows more than its text; and the picture matches the text. Jay's reviewer checks all of them.

**First only four,** two papers and two objects, drawn by lot so that the choice hints at nothing. Jay sees old and new side by side. If they are good, the other 16 follow.

**If they are not good enough:** 20 paintings, 640 × 480 or larger, in the style of the room. Jay supplies them, as he did the pottery screens; the coding agent cuts them to size.

## 4. The visual direction: a painted isometric room

**CONFIRMED (Jay, 2026-12-30, after the library trial):** he prefers painted, fixed-angle isometric 2D, and the work moves to this view. What is built next in it is OPEN, and needs its own authorization. What it means for the "2D" rules: [W-001](../../worldbuilding.md#w-001--core-vision-confirmed).

**Authorized, one thing only:** the Millbrook Library as a room to walk around in, without a mystery and without talking. **Built (2026-12-30): `py -3.14 tools/library_room.py`. Accepted by Jay as a trial that day.** Nothing more of it is authorized.

- **A separate, throwaway tool,** marked EXAMPLE. It changes nothing in `src/`, in saved worlds or in The Heron Vase, and works offline.
- **The room is Jay's picture.** The painted player, the marker above, the label and the sign for a notebook that does not exist are covered by code. The other people stay painted and still.
- **The player is Jay's [taller walk](../../design/animations/README.md#taller-walk)** (2026-12-30), 1.5 times its size: as tall as the painted people. It replaced Maya's walk, which stood in until then. It awaits his play test. Like the old walk it has four directions, and none of them is the slant of this room.
- **Every large object has an outline on the floor.** It blocks her, and its slanted lower edge decides whether she is in front or behind.
- **What stands in front of her stays solid.** When the player is hidden from the waist up, a thin, light outline of the hidden parts shows where they are. Fading was tried first and dropped (Jay, 2026-12-30): no floor is painted behind things, so the player looked like a ghost in front of them.

**Not authorized:** the town scene, residents who walk, The Heron Vase in this view, combat, powers, or changes to the simulation.

**No handwritten mystery in the library (CONFIRMED, Jay, 2026-12-30).** The premise of a mystery is settled by the three handwritten cases. The next small one comes when unscripted mysteries and crime are tested.

**OPEN:** what people on screen do in the living world, see [W-001](../../worldbuilding.md#w-001--core-vision-confirmed).

**Replaced: the pottery in 3D.** Earlier that day a test in 3D was ordered. It was built (`tools/pottery_3d.py`, with three.js for that test only) and then stopped when Jay chose this direction. It is kept, not continued.

## Not in this plan

Changes to the scenery itself, the outline above three heads (it disappears if the people become separate figures), the [new cases](2026-12-30-pottery-new-cases.md), and theft in the living world. Whether walking in a case comes before or after theft is still open.
