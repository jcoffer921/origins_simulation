# Stage 1A: theft in real places, the playable case (J2a.2b)

2026-12-31. Three cases the simulation made itself, to play in a painted diner. The [design](../superpowers/specs/2026-12-31-j2a2-theft-in-real-places.md) is Jay's, version 1.3. **His verdict (2027-01-01): not enough to investigate yet.** Step K2 is the answer to that, and the gate now applies to its [three new cases](stage1a-k2-questions.md). These three stay playable as they are. It is a test outside the game: no page of the game shows a theft, and nothing is saved in any world.

**This report gives nothing about the three cases away.** Their answers are in [a separate file](stage1a-j2a2b-playable-case-SPOILER.md). Do not open it before playing.

## Start it

```powershell
py -3.14 tools/diner_cases.py
```

Then open http://127.0.0.1:8035/ in Edge or Chrome. It first makes the worlds, which took 7 seconds here with the Rust part and 11 without it. Ctrl+C ends it. Starting it again begins with the first case, and the cases are always the same.

| To | Do |
|---|---|
| Walk | WASD or the arrows, or click a spot |
| Ask somebody | Click them, or stand beside them and press E |
| Read the notebook | N |
| See the room closer, or whole | Mouse wheel |
| Name somebody | The button at the top right. Once for each case |

**The question was:** are at least two of the three about as interesting as the pottery studio? If not, the design says to stop here and go on to J2b.

## The two small changes to theft

For new worlds only. The owner of a stolen thing always talks, and is never the one who later sees it with its buyer. Seeds 31 to 33 and 101 to 120, ten years each:

| | Before (aef3137) | **Now** | Now, certain (100%) |
|---|---|---|---|
| Thefts a year | 1.70 | **1.70** | 5.90 |
| Noticed | 1.56 | **1.56** | 5.38 |
| **Provable cases a year** | 0.94 (0.4 to 1.6) | **0.95** (0.5 to 1.6) | 3.39 (2.1 to 5.0) |
| Noticed thefts that can be proven | 61% | **61%** | 63% |
| Items for each money theft | 1.7 | **1.7** | 1.4 |
| Provable: items | 69% of 226 | **69% of 226** | 69% of 721 |
| Provable: money | 47% of 132 | **47% of 132** | 55% of 516 |
| Worlds without one provable case | 0 of 23 | **0 of 23** | 0 of 23 |

- **Every provable case still has exactly one answer.** All 999 in both columns were also solved by trying every possible story.
- **Worlds of aef3137 and older go on exactly as before.** Eighteen of them lived three more years in both versions, beside the code of their time. Only the rule number on each event and the save's own checksum differ.
- New worlds have recipe 22 and rules 20.
- **The count in the last report is corrected:** 392 thefts, not 390, and 1,358 instead of 1,356 in the column with certain thefts. No other figure there changes.

## What the browser is given

| When | What |
|---|---|
| At the start | The diner, the date and hour, what is missing and whose it is, where it was kept, last seen, first missed, and who worked that day |
| After asking somebody | Their answer, and their row in the notebook |
| After somebody names a buyer | The buyer's name, and that they can be asked |
| After naming somebody | The recap |

Who did it, the true rooms, the reason and every answer not yet asked for stay on the Python side. An error says the same for a buyer nobody has named as for a person who does not exist.

## Checks

| Check | Result |
|---|---|
| Every spoken fact and notebook cell beside the save, 20 worlds | True, except the thief's one quarter |
| Every blank in all 64 lines, for every thing that can be taken, a person's or the diner's | Filled in correctly |
| Every provable diner case of those worlds, solved from the notebook alone | One answer each time, the thief |
| The thief swapped in a copy, before anybody is asked | The same page |
| A case played to the end | The world's file does not change |
| The rule for choosing the cases, counted again in another way in other worlds | The same worlds and the same thefts |
| Walking to all five rooms, also with somebody on every standing place | Always gets there |
| Walking from thousands of places in eight directions | Never through furniture or walls |
| In front of and behind ten things, walls, doors and a lamp | Drawn correctly |
| People on duty | No two overlap, and nobody blocks a doorway |
| A whole case in the browser with the mouse and the keyboard | Works, and goes on to the next |
| Something loaded from elsewhere | Nothing |
| The library, which shares its figures with the diner | All its tests pass |
| **All tests, 1,294 in 74 files, none skipped** | All passed, with Rust and with Python alone |

I broke the rules on purpose in five ways, for example an honest thief and a buyer shown too early. A test caught each one.

## What I decided myself

1. **The owner's name is shown at the start.** The request says "whether it belongs to somebody".
2. **You ask on a day 15 days after the theft.** The page says "Today is ...", so that weekdays in the answers make sense.
3. **The buyer is asked from the notebook.** They did not work there that day, so they do not stand in the room.
4. **First names in the notebook.** Full names if two people share one, and always for a buyer.
5. **Times have no AM or PM when spoken,** but they do on the page.
6. **The doors are painted shut in the picture.** The page shows them open, with a dark floor behind, so that you can see where to walk.
7. **The hanging lamps cover whoever walks behind them.** When too much of you is hidden, an outline appears, as in the library.
8. **Managers stand in the office, cooks in the kitchen, and the others mostly at the front.** With many food service workers the front gets full and the back rooms stay empty.
9. **The words of the recap are mine.** They are facts from the save, not dialogue. Everything people say is from the approved lines.
10. **A case can be read again after the recap, but nobody can be asked any more.**
11. **The code that draws a person moved to a file of its own,** so that the library and the diner share it. Nothing about the library looks different.

## What to know

- **Two people of the same age and work can look alike,** because the figures have only a few jackets. Names appear when you stand beside somebody.
- **Your own figure wears the yellow hoodie,** and some residents wear yellow too.
- **The page is made for a computer screen.** I checked it at 1920 × 1080.

**Not built, as ordered:** consequences of naming, cases inside the game, customers, shops, other rooms, people who walk around, innocent people who lie, and new lines.
