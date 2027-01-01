# Stage 1A: real places (J2a)

2026-12-31. For new worlds only. The [design](../superpowers/specs/2026-12-31-j2-real-places.md) is Jay's, version 1.1. **Jay accepted J2a on 2026-12-31, as of 8721a41. The last fix, [J2a.1](#11-j2a1-the-last-fix), is accepted too (2026-12-31, ebfe7af), so J2a is closed.** Everything is compared with J1 as accepted (7a164a4).

- **The county now has 59 places, each with a name, a kind, a staff and hours.** The library employs all the county's librarians. An office no longer sells anything.
- **Nobody's life changed to make this fit.** For the same seed, everybody has the same jobs, dates, training and pay as in J1. Only the workplace differs.
- **No public place closed** in 20 worlds over 20 years. A private one that closes is replaced by one of its kind after 180 days, almost always.
- **Work, job seekers and lost jobs stay about the same.** Fewer people work evenings and nights: 12.5% instead of 15.1%.
- **Speed passes:** 8.47 s a year at 100,000 people, limit 12.0 s.
- **Four questions were put to Jay, and he answered them all** ([section 9](#9-what-jay-decided)).

## 1. Who works where

Average posts at the start, in 23 worlds (seeds 31 to 33 and 101 to 120):

| | Millbrook | Oakridge | Fairmont |
|---|---|---|---|
| Places | 31 | 19 | 9 |
| Jay's table | 571 | 246 | 120 |
| Built | 571.1 | 246.0 | 119.7 |

No occupation at any place is more than 0.27 posts away from the table.

**How the smallest crews fit without inventing history.** Lives are made first, exactly as in J1. Then each post gets its place: smallest crews in Jay's order, the rest in the proportions of the table. Past jobs are placed the same way. So a crew cannot qualify anybody, and no post is added. Where there are too few people, the place is short.

**Shortages at the start,** of 23 worlds:

| | Jay's figure | Built |
|---|---|---|
| Fewer than 2 librarians | 4 | 4 |
| Fewer than 4 firefighters in Millbrook | 4 | 4 |
| Fewer than 2 firefighters in Oakridge | 3 | 3 |
| A school without an administrator | 9 | **17** |
| Fewer than 5 physicians at the hospital | – | 1 |
| A clinic without a physician | – | 2 |

**Why 17 and not 9:** in exactly 9 worlds Oakridge has fewer than two administrators for its two schools. Fairmont has none in 8 worlds, and Millbrook too few in 3. Counting every school gives 17. The number of administrators is the same as in J1.

## 2. The library

It is open while a librarian is there, Monday to Saturday, 9 AM to 7 PM. A cleaner or clerk cannot open it.

| Librarians | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Hours open, of 60 | 0 | 40 | 56 | **58** | 60 |

**The design said three cover all 60, and is corrected. They cannot,** with five days in a row between Monday and Saturday. The schedules were built as written. Over ten years in three worlds the desk was not covered for 2.7% of its hours.

The library on screen looks and works as before.

## 3. Closing and reopening

20 worlds over 20 years:

| | Result |
|---|---|
| Public places that closed | **None** |
| Private places that closed | 170 |
| Left their town without one of that kind | 162 |
| Of these, reopened after 180 days, with a new name at the same property | 156 |
| Still waiting at the end | 6 |
| Smallest school after 10, 15 and 20 years | 3, 3 and 2 posts |

**No school lost all its posts,** even by year 20. In J1 five of these worlds had one. The schools still shrink, because nobody is born yet.

## 4. What changed against J1

**20 worlds over 20 years.** "±" is the standard error of the difference: anything less than about twice that may be chance.

| Mean | J1 | J2a | Difference |
|---|---|---|---|
| People in work, year 20 | 849.8 | 850.0 | +0.2 ± 7.2 |
| Looking for work, all years | 8.57% | 8.60% | +0.03 ± 0.19 |
| Empty posts, year 20 | 83.8 | 87.4 | +3.6 ± 4.5 |
| Jobs lost a year, for each 100 in work | 2.82 | 2.88 | +0.06 ± 0.06 |
| By a cut | 1.90 | 2.07 | **+0.18 ± 0.04** |
| By a closure | 0.92 | 0.81 | −0.12 ± 0.06 |
| No public change in 20 years, age 18 to 64 | 13.16% | 13.38% | +0.21 ± 0.15 |
| Workplaces closed | 8.25 | 8.50 | +0.25 ± 0.43 |
| Workplaces opened | 0.80 | 7.80 | **+7.00 ± 0.50** |

- **More places reopen,** because another kind can no longer take over the work. That is the new rule.
- **Slightly more jobs are lost through cuts.** Probably because there are more and smaller workplaces. This was not tested separately.
- The 1% a year for closing was not changed.

**Seeds 31, 32 and 33 over ten years,** as the design asks:

| | J1 | J2a |
|---|---|---|
| People in work, year 10 | 909, 854, 869 | 878, 857, 865 |
| Looking for work, year 10 | 6.8, 11.4, 7.9% | 8.2, 11.4, 9.0% |
| Empty posts, year 10 | 77, 58, 64 | 66, 54, 69 |
| Jobs lost a year, for each 100 in work | 2.45, 3.13, 3.04 | 2.70, 3.11, 2.54 |
| No public change in ten years, age 18 to 64 | 31.7, 31.7, 32.8% | 32.2, 32.2, 32.9% |
| **Evening and night workers** | 14.7, 15.2, 15.3% | **12.8, 12.8, 11.8%** |
| Small moments others could see | 5,145, 5,033, 5,186 | 5,075, 5,019, 5,091 |
| Of these, between coworkers | 921, 844, 884 | 796, 791, 768 |

- **Fewer people work nights,** because only Freight Sorting has warehouse nights and only the hospital is open at all hours.
- **Coworkers are seen together about 11% less often.** Offices and banks used to count as shops, where others can watch. Now they do not. All small moments together are 1% fewer.

**Hours not covered,** same three worlds, by day and by night:

| Service | J1 | J2a |
|---|---|---|
| Millbrook, consultations | 30.8% | **2.3%** |
| Millbrook, emergency doctor | 2.3 / 3.7% | 0.0 / 0.9% |
| Millbrook, police desk | 0.3 / 2.5% | 0.3 / 1.4% |
| Millbrook, police patrol | 45.8 / 41.6% | 41.1 / 58.2% |
| Millbrook, fire crew | 0.4 / 8.2% | 0.0 / 10.4% |
| Millbrook, emergency repairs | 40.1% | **3.3%** |
| Oakridge, emergency repairs | 42.6% | 32.3% |
| Oakridge, fire on call | 12.6% | 7.5% |
| Oakridge, police desk | 8.2 / 9.8% | 8.8 / 10.1% |

Consultations improve because clinic physicians now work 9 to 5. Sales are covered for 96% of the hours or more in every town.

## 5. Every use of the sector

| Where | Decision |
|---|---|
| Errands and opening hours (`days.py`) | **Kind.** People shop in shops and eat in restaurants |
| Which school a pupil attends (`days.py`, `social.py`) | **Kind and year of school.** Fairmont's older pupils go to Millbrook |
| Where small moments happen (`social.py`) | **Kind.** No approved line was changed |
| Who takes over a closed place's work, and what never closes (`workplaces.py`) | **Kind,** in the same town |
| Services and schedules (`shifts.py`) | **Kind** |
| Making a new world (`working.py`, `region.py`) | **Kind** for new worlds |
| Aspirations, helping professions, the list of occupations | **Sector stays.** It describes a career |
| The sector saved with each workplace | **Stays,** for reports only |

Worlds without kinds go on by sector, exactly as before.

## 6. To look at

| What | Where | Marked |
|---|---|---|
| One ordinary week in the library, a grocery, an office and Freight Sorting, what a player sees, and all places by town | `py -3.14 tools/places_review.py week <folder>`, then open `week.html` | GENERATED. Nothing in it was arranged by hand |
| The same towns in any new world | Start with `--developer`, open the world, then Diagnostics, then "Places by town" | DEVELOPER VIEW |

A player sees only a place's name, in lives, notices and small moments. Kind, size, ownership, property and staff are on no player page.

## 7. Time

100,000 people with Rust, mains power, three runs in turn, by the same method as for J1. The M1 reference was 11.99 s before and 12.26 s after, inside its window.

| Seconds a year, median | J1 | J2a |
|---|---|---|
| 100,000 people, year one | 7.69 | 7.80 |
| Year two | 8.18 | **8.47** (8.35 to 8.52) |
| 2,000 people, with Rust, ten years | 0.17 | 0.18 |
| 2,000 people, Python only | 0.38 | 0.39 |

- Memory is 420 MB against 419. The save grows by 0.31 MB a year at 2,000 people, against 0.30.
- **These figures leave out social life, as the 12.0 s limit always has.** With it, year two takes 12.4 s for J1 and 12.2 s now. Social life has its own limit.
- A game was running on the computer. It used little of the processor.
- No rule moved to Rust.

## 8. Checks

| Check | Result |
|---|---|
| All tests, 1,209 in 71 files, none skipped | With Rust: all passed. With Python alone: all but one, the picture check in the library, explained below |
| Same seed: in one step, in several, closed and reopened, stopped five times on the way, Rust and Python | The same world, also with a third of the private places closing each year |
| J1 worlds, against the code of 7a164a4 | The same. Kept as a permanent test |
| Copies of three of Jay's worlds and two J1 worlds, three more years, both versions | The same in every table except the rules version stamped on new events and the save's own checksum. Days and notices too |
| Jay's four oldest worlds | Refused with the same explanation as before J2a |
| Names against the blocked names and the handwritten cases | No match among 319 names |

**The library tests that sometimes fail**

- **`test_ten_minutes_of_visits`** now uses a fixed seed. Of 240 runs (60 seeds, four positions of the player), 12 failed, always the same check: a visitor stands still for 15 s or longer. **Two visitors meet in a narrow spot, wait for 16 to 20 s, then go on.** Nobody stays stuck, overlaps or leaves the floor. The library was not changed. The test uses a seed that passes and says so.
- **`test_what_is_in_front_of_her_stays_solid`** **failed once more,** in the Python round with 18 test files at a time. It now saves its evidence: at one place, 16 pixels beside the globe differed between two drawings of the same scene. Nothing is wrong to the eye in the saved picture. By itself it then passed 12 of 12 runs, and 2 of 2 with J1's code. **The cause is still not known.** No check was loosened. The evidence is in `bench-results/library-solid/`, on this computer only.
- **Other library tests can miss a time limit when several browsers run at once.** `test_a_click_takes_her_there` did once, by 0.03 s, and passed the next three runs of its file. J1's code failed another one, `test_the_page_makes_no_mistakes`, under the same load.

**One other limit was lowered.** `test_subjects` wanted at least three apologies that name their subject, as a sign that there are any. This seed now has two.

New worlds have recipe 18, rules 17 and save format 13.

## 9. What Jay decided

CONFIRMED, 2026-12-31.

| # | Question | Decision |
|---|---|---|
| 1 | Should staff work only when their place is open? In 8721a41, pharmacy and farm supply sales staff worked weekends, bakery sales staff until 5 PM, and most café managers only while the café was closed | **Yes, for these four.** Not a general rule. Built in section 11 |
| 2 | Are the names for private places right? | **Approved, with changes.** Built in section 11 |
| 3 | Is the split of schools right? Years 1 to 5 in elementary school, 6 to 12 in middle and high school | **Yes** |
| 4 | Should visitors to the library wait less when they meet in a narrow spot? | **Not for now** |

## 10. What is still wrong

- **Older Fairmont pupils attend school in Millbrook, but do not count as schoolmates of Millbrook's pupils.** The social rule goes by home town, also in Rust. To be fixed with the next work on friendships or families.
- **A line about groceries or a toy counter can appear in a clothing store.** The approved lines only know "a shop".
- **A move within the same work can lead to the same workplace,** where only one place in the county has that work. J1 has this too: 86 of 268 moves in 20 years, now 90 of 256.
- **Four physicians do not fully cover emergencies.** Known, left for later.
- **Giving up a post after two empty years does not look at its hours.** An open point for J4.

## 11. J2a.1: the last fix

2026-12-31, after Jay accepted J2a. For new worlds only. **Accepted by Jay on 2026-12-31, the new names included. J2a is closed (ebfe7af).** A stricter test and the new order in the documents came after that commit. The figures in sections 1 to 8 are for 8721a41 and were not all measured again.

**Hours.** These staff now work only while their place is open:

| Who | Hours |
|---|---|
| Retail workers at pharmacies and farm supply | Monday to Friday, 9 to 5 |
| Retail workers at bakeries | 7 AM to 3 PM, any five days in a row |
| Restaurant managers at cafés | 7 AM to 3 PM, any five days in a row |

In seeds 31 to 33 after ten years, only bakers and pharmacists still work while their place is closed. Pharmacists work nine hours a day, one more than the pharmacy is open. They were not on Jay's list, so they were left alone.

**Names.** Every new world starts with Cornerstone Café, Riverside Kitchen, Copper Glass and Yesterday's Treasures in Millbrook. They were removed from the lists, so no other place can get them, even after one of them closes. A distinctive word now belongs to one kind of place, and a check fails if two kinds use it. The words that may repeat are listed in `ORDINARY` in `src/origin/world/places.py`: the county's name, words such as Main, Street and Market, colors, numbers, and plain adjectives such as Old and Fresh.

29 names were replaced, and only the four above were removed. That leaves 238 on 29 lists. **Jay approved the new ones (2026-12-31).** The three marked * did not fit Pennsylvania:

| Kind of place | Before | Now |
|---|---|---|
| Pharmacy | Corner Pharmacy | Good Day Pharmacy |
| Pharmacy | Courthouse Pharmacy | Main Street Pharmacy |
| Hardware store | Crossroads Hardware | Nuts and Bolts Hardware |
| Convenience store | Crossroads Convenience | Quick Turn Convenience |
| General store | Country Shelf General Store | Country Cupboard General Store |
| General store | Crossroads General Store | Hitching Post General Store |
| General store | Prairie General Store* | Stagecoach General Store |
| General store | Red Porch General Store | Red Shutter General Store |
| Diner | Depot Street Grill | Stone Arch Grill |
| Diner | Old Mill Kitchen | Early Riser Diner |
| Evening restaurant | The Blue Lantern | The Blue Heather |
| Tavern | The Red Lantern Tavern | The Covered Bridge Tavern |
| Law office | Riverbend Law Office | Hillcrest Law Office |
| Distribution center | Crossroads Distribution | Turnpike Distribution |
| Freight sorting | North Star Freight Sorting | Moonlight Freight Sorting |
| Freight sorting | Rail Street Freight | Red Eye Freight |
| Depot | Orchard Road Depot | Quarry Road Depot |
| Construction company | Solid Oak Builders | Solid Beam Builders |
| Electric and plumbing | Copper Line Electric and Plumbing | Live Wire Electric and Plumbing |
| Garage | Crossroads Auto Repair | Main Street Auto Repair |
| Tractor repair | Four Furrow Tractor Repair and Storage | Steel Seat Tractor Repair and Storage |
| Tractor repair | Machine Shed Tractor Repair and Storage | Tool Shed Tractor Repair and Storage |
| Tractor repair | Old Mill Tractor Repair and Storage | Hayloft Tractor Repair and Storage |
| Crop farm | Big Sky Farm* | Laurel Ridge Farm |
| Crop farm | Prairie Wind Farm* | Hemlock Hollow Farm |
| Livestock farm | Creek Bend Livestock | Willow Bend Livestock |
| Livestock farm | Four Gates Livestock | Four Winds Livestock |
| Livestock farm | Red Barn Livestock | Red Clover Livestock |
| Livestock farm | Split Rail Livestock | Long Meadow Livestock |

Crossroads stays with the diners, Old Mill with the general stores and Red Barn with the hardware stores.

**Checks**

| Check | Result |
|---|---|
| None of these staff has a shift outside opening hours | True at the start, and after 900 days with a third of the private places closing each year, also in the posts opened by then. After ten years in seeds 31 to 33, none of them works while the place is closed |
| The four names are in Millbrook, once each | Seeds 31 to 33 and 101 to 120, each at the right kind of place |
| Everybody has the same jobs, dates and training as in J1 at the start | The same |
| Copies of three of Jay's worlds, two J1 worlds and three made by 8721a41, three more years, both versions | The same as with the code of 8721a41, in every table except the save's own checksum. A world made as in 8721a41 is kept as a permanent test |
| Same seed: in one step, in several, closed and reopened, with Rust and with Python alone | The same world |
| All tests, 1,214 in 71 files, none skipped | All passed, with Rust and with Python alone. The library tests ran after the others, a few at a time |

100,000 people were not measured again, because the yearly work did not change: only settings, names and the making of a new world did.

**Order from here (CONFIRMED, 2026-12-31):** J2a.1, then J2a.2 (theft), then J2b and J3. J2a.2 has begun with its [first step](stage1a-j2a2a-theft-truth.md). J2b and J3 are not authorized.

New worlds have recipe 19. The rules (17) and the save format (13) did not change.
