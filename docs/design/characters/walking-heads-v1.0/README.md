# Heads drawn by code for the taller walk

**For review (2026-12-30). A second version:** the first one, made from Jay's own pictures, is [here](../../animations/README.md#hair-and-skin). Jay chose the first, with waves, bob, high pony and hair colors from this one (2026-12-30), for the [residents in the library](../../../superpowers/specs/2026-12-30-library-residents.md). The game loads neither.

Start with the [overview](overview.webp), which names everything.

| Sheet | Columns | Rows |
|---|---|---|
| [heads](heads.webp) | Round, oval, square, long, without hair | Front, back, left |
| [hair](hair.webp) and [hair-worn](hair-worn.webp) | 15 hairstyles, in the overview's order: alone, and on the round face | Front, back, left |
| [skin-tones](skin-tones.webp) | Six depths, dark to light | Warm, neutral, cool |
| [hair-colors](hair-colors.webp) | Black, dark brown, brown, auburn, blond, gray, white | One |

- **Cells:** 80 × 64. Each is the top of a [walking cell](../../animations/README.md#taller-walk) with 16 more rows above it for tall hair, so draw it 16 pixels higher than the body's cell. Mirror the whole left cell for right.
- **Order:** the head first, then the hair.
- **Names, faces and colors** are those of the [portraits](../README.md#portraits). The head called "low fade" is the walking sheet's own head, which the first version calls "curls".
- **Not drawn:** facial hair. Brows stay dark under light hair.
- **Made by** `py -3.14 tools/walking_heads.py <empty folder>`, which writes PNG files. These are lossless WebP copies, except the overview. Nothing was uploaded.
