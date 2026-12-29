# Births, deaths and public numbers

2026-12-28, built on Jay's order of that day, from 9a62323. **Accepted by him the same day (a317044), after one fix to a test (section 4).** Two jobs that births need first. **No births or deaths happen in ordinary worlds yet:** everything here was tested with births and deaths by command.

## In short

- **250 births and 250 deaths add about 0.5 s to a quarter at 100,000 people,** with and without Rust. Before, they added about 80 s. Work would have stopped above 1 s.
- **Worlds without births or deaths are identical to those of the starting commit.**
- **A death ends a person's working life at once,** and their post is advertised.
- **People and posts have public numbers that follow no order.** Bookmarks and answers saved earlier still lead to the same people.
- 851 tests pass in each version.

## 1. Time

One quarter at 100,000 people, seed 2026, one run each, in seconds.

| In the quarter | Before, Rust | Before, Python | **Now, Rust** | **Now, Python** |
|---|---|---|---|---|
| Neither | 2.35 | 3.46 | **1.86** | **3.31** |
| 125 deaths | 23.19 | 25.98 | **2.49** | **3.93** |
| 250 deaths | 40.79 | 42.64 | **2.46** | **4.02** |
| 250 births | 41.36 | 43.11 | **2.14** | **3.58** |
| **250 of each** | 80.59 | 85.07 | **2.39** | **3.83** |
| **Added by 250 of each** | 78 | 82 | **0.53** | **0.52** |

- **The aim was about 0.5 s.** Earlier runs of the same code added 0.39 and 0.56 s with Rust, and 0.72 and 0.83 s in Python. So single runs vary by about 0.2 s, and Python can be somewhat above the aim. None came near 1 s.
- **"Neither" differs between before and now because the computer was slower then.** That code did not get faster.
- Part of the added time is real: posts of people who died are advertised and filled.
- With 250 of each, 249 children were born. One parent who was expecting died, a case whose rule is not built ([W-006](../worldbuilding.md)).
- Before, every run with deaths failed the save check ("someone looking for work has no date to look again"). Now all are sound.

| More for 250 of each | Rust | Python |
|---|---|---|
| Most memory used | +15 MB (213 to 228) | +6 MB (229 to 235) |
| Save size | +0.56 MB | +0.56 MB |

**At 2,000 people,** with 20 births and 22 deaths a year for ten years in three worlds: 0.04 to 0.06 s more a year in either version, and 0.02 MB.

## 2. How

- **Each command says what it changed:** which people, vacancies and posts. Only that is read again. A command that says nothing counts as having changed everything, which is slow but never wrong.
- Written in Python first, then in Rust. No new rule moved to Rust: the existing part only learned to forget single people, vacancies and posts.
- What is remembered about how people feel is kept in the same way.

**What a death does to work** ([N-016](../npc-system.md)):

| The person | What happens in that second |
|---|---|
| Works | The job ends, and the post is advertised, unless it was about to end or the workplace is closing |
| Is looking | The search ends |
| Has applied | Those applications end, and no employer considers them |
| Holds an offer | It ends, and the employer goes on to others |
| Has accepted a job | It ends, and that vacancy is open again |

The page shows a death and its cause, and no "Left job" beside it.

## 3. What changed in page addresses

| | Before | Now |
|---|---|---|
| A person's page | `/w/NAME/p/5` | `/w/NAME/p/29535330876`: up to eleven digits, in no order |
| An old address, such as `/p/5` | That person | The ordinary "not found", the same as for a number nobody has |
| Events and small moments | A code made partly from the person's number | The same kind of code, made from the public number. **Every one changed once** |
| Job notices | The post's number and a count | A public number and the same count |
| Lists of people | In the order they were created | By family name, then first name |
| Household | In that order too | Oldest first |
| Bookmarks | In that order too | By name |
| Someone without a name | "Person 5" | "Person" and their public number |
| A copy of a world | The same addresses | Its own numbers, because it is a save of its own |

**A browser favorite to a page of a person or moment no longer works.** Find the person by name instead.

**Bookmarks and answers.** The files keep their form and were not converted. Files written by the starting commit were opened with the new code: 4 bookmarks and 6 answers led to the same people and moments, and looking did not change the files.

**Two safeguards were added:** both files are written whole or not at all, and one that cannot be read is kept under another name, never written over. The page then says that bookmarks could not be read.

## 4. Checks

| Check | Result |
|---|---|
| All tests | 851 pass in Python and 851 with Rust, none skipped |
| Ordinary worlds against 9a62323 | Identical: seeds 11, 12 and 13, 2,000 people, ten years; and 100,000 people for a quarter. Both versions |
| Births and deaths, both versions | One world when skipped, stepped, saved at other intervals, closed and reopened, or killed while saving and carried on by either version |
| Against a world that reads everything again | The same. After every command, what was kept is compared with the save, field by field |
| Prepared cases | All of the [plan](../superpowers/specs/2026-12-26-births-deaths-memory.md): looking, applied, holding an offer, accepted, working, starting that same second, two deaths in one second, a birth and a death in one household, a restoration on the same page. Also: a post that ends soon, retired, waiting for training, the end of a restoration window |
| Would the check notice? | Yes. Each thing a command must name was left out in turn, and a test failed each time. This was done before one last repair, after which all tests were run again |
| Order of creation, birth or new posts | Not found in any page, address, list, count or error |
| In a real browser | All 52 steps pass |

**Two checks in the browser tool had to change, not the pages.** A copy has other numbers, so it now recognizes the person by name. And it searched Fairmont for the first family name on the list, which now is one that only Oakridge has.

**A test that failed by chance (found by Jay, fixed on 2026-12-28).** `test_whoever_was_born_has_no_number_that_tells` compared only 9 pairs of 30 people, with the save's random key. With 4,000 random keys it failed 27% of the time. It now compares all 435 pairs, which failed for none of 4,000 keys, and uses fixed keys. The numbers themselves were never at fault. **Other tests:** the 18 test files that read pages or numbers were run ten times each, and none failed. Ten runs find a test that often fails by chance, not one that fails once in a hundred.

## 5. Limits

- **The save file still holds the internal numbers.** Any program on this computer can read them. That was accepted for the prototype.
- **A portrait is still drawn from the internal number and the world's seed.** Nobody can read the number from a face, but someone who has the game's code and the seed could test guesses.
- **What a restored person gets back is still OPEN** (N-016). With a restoration on the page where the death happened, the result could depend on how often the world is saved. No restoration exists in the prototype outside tests.
- **An unborn child of someone who dies** is still marked `needs_canon_review`, and a second conception during a pregnancy is still possible. Both must be settled before births ([families design](../superpowers/specs/2026-12-28-families-part-1.md), section 1).
- Times are single runs of one world on one computer.

## 6. To repeat it

```powershell
$env:PYTHONPATH = 'src'
py -3.14 tools/m2b_first_step.py bases <empty folder>
py -3.14 tools/m2b_first_step.py lives <same folder>
py -3.14 tools/run_tests.py 8
py -3.14 tools/browser_acceptance.py <another empty folder>
```
