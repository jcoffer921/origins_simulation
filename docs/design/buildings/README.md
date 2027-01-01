# Buildings

This folder holds the outside of one workplace or home at a time. Rooms go in [interiors](../interiors/README.md).

**Naming:** the kind, then the town, then a number: `trading-millbrook-01.webp`. Leave out the town when the building suits all three.

**Size:** not decided. It depends on the map zoom, which has not been tested. Use a transparent background and lossless WebP.

## What exists

[Diner storefront](diner-01.webp) · [Matching interior](../interiors/diner/room-empty.webp) · [Game copy](../../../src/origin/web/assets/buildings/diner-01.webp)

The 1672 × 941 lossless WebP includes the sidewalk on a transparent background. The blank sign leaves the diner usable in any town. The green front door faces the booths and the gray service door opens from the kitchen.

| Original PNG | SHA-256 |
|---|---|
| `diner-storefront.png` | `348526313e0ce1a0454312b998453c61e4eca736fb795f43c345fa1501539d00` |

Row houses, porch houses and a farmhouse appear inside the [town scenes](../environment/README.md) and can guide the style.

## Workplaces needed

These are the 13 kinds in the code (`_KIND` in `src/origin/world/working.py`). The numbers are how many a new world starts with; workplaces also open and close in play.

| Kind | What happens there | Millbrook | Fairmont | Oakridge | Status |
|---|---|---|---|---|---|
| Trading | Shops and offices | 7 | 4 | 2 | not made |
| Kitchen | Places to eat and drink | 4 | 2 | 1 | Diner storefront available. Closed version not made |
| Depot | Trucks, transit, warehouses | 4 | 2 | 1 | not made |
| Services | Cleaning | 3 | 2 | 1 | not made |
| School | Schools; also teachers of trades and librarians | 2 | 1 | 1 | not made |
| Workshop | Electricians, plumbers, carpenters, mechanics, builders | 3 | 1 | – | not made |
| Station | Police and fire | 1 | 1 | – | not made |
| Clinic | Doctors, nurses, pharmacists, paramedics | 2 | – | – | not made |
| Office | Government | 1 | – | – | not made |
| Law office | Attorneys | 1 | – | – | not made |
| Care office | Social workers | 1 | – | – | not made |
| Software | Software engineers | 1 | – | – | not made |
| Farm | Crops and livestock | – | – | 1 | not made |

Start with Trading, Kitchen and School: every town has them. Each kind also needs a closed version, because a workplace can close.

## Homes needed

The game knows who lives together but not what their home looks like, so these are choices of style. Homes must suit one to seven people.

| Kind | Status |
|---|---|
| Row house, as in the Millbrook scenes | not made |
| House with a porch, as in the Fairmont scenes | not made |
| Farmhouse, as in the Oakridge scenes | not made |
| Apartment building | not made |

The railway station, covered bridge and basketball court exist only in the scenes. They are not places in the simulation.
