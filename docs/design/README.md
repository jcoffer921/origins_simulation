# Design folder

Pictures and notes for how the game should look. Nothing here is a game rule: if a picture disagrees with a [domain doc](../index.md), the domain doc wins.

**The game never loads anything from this folder.** Files the game loads go in `src/origin/web/assets` ([below](#art-the-game-loads)).

## Names (CONFIRMED, 2026-12-27)

The names in Jay's designs are final. Jay may still change any decision in this section.

| What | Name |
|---|---|
| The game | First Century: Before Origin |
| The county | Crestwood County, PA |
| The towns | Millbrook, Fairmont and Oakridge |

**In the game:** new worlds use the county and town names. A world made earlier keeps the names it was made with. The page headings do not show the game's name yet.

| Name in worlds made before 2026-12-27 | Final name |
|---|---|
| Test Region | Crestwood County |
| Millbrook (urban) | Millbrook |
| Harbour (suburban) | Fairmont |
| Fernhollow (rural) | Oakridge |

## Folders

| Folder | Purpose | What exists | Approved by Jay | Needed next |
|---|---|---|---|---|
| [ui](ui/README.md) | Whole screens, panels, buttons and lettering | Title screen and main menu | Yes (2026-12-27), may change | The same background without lettering; button states |
| [environment](environment/README.md) | Scenes of each town | Six loading scenes: three towns, day and night | Yes (2026-12-27), may change | The same scenes without lettering, date or bar |
| [characters](characters/README.md) | People: faces, builds, clothing | 17 concept sheets, and portrait parts made from them | Style and builds: yes. The rest is provisional | Jay's answer on the [portrait picture](characters/README.md#portraits) |
| [animations](animations/README.md) | Movement | Maya's walk, in four directions | One shared walk: yes. Size and speeds: open | The same walk on a second body |
| [buildings](buildings/README.md) | Outsides of workplaces and homes | Nothing | Nothing to approve yet | Trading, Kitchen, School and one home for each town |
| [maps](maps/README.md) | The county and the three towns from above | Nothing | Nothing to approve yet | A rough county map |
| [icons](icons/README.md) | Small signs for public events | Nothing | Nothing to approve yet | The 12 kinds that happen in play today |

**Added with the first real file:** `interiors`, `vehicles` and `audio`. Do not create them empty.

## Rules for every folder

- **Names:** lowercase words joined by hyphens, such as `millbrook-day.webp`. Older packs keep the names they came with.
- **Format:** WebP. Full-screen pictures are about 200 to 400 KB. Small art, and anything with a transparent background, is saved as lossless WebP.
- **Originals stay out of the repository.** Record each original's name and SHA-256 in the folder's README.
- **What Git ignores here:** PNG, JPEG and other image originals, zips, video and layered files. Files already tracked stay tracked. Do not use `git add --force` unless Jay asks.
- **Missing art** is listed as "not made". A picture is approved only when Jay says so.

## Art the game loads

`src/origin/web/assets` is reserved for it. It holds `portraits` so far. Create each other folder below only with its first real file.

| Folder | For |
|---|---|
| `title` | Title screen and main menu |
| `towns` | Town scenes |
| `portraits` | People's faces: `parts.txt`, small parts written as letters so that the game can color them. Not WebP |
| `icons` | Event icons |
| `fonts` | Lettering, with its license |

A finished picture is copied there from here. Git does not ignore that folder. The page server does not serve pictures or fonts yet, so the first one also needs authorized code.

## Original packages

The zips are not in the repository.

| Package | Extracted into | SHA-256 of the zip |
|---|---|---|
| `First-Century-Dark-Home-and-Menu-v1.zip` | `ui/` | `4f5c15bc28565a1cfca15588849c21cdddd4db306d6a9f786d42dfb30f250104` |
| `First-Century-Crestwood-Loading-Screens-v1.zip` | `environment/` | `5e77f45be72c50a66b8d9ec3e506e37820ba505d82e90252927c9a02f946f4ef` |

The character and walk packages are listed in [characters](characters/README.md#original-packages) and [animations](animations/README.md#original-package).
