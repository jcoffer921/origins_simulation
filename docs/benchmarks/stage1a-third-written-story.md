# A third written story

**Status: built, checked and played once by Jay (2027-01-02, section 5). Weaker than the second story in one point: he wasn't sure that they took in what he said. Reworked the same day at his order (section 6). He doesn't want to replay it now.** E7, two old friends at opposite ends of the diner, as plain text outside the game. Every line is marked EXAMPLE, and none is approved.

**This report gives nothing of the story away.** The fact sheet, the lines and the paths to each ending are in `tools/talk/` (`FRIENDS-SPOILER.md`, `friends.py`, `FRIENDS-PATHS-SPOILER.txt`). Jay doesn't open them before he has played.

```powershell
$env:PYTHONPATH = 'src'
py -3.14 tools/talk_friends.py
```

It ends with the same four questions as the other stories. The answers stay on his computer, in `bench-results/talk/`.

## 1. What is new in it

The player stands between two people. What they say at one end of the counter can reach the other, and both remember it. As in the [second story](stage1a-second-written-story.md), what happened is fixed beforehand, and how it ends follows from the player. No page scores anything.

## 2. The figures

| | This story | The second |
|---|---|---|
| **Lines in all** | **342** | 307 |
| Replies | 110 | 124 |
| Openings and endings that depend on the past, and scenes | 59 | 23 |
| What the player can say | 110 | 123 |
| Endings | **18** | 9 |
| What followed | 45 | 28 |
| Choices in one play | 12 to 15 | 10 to 15 |
| Possible paths | 24,948,000 | 11,807,532 |

- **All 27 places** offer at least three choices, and at least one that isn't kind, with a reply of its own.
- **Share of paths for each ending,** most common first: 10.7%, 10.7%, 10.5%, 10.3%, 7.9%, 7.3%, 7.1%, 5.3%, 4.3%, 3.6%, 3.5%, 3.5%, 3.3%, 3.3%, 3.3%, 2.3%, 2.3%, 0.9%. These are shares of paths, not chances.

## 3. How it was checked

`py -3.14 tools/talk_friends.py check` follows every path in under ten seconds, and `tests/test_talk_friends.py` repeats it.

- Every line and every ending can be reached.
- No path was found on which the player uses one of 16 key words, or the telling uses a name, before it has come up.
- Who knows what fits every ending.
- Nothing of the counting is ever shown.

**Before his play I also read about 35 plays, whole or from the second meeting on,** at least one for each ending. One closing line said that the player hadn't known something they had been told. It is corrected, and a test now covers it.

**What this can't show:** the program checks marks and key words, not meaning, and I wrote the lines myself. A second reader may still find something.

## 4. What only playing can tell

- Does it ask something else of the player than the first two stories did?
- Is it clear at every moment who knows what?
- Are both people equally interesting, or does one of them win?

## 5. Jay's play test (2027-01-02)

| Question | His answer |
|---|---|
| Did they take in what you said? | "partially? not sure" |
| Did you want to know more about them? | yes |
| Was there a reply that broke it? | no |
| Would you talk to them again? | yes |

**What I see in his play** (my reading, he hasn't confirmed it):

- **The ending passed over the most important thing he had brought about.** It would have come out the same without it.
- **One long speech is the same whatever was said just before it.** It doesn't take up his choice.
- **A message he offered to carry is delivered off the page.** He is only told later that he did it.
- **Something he told one of them comes back as a single sentence,** and nothing follows from it.

The replies themselves answer each choice. The joints between them don't always. My check asks whether a line can be true on a path, not whether it takes up what was just said. **For every later story:** read each joint and each ending against the last choices that lead to it.

## 6. Reworked (2027-01-02)

At his order, with the same people and the same truth. Section 2 has the new figures; he played the version with 309 lines.

- **Every ending takes up what the player brought about,** and a test compares each ending with and without it.
- **The long speech begins with what was just said,** in four versions.
- **The message is delivered by the player,** and can be kept back.
- **What he told one of them can now lead to an ending of its own.**

I replayed his own choices on the new version and read that play. The other new lines are checked by the program and were not read play by play. **He hasn't judged the new version.**

Casting, the plaque, the engine and the game are untouched, and nothing was done with the model.
