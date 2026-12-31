# The taller style

Seven sheets Jay supplied on 2026-12-30. The [character creator screen](../../ui/character-creator.webp) belongs with them. **References only: the game loads none of them, and no character creator is authorized.**

- **What the style is for:** [N-014](../../../npc-system.md#the-player-and-walking-figures).
- **Who the player is:** [W-001](../../../worldbuilding.md#w-001--core-vision-confirmed).
- **The [older sheets](../README.md#contents)** stay, and the residents' portraits keep following them.

**Accepted by Jay as references (2026-12-30).** Accessories and weather clothing [stay on hold](../README.md#design-decisions): the sheets that show them do not lift that.

## The sheets

All are 1672 × 941, saved at WebP quality 90. The originals are not in the repository.

| File | Shows | Original | SHA-256 of the original |
|---|---|---|---|
| [builds.webp](builds.webp) | Seven builds on two frames | `Pixel-art body build lineup-1.png` | `fb8568a152c0c9119809e907dcaed9aaf2ab3233da837040416e2f809838f6ff` |
| [heights.webp](heights.webp) | Five heights on two frames | `Pixel-art height presets sheet-2.png` | `199cca1c1f1dc653c6ca1386b51550e870eed85f0abb629305f0503eb1d505e1` |
| [hairstyles.webp](hairstyles.webp) | Ten more hairstyles, numbered 16 to 25 | `Pixel art hairstyle preset sheet-4.png` | `5d2242ff8e0416ae7805c6a72e922061382639160f0528e98a0b3621d62312fc` |
| [faces-and-facial-hair.webp](faces-and-facial-hair.webp) | Five face shapes, five kinds of facial hair | `Pixel-art face shapes and facial hair-7.png` | `5d436153c75f55892b7414488cdd7a79561c2c336ee83cfc4c89bbb3ad1e7e94` |
| [outfits.webp](outfits.webp) | Ten outfits with footwear | `Pixel-art outfits and footwear lineup-3.png` | `a7638fd9c2f2e3a04e8a24e78a092cff98d8f3e2241b9df2a5ab3872bd555911` |
| [accessories.webp](accessories.webp) | Ten accessories | `Ten pixel-art accessory portraits-5.png` | `58d4d973dc4e26c135056270b4fd06c27ada8da54db66f83e52657738e969f49` |
| [ages.webp](ages.webp) | Two people at 3, 8, 16, 25, 48 and 75 | `Jay and Maya age progression-6.png` | `f4d921d5dda0d9b4f78c5f06f0d0fb01ce0694bf268969c606a42f507b9497d9` |

The numbers printed in the top right corners (04 to 10) are not the numbers of the older sheets. Name a new sheet by its file.

## Known problems in the art

| Problem | Where | What it means |
|---|---|---|
| The Active outfit resembles a real sports brand | Outfits, 03: the stripes and the chest mark | **It must be redrawn before use** |
| Both people have a cane at 75 | Ages | Canes must be optional, never automatic with age |
| Faces look up instead of ahead | Every sheet, and the creator screen | New art should look ahead, or where the person walks |
| A gold light runs along one edge of each figure | Every sheet, and the creator screen | Mirroring a figure puts the light on the wrong side. One side of the walk is mirrored, so walking art must have no bright edge light ([N-014](../../../npc-system.md#walking-animation)) |

## Differences from the approved sheets and the code

**OPEN: listed here, not resolved.** The approved sheets are 03, 06, 08 and 10 of the [older pack](../README.md#character-sheets). The code is `src/origin/knowledge/looks.py`, which chooses the residents' looks.

### Builds

| | Older sheet 06 | New sheet |
|---|---|---|
| Same name in both | Muscular, Stocky, Full | Muscular, Stocky, Full |
| Different names | Slim, Straight | Slender, Average |
| Only in one | Broad, Wide hips | Lean, Athletic |
| Frames | Masculine, Feminine | Not named on the sheet; A and B on the creator screen |

- Slim may be Slender, and Straight may be Average. Nobody has decided that.
- **In the code:** no build and no height.

### Hairstyles

- **The ten new ones:** taper, silk press, bald, goddess braids, curly fringe, faux locs, undercut, low bun, two-strand twists and pixie. None is on older sheet 03 or in the code.
- **The numbers 16 to 25** suggest that they are added to the older 15, which have no printed numbers.
- **Close pairs that could be confused:**

| New | Older, also in the code |
|---|---|
| Taper | Low fade |
| Two-strand twists | Twists |
| Faux locs | Locs |
| Goddess braids | Box braids |
| Curly fringe | Curls |

- **In the code,** each hairstyle has odds by hair texture, sex and whether someone is grown up. The new ones have none.
- **Bald** is not a choice in the code, at any age.

### Face shapes

- **In all three:** round, oval, square and long.
- **Heart** is only on the new sheet.
- The older faces look straight ahead and have simple dark eyes. The new ones are turned to the side, with whites in the eyes, a nose and a mouth. The new sheet has no choice of eyes or brows. The older sheet 08 and the code have four of each.

### Facial hair

- **Same name:** mustache, goatee and full beard. The new goatee has a mustache, while the older one is only on the chin.
- **Stubble** is one choice on the new sheet, and light or heavy on older sheet 10 and in the code.
- **Only on the older sheet and in the code:** handlebar, chin puff, circle beard, Van Dyke, chin strap, short boxed and long beard.
- **Clean shave** is a numbered choice on the new sheet. In the code it is simply no beard.
