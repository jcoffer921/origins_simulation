# Interiors

**What belongs here:** the insides of workplaces, homes and public buildings. Outsides go in [buildings](../buildings/README.md), whole screens with panels in [ui](../ui/README.md). Naming, format and originals follow the [design folder rules](../README.md#rules-for-every-folder).

**Size:** a room that fills the screen is 1672 × 941 pixels.

## What exists

### Diner

[Empty room](diner/room-empty.webp) · [Matching storefront](../buildings/diner-01.webp) · [Game copy](../../../src/origin/web/assets/interiors/diner/room-empty.webp)

The 1672 × 941 room includes the dining area, office, storeroom and kitchen. The short counter leaves a clear path to the office. The blue mat marks the front entrance. The solid gray service door has a silver lever and opens onto the step beside the two trash cans.

| Original PNG | SHA-256 |
|---|---|
| `diner-room-v3.png` | `70a460ef4fb5669a82e3fd084a32a9a99e04204ea640b69dba44dde1451c453d` |

### Millbrook Pottery

All three belong to the third handwritten case, "The Heron Vase", an example outside the game (`tools/heron_case.py`). The tool loads its own copies in `tools/heron_case/art`.

| File | Shows | Made from | Status |
|---|---|---|---|
| [room-people.webp](millbrook-pottery/room-people.webp) | Millbrook Pottery with its four residents, without panels, text, the photo or the person in the yellow sweater | [pottery-room.webp](../ui/pottery-room.webp) | Stand-in, repaired by code |
| [room-empty.webp](millbrook-pottery/room-empty.webp) | The same room without anyone | `room-people.webp` | Stand-in, repaired by code |
| [studio-photo.webp](millbrook-pottery/studio-photo.webp) | The photo of the vase in its display case | [pottery-compare-notes-short.webp](../ui/pottery-compare-notes-short.webp), straightened | In use |

**Why stand-ins:** the order of 2026-12-29 names room-people and room-empty, but only the finished screens were attached. Outside the four residents the two rooms match exactly.

**Where the repairs show:**

- `room-people`: the right half of the tabletop and its edge, the floor in front of the table, and the strip along the bottom where the panels were.
- `room-empty`, also: the sink and cabinets, the rim of the bowl on the table, the right wheel, the stool and the floor behind it, and the cupboard in the packing room.

## Needed next

| Piece | Status |
|---|---|
| The real room-people and room-empty, 1672 × 941, lined up exactly | not received |

A real picture goes in under the same name, here and in `tools/heron_case/art`. No code changes, as long as the camera and the furniture stay where they are.
