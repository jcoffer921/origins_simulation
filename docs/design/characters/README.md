# Character and animation references

Concept art for how people in Origin might look and move. It gives design discussions something concrete to compare.

**Status: provisional.** These are references for review, not production assets or a specification. Nothing in the engine or the browser observer uses them, and their presence here does not authorize implementation. The canonical rules for appearance, inheritance and aging are in [N-014](../../npc-system.md); if this folder disagrees with a domain doc, the domain doc wins.

**The artwork is not in version control.** Only this README is. If the folders below are missing, their links will not work until you [restore the packages](#restoring-the-packages).

## Contents

| Folder | What it holds | Start with |
|---|---|---|
| [references-v2.0](references-v2.0/Origin-Character-References-v2.0/) | 17 concept sheets: 10 of characters, 7 of clothing (84 outfits) | [Millbrook lineup](references-v2.0/Origin-Character-References-v2.0/Characters/01-Millbrook-Lineup.png), or open `Start-Here.html` locally for the gallery |
| [maya-walk-v1.0](maya-walk-v1.0/) | One adult, Maya, in four directions with a walk cycle | [Pose guide](maya-walk-v1.0/Maya-Pose-Guide.png) and [video](maya-walk-v1.0/Origin-Maya-Walk.mp4) |

Each pack has its own notes: [character design notes](references-v2.0/Origin-Character-References-v2.0/Continue-Here.md) and [walk study notes](maya-walk-v1.0/Readme.md). The walk study is the follow-up that the character notes propose as the next step.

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
- Mood may influence walking speed and expressions, but neither confirms what a person privately feels. The rule, including a proposed extension to other visible behavior, is in [N-012](../../npc-system.md#outward-behavior-and-private-feelings).

**Confirmed in the pack notes**

The notes list these as the owner's choices. They have not been added to a domain doc.

- The Millbrook lineup sets the style: chunky silhouettes, simple faces, two dark eyes and readable clothing.
- All seven builds appear on both masculine and feminine frames: slim, straight, broad, muscular, stocky, wide hips and full.
- Wardrobe expansion is paused while the current concepts are evaluated.
- A separate accessory collection is deferred until further testing. Some outfits already show accessories.
- Weather and seasonal clothing is held for a possible later update.

**Approach taken in the art, still open to change**

- Skin tone, hairstyle, build and height vary independently. This suits N-014's call for reusable, composable 2D assets.
- The study draws the walk as four poses per direction plus an idle pose. The left and right views are mirror images.

## Walk study at a glance

| Property | Value in this study |
|---|---|
| Frame | 32 × 48 pixels, transparent, no baked-in shadow |
| Atlas | 160 × 192 pixels, no padding between cells |
| Rows | Front, back, left, right |
| Columns | Idle, contact A, pass A, contact B, pass B |
| Ground anchor | (16, 46) from the top left of the frame |
| Speeds compared | 0.75×, 1× and 1.25× (3.75, 5 and 6.25 poses per second) |

`Walk-1` to `Walk-4` in the [Frames](maya-walk-v1.0/Frames/) folder are the four walking columns in order. View the sprites with nearest-neighbor scaling. The three speeds are proposed examples; no mood is assigned to any of them.

## Still open

- **Sprite and portrait size.** Open until graphical testing. 32 × 48 is the study's size, not a decision. The character notes list 16 × 24 for world sprites and 64 × 64 for portraits as earlier candidates.
- **Headroom.** Maya's tall hair comes within one pixel of the top of the frame while she walks. Also open until graphical testing. Include a tall resident with a high-volume hairstyle, such as the high puff or afro on sheet 03: that combination exposes headroom problems better than testing Andre alone.
- **Readability at map size.** Some builds, stubble styles and expressions may look the same when small.
- **Colors and clothing layers.** Final values and how garments stack are undecided.
- **Which garments to merge.** The character notes list candidate pairs. All 84 outfits stay until they have been compared at the chosen size.
- **Speed multipliers.** The exact values, and how mood, personality, urgency, circumstances and habits combine, are proposed until graphical testing.
- **Fit on other bodies.** The universal cycle has been drawn on one adult only. Children, other builds and other clothing are untested.

## What not to infer

- The named residents are art samples, not simulated people. The sheets do not set anyone's occupation, preferences, relationships, future appearance or survival.
- The ages on sheet 07 are not life-stage thresholds; N-014 sets none. The printed heights are examples too.
- Workwear sheets do not define the profession list. That is in the [NPC catalogs](../../npc-catalogs.md).
- Appearance never indicates morality, competence or destiny (N-014).

## Restoring the packages

The original zips are in the owner's `Downloads` folder on the development computer. They are not in the repository, so another clone needs copies from the owner.

| Package | Extract into | SHA-256 |
|---|---|---|
| `Origin-Character-References-v2.0.zip` (20.6 MB) | `references-v2.0/` | `6a205643051ca36971d36e2656133d04c3948c679fb7cb587ebd991e3d262e18` |
| `Origin-Maya-Walk-v1.0.zip` (1.6 MB) | `maya-walk-v1.0/` | `2303a4c49fb0fe60deb6c61b29215e5aa3fac57f4d3d7e46ebe76714ffc08c87` |

In PowerShell, from the repository root. Change `$packages` if the zips have moved:

```powershell
$packages = "$HOME\Downloads"
$art = 'docs\design\characters'
Get-FileHash "$packages\Origin-Character-References-v2.0.zip", "$packages\Origin-Maya-Walk-v1.0.zip"   # compare with the table
Expand-Archive "$packages\Origin-Character-References-v2.0.zip" "$art\references-v2.0"
Expand-Archive "$packages\Origin-Maya-Walk-v1.0.zip" "$art\maya-walk-v1.0"
```

The character zip contains its own top folder, which is why that path has two levels. `Expand-Archive` stops with an error rather than overwriting files that are already there.

## Updating this folder

Add a revised pack as a new versioned folder rather than overwriting an old one. Add that folder to `.gitignore`, keep its original zip, and update this page. When the owner settles an open point, record the rule in its domain doc and link to it from here.
