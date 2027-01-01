# Real residents in the library

2026-12-30. Asked for by Jay the same day. **Step 1, the still picture, was authorized and built that day and awaits Jay's review. Step 2, walking and talking, and step 3, joining it to the game, were authorized and built the same day. Jay has played it (told on 2026-12-31). OPEN: his verdict, which he has not given yet.** What is not marked CONFIRMED is PROPOSED. Counts come from a copy of one saved world (Millbrook, January 1, 2033: 942 adults).

## In short

- A few adults from a saved world walk into the Millbrook Library, do something there and leave. The player can walk up to them, see who they are and, if there is something to ask, ask it.
- **They look like the player, not like stickers (CONFIRMED, Jay, 2026-12-30).** What that means is in [section 1](#1-not-stickers).
- **The screen is Phaser (CONFIRMED, Jay, 2026-12-30).** The library runs on it. Phaser draws and plays; the engine decides.
- It is built in three steps: a still picture, walking and talking, and joining it to the game. Each needs Jay's go-ahead.
- **Heads (CONFIRMED, Jay, 2026-12-30):** the first set, with waves, bob, high pony and hair colors from the second ([section 2](#2-what-they-look-like)).
- It only reads the world. No visit is ever saved or true in the simulation. Only questions are kept, in the player's own file, as everywhere in the game.

**What it can show:** whether the simulated town feels alive when you walk through it. **What it cannot show:** whether there is enough to do. Only about one adult in five has something to be asked at any time.

## 1. Not stickers

| Rule | How it is checked |
|---|---|
| The same figure as the player: same body, same walk, same size, same pixel size | One drawing routine for everybody, the player included |
| The same light: no bright edge, no glow, no frame around anyone | Compared side by side in the still picture |
| Everybody has the same shadow under their feet | One routine |
| Furniture hides them exactly as it hides the player, and people nearer the viewer are in front | Tested at every open place, also with two people behind the same thing |
| Nobody glides: feet keep pace with the floor, and people turn before they walk | Tested as for the player |
| Nobody stands without a reason, faces a wall or stops in a doorway | Every place to stop has a direction to face |
| No name tags over heads. A name appears only beside the person the player can talk to | Looked at |
| Nobody has the player's head by accident | See below |

**Tried in a rough still picture (2026-12-30):** the player's sheet can be recolored cleanly. Skin, hair, top, trousers and shoes have separate colors, and recolored people fit the painting. **The weak point is the head:** everybody had the player's hair and face, so they looked like the player in other clothes.

## 2. What they look like

Residents already have a look, which their portrait shows ([N-014](../../npc-system.md#portraits)). The figure in the library must agree with it.

| Part | From | In this trial |
|---|---|---|
| Skin, hair color, gray hair, color of the top | The portrait | Yes, by code |
| Hairstyle | The portrait | Yes, all 15 |
| Body and height | One plain body for now (CONFIRMED) | The same for everybody |
| Beard | The portrait | Five kinds are drawn, the portraits have 12. About 24% of adults have one. A chin strap is drawn as stubble, and a beard goes gray below the mouth when the hair is gray at the temples, as on the portrait (CONFIRMED, Jay, 2026-12-31) |
| Kind of top, face shape | The portrait | Not yet: everybody wears the open jacket |
| Trousers and shoes | Not in the portrait | A few plain colors, drawn by lot |

**Two sets of heads exist.** The five heads this plan first asked for are no longer needed.

| | [First set](../../design/animations/README.md#hair-and-skin) | [Second set](../../design/characters/walking-heads-v1.0/README.md) |
|---|---|---|
| Made from | Jay's pictures of hairstyles and skin tones | The residents' portraits, by code |
| Skin | 18 tones, warmer | 18 tones, in the portraits' own colors |
| Beards | Five kinds | None |
| Hair colors | One | Seven, gray and white included |
| Waves | Short | Long, as on the portraits |
| High puff | Low, to fit the cell | Tall; its cells have more room above |

**Chosen (CONFIRMED, Jay, 2026-12-30):** the first set, with waves, bob, high pony and hair colors from the second. The high puff is the first set's.

**What the still picture showed**, and why the choice was changed:

- **High puff:** the portrait's is wide and low. The first set is closer to it than the second.
- **Bob and high pony:** the second set is closer. The first set's bob is wavy where the portrait's is straight, and its ponytail hangs on the other side.
- **Beards:** the portraits' 12 kinds are drawn with the nearest of the four that exist.
- **Skin:** the first set is a little more orange than the portraits.

## 3. Who visits, and what they do

- **Who:** adults who live in Millbrook, up to four at a time. Drawn by lot from the world's seed, the date and the person. It never reads work, money, feelings, traits, or whether there is something to ask.
- **What they do:** come in at the door, do one or two things, and leave. Then somebody else may come.

| Reason | Where |
|---|---|
| Look for a book | The bookcases along the walls and in front |
| Look at the exhibition | The display wall |
| Look at the old photos | The photo table |
| Bring a book back | The returns cart |

- **They stay out of the way:** they walk around the player and each other. If the way is blocked they wait, then choose another. The door is never blocked.
- **The four painted people are gone (CONFIRMED, Jay, 2026-12-30).** What they covered is filled from the painting itself (`src/origin/web/assets/library/empty.toml`); Jay's picture is unchanged. The desk is empty, so nobody asks anything there. It needs real librarians (CONFIRMED, Jay, 2026-12-31), which the [jobs plan](2026-12-31-finish-jobs.md) brings.
- **With "reduced motion"** people stand at their places and do not walk.

**Never a fact.** The simulation has no buildings, positions or schedules ([W-001](../../worldbuilding.md#w-001--core-vision-confirmed)), so the screen makes the visits up. A visit is never saved, never shown on a page and never a clue. Real places and times have to exist before anybody's whereabouts can matter in a crime.

## 4. Walking up to somebody

1. Beside a resident, their name and "[E] Talk" appear. Clicking them does the same.
2. They stop and turn to the player.
3. A panel shows their large portrait, name, age and work or school, exactly as on their page.
4. Under that is always the newest item from their public page, with its date and in the page's own words (CONFIRMED, Jay, 2026-12-31).
5. If they were part of a public argument or apology that can still be asked about, the questions are there, under the [rules for asking](2026-12-28-asking-people.md), including six a year.
6. If not, the panel says so. The line, accepted by Jay on 2026-12-30: "There is nothing to ask them about right now."
7. Esc closes it, and they go on with what they were doing.

Nobody speaks unprompted. More lines would be needed for that, and Jay approves every line.

## 5. How it is built

- **In the game** (`src/origin/web/library.py`): "Millbrook Library" in the menu, for the world that Continue opens, and on a world's page. "Back to the world" leads back to where time is advanced.
- **It uses the real save.** Looking changes nothing. A question is asked under the ordinary rules and kept in the same file as those asked on a person's page, so both show it and both count toward the six a year.
- **It shows the present only:** a past date has no library. Nor has a world without a town called Millbrook, as some older ones.
- **Scripts run on this page only,** and only the game's own. Every other page still allows none.
- **By itself, on a copy:** `py -3.14 tools/library_phaser.py --world NAME`. Without `--world` nobody is there.
- **It reads only what a player's page may show,** through the existing read-only views. The page gets public numbers, never internal ones. Who comes is drawn from the seed and the internal number, as a portrait is; the second privacy check should look at both.
- **The painted date and time are covered:** they would contradict the world's date, and the simulation has no time of day. The world's date is shown instead.

**Checks:** the rules in section 1; everybody reaches every stop and nobody is stuck in ten minutes, wherever the player stands; each figure agrees with its portrait; the save is unchanged except for questions asked; four residents cost no visible slowness.

## 6. The steps

| Step | What Jay sees | Needs |
|---|---|---|
| **1. A still picture** | Four real residents and the player in the library, and the residents beside their portraits | Built (2026-12-30): `py -3.14 tools/library_residents.py SAVE <empty folder>` |
| **2. Walking and talking** | The library with visitors | Built (2026-12-30) and played |
| **3. In the game** | The library from the menu, other people after time has passed, and questions that are kept | Built (2026-12-30): `py -3.14 -m origin.web`. Played; his verdict is OPEN |

After it, in this order (CONFIRMED, Jay, 2026-12-31): step 1 of [daily places and times](2026-12-30-daily-places-and-times.md), J1, J2a and J2a.1 of the [jobs plan](2026-12-31-finish-jobs.md), theft in the living world (J2a.2), then J2b and J3. Step 2 of that plan stays after theft. Each needs its own go-ahead.

## 7. Questions for Jay

| # | Question | Suggested |
|---|---|---|
| 1 | Which set of heads? | Answered (CONFIRMED): **the first,** with waves, bob, high pony and hair colors from the second |
| 2 | May the screen make visits up, for this trial only? | **Yes,** never as a fact or a clue |
| 3 | ~~May only people whose hairstyle is drawn visit?~~ | Not needed any more: all 15 are drawn |
| 4 | Everybody in the open jacket for now? | **Yes, for step 1.** Then decide from the picture |
| 5 | Real places and times before theft? | Answered (CONFIRMED, 2026-12-31): the rule (step 1) before theft, the library (step 2) after it |
