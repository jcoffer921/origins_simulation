# Animations

**What belongs here:** anything that moves, with its frames, atlas and timing. Still pictures of people go in [characters](../characters/README.md).

**Naming:** one folder for each study, with a version: `maya-walk-v1.0`. New files inside use lowercase names with hyphens. The Maya files keep the names they came with.

**Size:** the walk study uses 32 × 48 pixels a frame. That is not a decision. Save new frames as lossless WebP with a transparent background. New video stays out of the repository.

## What exists

| Folder | What it holds | Start with |
|---|---|---|
| [maya-walk-v1.0](maya-walk-v1.0/) | One adult, Maya, in four directions with a walk cycle | [Pose guide](maya-walk-v1.0/Maya-Pose-Guide.png), [video](maya-walk-v1.0/Origin-Maya-Walk.mp4) and [notes](maya-walk-v1.0/Readme.md) |

Provisional: nothing in the game uses it. The rule for walking is in [N-014](../../npc-system.md#walking-animation): everyone shares one walking cycle, played at different speeds.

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

- **Speed multipliers.** The exact values, and how mood, personality, urgency, circumstances and habits combine, are proposed until graphical testing.
- **Fit on other bodies.** The universal cycle has been drawn on one adult only. Children, other builds and other clothing are untested.

## Needed next

| Piece | Status |
|---|---|
| The shared walk as confirmed on 2026-12-29: one plain body in the style and size of the pottery room, front, back and side ([N-014](../../npc-system.md#walking-animation)) | not made, not authorized to build |
| A walking sheet in the [taller style](../characters/taller-style/README.md), without a bright edge light | Jay makes it (2026-12-30). Do not draw a replacement or upload anything to an outside service for it |
| The four people of the pottery at their tasks, three small pictures each, only if a trial without new art is not good enough ([plan](../../superpowers/specs/2026-12-28-theft-living-world.md#residents-who-act-on-their-own)) | not made, not authorized to build |
| The same walk on a second adult with a different build | not made |
| The same walk on a child and on an older person | not made |

## Original package

| Package | Extracted into | SHA-256 of the zip |
|---|---|---|
| `Origin-Maya-Walk-v1.0.zip` | `maya-walk-v1.0/` | `2303a4c49fb0fe60deb6c61b29215e5aa3fac57f4d3d7e46ebe76714ffc08c87` |

The extracted files are in version control. The zip is not.
