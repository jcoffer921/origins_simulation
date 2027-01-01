# Design folder

Pictures and notes for how the game should look. Nothing here is a game rule: if a picture disagrees with a [domain doc](../index.md), the domain doc wins.

**The game never loads anything from this folder.** Files the game loads go in `src/origin/web/assets` ([below](#art-the-game-loads)). A handwritten case in `tools/` keeps its own copies beside it.

## Names (CONFIRMED, 2026-12-27)

The names in Jay's designs are final. Jay may still change any decision in this section.

| What | Name |
|---|---|
| The game | First Century: Before Origin |
| The county | Crestwood County, PA |
| The towns | Millbrook, Fairmont and Oakridge |

**In the game:** new worlds use the county and town names. A world made earlier keeps the names it was made with. The title screen, the menu and every browser tab show the game's name.

| Name in worlds made before 2026-12-27 | Final name |
|---|---|
| Test Region | Crestwood County |
| Millbrook (urban) | Millbrook |
| Harbour (suburban) | Fairmont |
| Fernhollow (rural) | Oakridge |

## Folders

| Folder | Purpose | What exists | Approved by Jay | Needed next |
|---|---|---|---|---|
| [ui](ui/README.md) | Whole screens, panels, buttons and lettering | Title screen and main menu. Five screens of a pottery studio, the target look for the third handwritten case. A character creator, as a reference only | Title and menu: yes (2026-12-27), may change. The look of the third case: yes (2026-12-29). The character creator: no, reference only | A clean background and lettering to replace the covered ones; button states |
| [environment](environment/README.md) | Scenes of each town | Six loading scenes: three towns, day and night | Yes (2026-12-27), may change | The same scenes without lettering, date or bar |
| [characters](characters/README.md) | People: faces, builds, clothing | 17 concept sheets, and portrait parts made from them. Four large portraits for the third handwritten case, three of them stand-ins. Seven sheets in a [taller style](characters/taller-style/README.md) | Style, builds and [portraits](characters/README.md#portraits): yes. The taller style: for testing only (2026-12-30). The rest is provisional | Glasses, earrings and builds, later |
| [animations](animations/README.md) | Movement | Maya's walk, the [taller walk](animations/README.md#taller-walk), [shared conversation](animations/README.md#shared-conversation), [counter wiping](animations/README.md#wiping-the-diner-counter) and [booth sitting, serving and eating at library scale](animations/README.md#booth-studies-at-library-scale) | One shared walk: yes. Size and speeds: open | Review the taller walk, conversation and diner animations |
| [buildings](buildings/README.md) | Outsides of workplaces and homes | Diner storefront with a blank sign | Pending review | Closed diner, Trading, School and one home for each town |
| [interiors](interiors/README.md) | Insides of workplaces and homes | Empty diner and Millbrook Pottery with and without people | Pending review | The original pottery pictures to replace the repaired copies |
| [maps](maps/README.md) | The county and the three towns from above | Nothing | Nothing to approve yet | A rough county map |
| [icons](icons/README.md) | Small signs for public events | Nothing | Nothing to approve yet | The 12 kinds that happen in play today |

**Added with the first real file:** `vehicles` and `audio`. Do not create them empty.

## Rules for every folder

- **Names:** lowercase words joined by hyphens, such as `millbrook-day.webp`. Older packs keep the names they came with.
- **Format:** WebP. Full-screen pictures are about 200 to 400 KB. Small art, and anything with a transparent background, is saved as lossless WebP.
- **Originals stay out of the repository.** Record each original's name and SHA-256 in the folder's README.
- **What Git ignores here:** PNG, JPEG and other image originals, zips, video and layered files. Files already tracked stay tracked. Do not use `git add --force` unless Jay asks.
- **Missing art** is listed as "not made". A picture is approved only when Jay says so.

## Art the game loads

`src/origin/web/assets` holds the game copies. Create a folder only with its first real file. The diner files are ready for use. No page of the game loads them yet; the test `tools/diner_cases.py` shows the empty diner.

| Folder | For |
|---|---|
| `title` | Title screen and menu: `background.webp`, with the painted lettering covered |
| `towns` | Town scenes, cropped to the top 690 rows, above the painted lettering |
| `buildings` | [Diner storefront](../../src/origin/web/assets/buildings/diner-01.webp) on a transparent background |
| `interiors` | [Empty diner](../../src/origin/web/assets/interiors/diner/room-empty.webp) with the matching gray service door |
| `portraits` | People's faces: `parts.txt`, small parts written as letters so that the game can color them. Not WebP |
| `icons` | Event icons |
| `fonts` | Lettering, with its license |

A finished picture is copied there from here. Git does not ignore that folder. The page server serves only the pictures named in `server.py` and `pages.py`, and no fonts, so a new file name also needs authorized code. A clean version under the same name needs none.

## Original packages

The zips are not in the repository.

| Package | Extracted into | SHA-256 of the zip |
|---|---|---|
| `First-Century-Dark-Home-and-Menu-v1.zip` | `ui/` | `4f5c15bc28565a1cfca15588849c21cdddd4db306d6a9f786d42dfb30f250104` |
| `First-Century-Crestwood-Loading-Screens-v1.zip` | `environment/` | `5e77f45be72c50a66b8d9ec3e506e37820ba505d82e90252927c9a02f946f4ef` |

The character and walk packages are listed in [characters](characters/README.md#original-packages) and [animations](animations/README.md#original-package).
