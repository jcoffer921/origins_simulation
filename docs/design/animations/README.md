# Animations

**What belongs here:** anything that moves, with its frames, atlas and timing. Still pictures of people go in [characters](../characters/README.md).

**Naming:** one folder for each study, with a version: `maya-walk-v1.0`. New files inside use lowercase names with hyphens. The Maya files keep the names they came with.

**Size:** the walk study uses 32 × 48 pixels a frame. That is not a decision. Save new frames as lossless WebP with a transparent background. New video stays out of the repository.

## What exists

| Folder | What it holds | Start with |
|---|---|---|
| [maya-walk-v1.0](maya-walk-v1.0/) | One adult, Maya, in four directions with a walk cycle | [Pose guide](maya-walk-v1.0/Maya-Pose-Guide.png), [video](maya-walk-v1.0/Origin-Maya-Walk.mp4) and [notes](maya-walk-v1.0/Readme.md) |
| [taller-walk-v1.0](taller-walk-v1.0/) | One adult in the [taller style](../characters/taller-style/README.md), with separate head and body layers | [Animated preview](taller-walk-v1.0/preview.webp) and [transparent sheet](taller-walk-v1.0/walk.webp) |
| [taller-heads-v1.0](taller-heads-v1.0/) | Three sets of heads for the taller walk | [Labeled sheet](taller-heads-v1.0/preview.webp) and [placement](#heads-for-the-taller-walk) |
| [taller-hair-skin-v1.0](taller-hair-skin-v1.0/) | Interchangeable hair and skin for the taller walk | [Hairstyles](taller-hair-skin-v1.0/hair-preview.webp), [skin tones](taller-hair-skin-v1.0/skin-preview.webp) and [layers](#hair-and-skin) |

These studies are provisional. The [library trial](../../superpowers/specs/2026-12-30-pottery-more-game.md#4-the-visual-direction-a-painted-isometric-room) plays a copy of the taller walk with its original head. The rule for walking is in [N-014](../../npc-system.md#walking-animation).

## Hair and skin

For review. The two labeled sheets keep the order in Jay's pictures. Use the transparent sheets below with the [same 80 × 120 cells, directions and offsets as the earlier heads](#heads-for-the-taller-walk).

| Sheet | Contents |
|---|---|
| [Hair](taller-hair-skin-v1.0/hair.webp) | Complete heads in the original walk colors. Columns 01–15 follow the hairstyle numbers. |
| [Skin](taller-hair-skin-v1.0/skin.webp) | Complete heads with curls. Columns run W1–W6, N1–N6, C1–C6. |
| [Skin layer](taller-hair-skin-v1.0/skin-layer.webp) and [hair layer](taller-hair-skin-v1.0/hair-layer.webp) | Choose a tone, then draw any hairstyle over it in the same direction. Both layers use the same oval face. |
| [Skin colors](taller-hair-skin-v1.0/skin-colors.csv) | The header gives the original walking colors for the face, neck and hands. Replace each hex color with the value directly below it in the chosen preset row. |

The fifth swatch in each ramp is the median cheek RGB from a 13 × 9 patch in the supplied palette. The other seven colors shade the walking sprite. The older portrait palette stays unchanged. The [face shapes and facial hair](#heads-for-the-taller-walk) remain complete heads.

| Original | SHA-256 |
|---|---|
| `First Century Hairstyle Selection.png` | `90db9d3d7af65487c6169837f7cdeba3d2cbcdb3c936adeb296c8c95c8e004ef` |
| `Skin Tone Preset Palette.png` | `e2a31e736282bffb792b1f98f6259731dbb91fc87308df18548df97da7cbd880` |

## Heads for the taller walk

For review. Each transparent 400 × 360 WebP holds five complete heads in 80 × 120 cells. Choose one cell from one sheet. The three sheets each vary one feature and do not stack. The first set covers the five additional hairstyles in the [library proposal](../../superpowers/specs/2026-12-30-library-residents.md#2-what-they-look-like).

| Sheet | Columns from left to right |
|---|---|
| [Hairstyles](taller-heads-v1.0/heads.webp) | Side part, buzz cut, waves, locs, high puff |
| [Face shapes](taller-heads-v1.0/face-shapes.webp) | Oval, round, square, heart, long |
| [Facial hair](taller-heads-v1.0/facial-hair.webp) | Clean shave, stubble, mustache, goatee with mustache, full beard |

Rows show front, back and left. Mirror the entire left cell for right. Align the cell with the top left of the [body](taller-walk-v1.0/body.webp) and move it vertically by **0, +1, −1, +1, −1** pixels across the five walk columns. Positive is down. The high puff reaches the top row on a passing step. Use the same skin and hair colors as the original head.

The face and beard reference is [Jay's sheet 07](../characters/taller-style/README.md#the-sheets). The additional turnaround reference is `head-turnaround.png` (SHA-256 `9d32bcbba73eeba42e049f2ed95f1452b2a325ab5059431951c89c1ffe7c47b3`). The sprite sheets use the original walk's pixel grid.

## Taller walk

For review, requested on 2026-12-30. The [sheet](taller-walk-v1.0/walk.webp) uses the Everyday outfit. Each of the 20 cells is 80 × 120 pixels with the ground anchor at (40, 116), just below the sole. The rows and columns follow Maya's layout below. Use column 1 at rest and loop columns 2 through 5 to walk. The [preview](taller-walk-v1.0/preview.webp) plays five poses per second. Only the preview has shadows.

Draw [the head](taller-walk-v1.0/head.webp) over [the body](taller-walk-v1.0/body.webp) using the same cell in both sheets. The head layer includes the hair and the rise and fall of each step. The left profile mirrors the right. All three sheets are lossless WebP, 400 × 480, without padding.

The pixel art was drawn on a fixed grid. The generated costume reference was `exec-fe2974d0-020b-4196-80de-205bfbb41d15.png` (SHA-256 `9a1db8ed680927a57e9ffbcb1ba3f6a7349ff366f879ed0ce0ccb49d19987187`). No project art was uploaded.

## Maya walk study at a glance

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

- **Speed multipliers.** The exact values, and how mood, personality, urgency, circumstances and habits combine, are proposed until graphical testing.
- **Fit on other bodies.** Both studies show adults. The taller walk still needs testing on different builds, ages and outfits.

## Needed next

| Piece | Status |
|---|---|
| The shared walk as confirmed on 2026-12-29: one plain body in the style and size of the pottery room, front, back and side ([N-014](../../npc-system.md#walking-animation)) | not made, not authorized to build |
| The four people of the pottery at their tasks, three small pictures each, only if a trial without new art is not good enough ([plan](../../superpowers/specs/2026-12-28-theft-living-world.md#residents-who-act-on-their-own)) | not made, not authorized to build |
| The same walk on a second adult with a different build | not made |
| The same walk on a child and on an older person | not made |

## Original package

| Package | Extracted into | SHA-256 of the zip |
|---|---|---|
| `Origin-Maya-Walk-v1.0.zip` | `maya-walk-v1.0/` | `2303a4c49fb0fe60deb6c61b29215e5aa3fac57f4d3d7e46ebe76714ffc08c87` |

The extracted files are in version control. The zip is not.
