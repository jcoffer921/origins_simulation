# Animations

**What belongs here:** anything that moves, with its frames, atlas and timing. Still pictures of people go in [characters](../characters/README.md).

**Naming:** one folder for each study, with a version: `maya-walk-v1.0`. New files inside use lowercase names with hyphens. The Maya files keep the names they came with.

**Size:** the walk study uses 32 × 48 pixels a frame. That is not a decision. Save new frames as lossless WebP with a transparent background. New video stays out of the repository.

## What exists

| Folder | What it holds | Start with |
|---|---|---|
| [maya-walk-v1.0](maya-walk-v1.0/) | One adult, Maya, in four directions with a walk cycle | [Pose guide](maya-walk-v1.0/Maya-Pose-Guide.png), [video](maya-walk-v1.0/Origin-Maya-Walk.mp4) and [notes](maya-walk-v1.0/Readme.md) |
| [taller-walk-v1.0](taller-walk-v1.0/) | One adult in the [taller style](../characters/taller-style/README.md), with separate head and body layers | [Animated preview](taller-walk-v1.0/preview.webp) and [transparent sheet](taller-walk-v1.0/walk.webp) |
| [booth-sit-v1.1](booth-sit-v1.1/) | Two residents sit in the same booth at library scale | [Side by side](booth-sit-v1.1/compare.webp) and [layers](#booth-studies-at-library-scale) |
| [booth-meal-v1.1](booth-meal-v1.1/) | Two guests and two servers with independent heads and bodies | [Side by side](booth-meal-v1.1/compare.webp) and [placement](#booth-studies-at-library-scale) |
| [booth-sit-v1.0](booth-sit-v1.0/) | The same adult walks up, turns and sits at the diner booth beside the entrance | [Animated preview](booth-sit-v1.0/preview.webp) and [frame placement](#sitting-in-a-diner-booth) |
| [booth-meal-v1.0](booth-meal-v1.0/) | A server brings a plate to the booth and the guest takes two bites | [Full sequence](booth-meal-v1.0/preview.webp) and [individual clips](#serving-and-eating-at-the-booth) |
| [conversation-v1.0](conversation-v1.0/) | Three adults share a turn, a listening pose, a reply and a turn back | [Compare the three figures](conversation-v1.0/conversation.webp) and [clip timing](#shared-conversation) |
| [counter-wipe-v1.0](counter-wipe-v1.0/) | The Guardian interrupts a server wiping the counter | [Diner preview](counter-wipe-v1.0/preview.webp) and [wiping loop](counter-wipe-v1.0/wipe.webp) |
| [taller-heads-v1.0](taller-heads-v1.0/) | Three sets of heads for the taller walk | [Labeled sheet](taller-heads-v1.0/preview.webp) and [placement](#heads-for-the-taller-walk) |
| [taller-hair-skin-v1.0](taller-hair-skin-v1.0/) | Interchangeable hair and skin for the taller walk | [Hairstyles](taller-hair-skin-v1.0/hair-preview.webp), [skin tones](taller-hair-skin-v1.0/skin-preview.webp) and [layers](#hair-and-skin) |

These studies are provisional. The [library trial](../../superpowers/specs/2026-12-30-pottery-more-game.md#4-the-visual-direction-a-painted-isometric-room) plays a copy of the taller walk with its original head. The rule for walking is in [N-014](../../npc-system.md#walking-animation).

## Shared conversation

The [comparison](conversation-v1.0/conversation.webp) shows the same timing on three adult designs. Each figure can listen and answer without holding anything. The side view can face either way by mirroring both layers together. The middle figure demonstrates the front view. These are silent animation studies for review. The game does not load them yet.

| Clip | Side frames | Front frames | Duration |
|---|---|---|---|
| Turn toward the speaker | 0–11 | Already facing the speaker | 0.72 s |
| Listen and nod | 12–35 | 84–107 | 1.44 s |
| Reply with a small hand gesture | 36–71 | 108–143 | 2.16 s |
| Turn back | 72–83 | Already facing forward | 0.72 s |

Listen and reply start and end in the same pose for each view. Play either independently, repeat it or hold the final pose. The turn leads with the head, then the shoulders and feet follow. All the movements are independent of the content or truth of an answer.

| Figure | Body | Head |
|---|---|---|
| Server | [Teal uniform and apron](conversation-v1.0/server-body.webp) | [Bun](conversation-v1.0/server-head.webp) |
| Everyday | [Yellow jacket](conversation-v1.0/everyday-body.webp) | [Curls](conversation-v1.0/everyday-head.webp) |
| Rose | [Rose jacket](conversation-v1.0/rose-body.webp) | [Long hair](conversation-v1.0/rose-head.webp) |

Draw the head over the body in the same cell. Each sheet has 12 columns and 12 rows of 96 × 136 pixels. Count from zero across each row. The ground anchor is (48, 124). The [motion table](conversation-v1.0/motion.csv) records the shared timing and poses. Directions −1, 0 and 1 mean left, front and right. Mouth values 0–3 mean closed, narrow, open and rounded. Lean and pitch use milliradians. Vertical drop uses tenths of a pixel. Other builds and seated conversations remain untested.

## Wiping the diner counter

The [scene](counter-wipe-v1.0/preview.webp) lasts 10.08 seconds. The server wipes the open strip in front of the register, puts down the cloth, turns toward the Guardian, listens, answers and resumes wiping. The [short loop](counter-wipe-v1.0/wipe.webp) shows just the cleaning motion.

Draw one 160 × 208 cell from the [server and cloth overlay](counter-wipe-v1.0/counter-overlay.webp) at (520, 490) on a fresh copy of the [empty diner](../interiors/diner/room-empty.webp). The Guardian appears only in the preview. The overlay has 12 columns and 14 rows at 60 ms per frame.

| Frames | Action |
|---|---|
| 0–19 | One repeatable wiping stroke, out and back |
| 20–41 | Finish the stroke and leave the cloth on the counter |
| 42–125 | Play the 84 side frames from [shared conversation](#shared-conversation) |
| 126–167 | Reach for the cloth and resume the wiping loop |

## Booth studies at library scale

Version 1.1 is a stand-alone study in the [empty diner](../interiors/diner/room-empty.webp). Both casts use the library's adult figure at **1.5×**, with an 80 × 120 source cell drawn at 120 × 180. The previews magnify the room for review. The painted furniture stays in place. The seated guest's cell starts at (778, 753), with the hips at (838, 849). The server slides the plate to (887, 859) by frame 38. The resting fork runs from (849, 855) to (865, 864).

| Action | First cast | Second cast | Together |
|---|---|---|---|
| Sit, 5.31 s | [Yellow jacket](booth-sit-v1.1/preview.webp) | [Rose jacket](booth-sit-v1.1/second-preview.webp) | [Compare](booth-sit-v1.1/compare.webp) |
| Sit through both bites, 17.905 s | [First meal](booth-meal-v1.1/preview.webp) | [Second meal](booth-meal-v1.1/second-preview.webp) | [Compare](booth-meal-v1.1/compare.webp) |
| Serve, 4.96 s | [Teal uniform](booth-meal-v1.1/serve.webp) | [Blue uniform](booth-meal-v1.1/second-serve.webp) | |
| Eat, 8.605 s | [First guest](booth-meal-v1.1/eat.webp) | [Second guest](booth-meal-v1.1/second-eat.webp) | |

### Changing a resident

Use zero-based `frame` across each row. The server's return is already mirrored. Each role has a matching head and body, plus a face without hair and a choice of hairstyles. The guest keeps the same appearance from the sit through the meal.

| Role | Grid | First cast | Second cast | Custom head |
|---|---|---|---|---|
| Sit | 10 × 6 | [Body](booth-sit-v1.1/body.webp) · [Head](booth-sit-v1.1/head.webp) | [Body](booth-sit-v1.1/second-body.webp) · [Head](booth-sit-v1.1/second-head.webp) | [Face](booth-sit-v1.1/face.webp) · [Hair](booth-sit-v1.1/hair.webp) |
| Meal guest | 12 × 16 | [Body](booth-meal-v1.1/guest-body.webp) · [Head](booth-meal-v1.1/guest-head.webp) | [Body](booth-meal-v1.1/guest-second-body.webp) · [Head](booth-meal-v1.1/guest-second-head.webp) | [Face](booth-meal-v1.1/guest-face.webp) · [Hair](booth-meal-v1.1/guest-hair.webp) |
| Server | 12 × 6 | [Body](booth-meal-v1.1/server-body.webp) · [Head](booth-meal-v1.1/server-head.webp) | [Body](booth-meal-v1.1/server-second-body.webp) · [Head](booth-meal-v1.1/server-second-head.webp) | [Face](booth-meal-v1.1/server-face.webp) · [Hair](booth-meal-v1.1/server-hair.webp) |

1. Start with the first body. Add its head, or draw the face and then the hair. Each hair sheet has one row per frame and 15 columns in [library hairstyle order](#hair-and-skin). Draw the 80 × 72 hair cell at (0, −16) relative to the body, leaving 16 extra rows above the head for tall styles. The expressions and head angles are already drawn.
2. Replace the eight [skin colors](taller-hair-skin-v1.0/skin-colors.csv) together on the face, hair, body and [fingers over the fork](booth-meal-v1.1/grip.webp). The same preset covers the neck, arms and hands. The second guest uses W1 and waves, the second server N6 and a side part. Use the [hair and clothing colors](booth-meal-v1.1/colors.csv) to change each ramp independently. The guest wears a jacket and the server wears an apron over short sleeves.
3. Scale the assembled figure once with the library's four samples per pixel. Extra hair space extends 24 room pixels above the listed position. Use the corresponding 120 × 180 cutout mask to hide white areas behind the furniture, aligned with the body. Masks are separate for [sitting](booth-sit-v1.1/occlusion.webp), the [meal guest](booth-meal-v1.1/guest-occlusion.webp) and the [server](booth-meal-v1.1/server-occlusion.webp).

### Placing the booth layers

The [sit timing](booth-sit-v1.1/placement.csv) and [meal timing](booth-meal-v1.1/placement.csv) give top-left positions on the original 1672 × 941 room. For a finished frame, draw only the appropriate overlay on a fresh room. For a custom cast, draw shadows, guest, server when present, props and finally the guest's fingers. Center the 12 × 12 grip cell at the fork grip. The props include the [plate](booth-meal-v1.1/plate.webp) and fork. Use `cell` for serve and eat layers and `frame` for characters and grip.

| Clip | Room cell and origin | First overlay | Second overlay | Custom layers |
|---|---|---|---|---|
| Sit 0–59 | 144 × 200 at `overlay_x`, `overlay_y`, 10 columns | [Sit](booth-sit-v1.1/overlay.webp) | [Sit](booth-sit-v1.1/second-overlay.webp) | [Shadows](booth-sit-v1.1/shadows.webp) |
| Serve 0–71 | 352 × 248 at (792, 644), 12 columns | [Serve](booth-meal-v1.1/serve-overlay.webp) | [Serve](booth-meal-v1.1/second-serve-overlay.webp) | [Shadows](booth-meal-v1.1/serve-shadows.webp) · [Props](booth-meal-v1.1/serve-props.webp) |
| Eat 72–191 | 144 × 160 at (784, 732), 12 columns | [Eat](booth-meal-v1.1/eat-overlay.webp) | [Eat](booth-meal-v1.1/second-eat-overlay.webp) | [Shadows](booth-meal-v1.1/eat-shadows.webp) · [Props](booth-meal-v1.1/eat-props.webp) |

The full meal opens with the sit. During that opening, take a 32 × 24 patch at (48, 204) from the first serve props cell and draw it at (840, 848) for the resting fork. Hold sit frame 59 for 480 ms before serve frame 0. The standalone sit holds it for 1,450 ms.

## Sitting in a diner booth

For review. The [preview](booth-sit-v1.0/preview.webp) shows the single booth to the right of the blue mat in the [empty diner](../interiors/diner/room-empty.webp). The figure uses the [taller walk](#taller-walk) for the approach and faces right when seated. This study covers one adult and one booth. The game does not play it yet.

| Frames | Movement |
|---|---|
| 0–9 | Approach from the aisle |
| 10–20 | Turn and line up with the open end of the bench |
| 21–30 | Lean forward, bend the knees and lower onto the cushion |
| 31–44 | Slide along the bench with the legs behind the table |
| 45–59 | Bring the near hand onto the table and settle |

Read each sheet left to right, ten columns by six rows. [Placement and timing](booth-sit-v1.0/placement.csv) use zero-based frames, milliseconds and top-left coordinates on the 1672 × 941 room. The 5.31-second preview holds the opening pose for 380 ms and the seated pose for 1,450 ms. Each intervening frame lasts 60 ms. For a single sit, hold frame 59. The preview cuts back to the start to repeat.

- **In this booth**, draw the 128 × 176 cell from [overlay.webp](booth-sit-v1.0/overlay.webp) at `overlay_x`, `overlay_y` on a fresh copy of the room each frame. It includes contact shadows and leaves the foreground table and napkin dispenser visible.
- **For the figure alone**, use an 80 × 120 cell from [sit.webp](booth-sit-v1.0/sit.webp) or draw [head.webp](booth-sit-v1.0/head.webp) over [body.webp](booth-sit-v1.0/body.webp). The cell scales to 110 × 165 at `sprite_x`, `sprite_y`. These sheets show the complete pose without furniture or shadows.

## Serving and eating at the booth

For review. The [full sequence](booth-meal-v1.0/preview.webp) opens with the [sit-down](#sitting-in-a-diner-booth), with a fork already on the table. The server approaches from the right, sets down the plate and walks back out of view. The guest picks up the fork, takes two bites, chews and puts the fork down. The previews repeat from the beginning. The game does not play them yet.

| Clip | Frames in [placement.csv](booth-meal-v1.0/placement.csv) | Duration | Transparent sheet | Cell size | Top left in the [empty diner](../interiors/diner/room-empty.webp) |
|---|---|---|---|---|---|
| [Serving](booth-meal-v1.0/serve.webp) | 0–71 | 4.96 s | [Serving overlay](booth-meal-v1.0/serve-overlay.webp) | 336 × 208 | (800, 676) |
| [Eating](booth-meal-v1.0/eat.webp) | 72–191 | 8.605 s | [Eating overlay](booth-meal-v1.0/eat-overlay.webp) | 112 × 128 | (800, 756) |

Each overlay includes the people, food, fork, shadows and the parts hidden by the table. Draw the indicated `cell` over a fresh copy of the room. Count from zero, left to right, 12 cells per row. The camera crops the room at x = 1032 so the server enters and leaves through the right edge of the picture. The plate settles at (881, 856) on frame 38. The bites leave the plate on frames 106 and 150.

For the figures alone, use `frame` to select the [guest](booth-meal-v1.0/guest.webp) (80 × 120) and [server](booth-meal-v1.0/server.webp) (96 × 128), each with 12 columns. The server has extra room for the bun and reaching hand. The CSV gives top-left positions at 110 × 165 and 132 × 176 respectively, plus the fork grip and tip. The [plate](booth-meal-v1.0/plate.webp) has three 48 × 32 cells centered on the plate coordinates. These separate sheets show the poses without the table. The overlays include the finished hand and fork placement.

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
