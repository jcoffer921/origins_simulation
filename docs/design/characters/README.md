# Character references

Concept art for how people in the game might look. It gives design discussions something concrete to compare.

**Status: provisional.** These are references for review, not production assets or a specification. The game loads none of them; the portrait parts were traced from them. Their presence here does not authorize implementation. The canonical rules for appearance, inheritance and aging are in [N-014](../../npc-system.md); if this folder disagrees with a domain doc, the domain doc wins.

**What belongs here:** faces, builds, hair, clothing and portraits. Movement goes in [animations](../animations/README.md). Naming, format and originals follow the [design folder rules](../README.md#rules-for-every-folder). The owner pushed these first designs deliberately and they stay as they are.

## Contents

The older sheets stay, and the residents' portraits keep following them.

| Folder | What it holds | Start with |
|---|---|---|
| [references-v2.0](references-v2.0/Origin-Character-References-v2.0/) | 17 concept sheets: 10 of characters, 7 of clothing (84 outfits) | [Millbrook lineup](references-v2.0/Origin-Character-References-v2.0/Characters/01-Millbrook-Lineup.png), or open `Start-Here.html` locally for the gallery |
| [taller-style](taller-style/README.md) | Seven sheets in a taller, more detailed style (2026-12-30), for the player and new walking figures. Being tested | [Builds](taller-style/builds.webp) |
| [walking-heads-v1.0](walking-heads-v1.0/README.md) | Heads, hair, skin tones and hair colors for the taller walk, drawn by code (2026-12-30). A second version, for review | [Overview](walking-heads-v1.0/overview.webp) |

The pack has its own [design notes](references-v2.0/Origin-Character-References-v2.0/Continue-Here.md). The [walk study](../animations/README.md) is the follow-up that they propose as the next step.

### Portraits for the third handwritten case

The waist-up paintings appear in the theory panel in "The Heron Vase" (`tools/heron_case.py`), an example outside the game. Conversations use the game's [generated portraits](../../npc-system.md#portraits).

| File | Shows | Status |
|---|---|---|
| [imani.webp](millbrook-pottery/imani.webp) | Imani Brooks | Cut from [the conversation screen](../ui/pottery-conversation.webp), as Jay asked |
| [theo.webp](millbrook-pottery/theo.webp) | Theo Lindgren, red plaid shirt and apron | Stand-in |
| [nora.webp](millbrook-pottery/nora.webp) | Nora Castell, purple, dark bun | Stand-in |
| [edith.webp](millbrook-pottery/edith.webp) | Edith Marlow, gray bun, glasses, green shirt | Stand-in |

The stand-ins are the small painted figures from the room, enlarged, because their portraits have not arrived: not with the first order, and not with the second (2026-12-29). The real ones replace them under the same names.

### Character sheets

| Sheet | Shows |
|---|---|
| 01 | Ten Millbrook residents aged 3 to 76; the style reference |
| 02–03 | 18 skin tones (six depths each of warm, neutral and cool) and 15 hairstyles |
| 04–06 | Build and height. Use 05 for the cast's heights and 06 for the full list of seven builds; 04 shows only five |
| 07 | Maya and Andre at eight ages, from 6 months to 82 |
| 08–10 | Face shapes, eyes and brows; six expressions; 12 facial hair styles |

### Clothing sheets

| Sheet | Shows |
|---|---|
| 11–12 | Casual and streetwear, masculine and feminine |
| 13–14 | Workwear |
| 15 | Athletic wear |
| 16 | Formal wear |
| 17 | Sleepwear and loungewear |

Refer to an outfit by sheet and printed number, as in the [wardrobe index](references-v2.0/Origin-Character-References-v2.0/Wardrobe-Index.csv): `S17-07` is the crewneck on sheet 17. Sheets 14 and 16 are numbered 13 to 24, so `S14-13` is that sheet's first outfit. These IDs are for review only.

## Design decisions

**Confirmed prototype direction**

- Everyone shares one universal walking cycle, played at different movement speeds. The rule, including what is still proposed, is in [N-014](../../npc-system.md#walking-animation).
- Mood may influence walking speed and expressions, but neither confirms what a person privately feels. The rule, including its extension to other visible behavior, is in [N-012](../../npc-system.md#outward-behavior-and-private-feelings).

**Confirmed in the pack notes**

The notes list these as the owner's choices. They have not been added to a domain doc.

- The Millbrook lineup sets the style: chunky silhouettes, simple faces, two dark eyes and readable clothing.
- All seven builds appear on both masculine and feminine frames: slim, straight, broad, muscular, stocky, wide hips and full.
- Wardrobe expansion is paused while the current concepts are evaluated.
- A separate accessory collection is deferred until further testing. Some outfits already show accessories.
- Weather and seasonal clothing is held for a possible later update.
- Both stay on hold (Jay, 2026-12-30). The [taller-style sheets](taller-style/README.md) show some of each, and do not lift that.

**Approach taken in the art, still open to change**

- Skin tone, hairstyle, build and height vary independently. This suits N-014's call for reusable, composable 2D assets.
- The study draws the walk as four poses per direction plus an idle pose. The left and right views are mirror images.

## Portraits

**Approved by Jay on 2026-12-27, and on the pages.** The rule is in [N-014](../../npc-system.md#portraits).

- **Parts:** 18 skin tones, 15 hairstyles and a baby's, 4 face shapes, 4 eyes, 4 brows, 12 facial hair styles, 5 hair colors and gray, 4 tops in 8 colors and a baby's romper. All sit on one 64 × 64 grid.
- **How they were made:** `tools/portrait_parts.py` traces the hair of sheet 03 and the facial hair of sheet 10, and draws the rest to the proportions of sheets 07 and 08. It writes `src/origin/web/assets/portraits/parts.txt`, the only file the game reads.
- **The test picture:** `py -3.14 tools/portrait_sheet.py <empty folder>`.
- **Aging follows sheet 07:** baby, small child, child, teenager, adult, then gray at the temples and gray all over. A child's hairstyle can change at 13, as Maya's does.
- **Left out:** glasses and earrings, because accessories are deferred, and the seven builds.
- **Differs from the sheets:** thick and arched brows are slightly shorter, because over close-set eyes they met and looked stern.

## Three adult ages

**Accepted for now (Jay, 2026-12-31); he may still change them.** [The picture](ages-v1.0/ages.webp) shows four people without beards at 25, 48 and 75 beside the face that every adult has now. Only the head changes (CONFIRMED, Jay, 2026-12-31), so every movement keeps one body for all ages. The pixels are in [faces.txt](ages-v1.0/faces.txt), on the head cell of the [taller walk](../animations/README.md#hair-and-skin), in front and from the left. The game does not load them.

| Age | What changes |
|---|---|
| 25 | Slightly smaller eyes, a longer nose and a firmer jaw than now |
| 48 | One line on the forehead, soft lines under the eyes and beside the mouth, a fuller face |
| 75 | Two lines on the forehead, more soft lines, gentler eyes and brows in the color of the hair |

**The second version.** Jay found the first one scary, more so with age (2026-12-31). So lines stay faint, eyes stay open, and nobody frowns.

Open: the ages at which each face begins, children, and one face shape for everybody.

## Still open

- **Sprite and portrait size.** Open until graphical testing. 32 × 48 is the study's size, not a decision. The character notes list 16 × 24 for world sprites and 64 × 64 for portraits as earlier candidates.
- **Headroom.** Maya's tall hair comes within one pixel of the top of the frame while she walks. Also open until graphical testing. Include a tall resident with a high-volume hairstyle, such as the high puff or afro on sheet 03: that combination exposes headroom problems better than testing Andre alone.
- **Readability at map size.** Some builds, stubble styles and expressions may look the same when small.
- **Colors and clothing layers.** Final values and how garments stack are undecided.
- **Which garments to merge.** The character notes list candidate pairs. All 84 outfits stay until they have been compared at the chosen size.
- **Movement.** Speeds and fit on other bodies are listed with the [walk study](../animations/README.md#still-open).

## What not to infer

- The named residents are art samples, not simulated people. The sheets do not set anyone's occupation, preferences, relationships, future appearance or survival.
- The ages on sheet 07 are not life-stage thresholds; N-014 sets none. The printed heights are examples too.
- Workwear sheets do not define the profession list. That is in the [NPC catalogs](../../npc-catalogs.md).
- Appearance never indicates morality, competence or destiny (N-014).

## Original packages

The extracted files in this folder are in version control, so a clone needs no extra steps. They came from this zip, which is not in the repository:

| Package | Extracted into | SHA-256 of the zip |
|---|---|---|
| `Origin-Character-References-v2.0.zip` | `references-v2.0/` | `6a205643051ca36971d36e2656133d04c3948c679fb7cb587ebd991e3d262e18` |

## Needed next

| Piece | Status |
|---|---|
| Portraits at 64 × 64, high puff and afro included | [approved](#portraits) |
| A tall resident with a high puff or afro at walking size, to test headroom | not made |
| Portraits of Theo, Nora and Edith in the style of Imani's, for the third handwritten case | not received |
| Head and hair for each person, three drawings each, to go on the shared walk ([N-014](../../npc-system.md#walking-animation)) | [15 hairstyles and 18 skin tones](../animations/README.md#hair-and-skin) plus [face shapes and facial hair](../animations/README.md#heads-for-the-taller-walk) ready for review |
| The seven builds side by side at map size | not made |

## Updating this folder

New art is added as WebP. Leave the committed PNG files as they are.

This page itself is still kept up to date. When the owner settles an open point, record the rule in its domain doc and link to it from here.
