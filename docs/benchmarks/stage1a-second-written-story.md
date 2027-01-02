# A second written story

**Status: built, checked and played twice by Jay (2027-01-02, section 5). He would play again.** E5, her last Thanksgiving, as plain text outside the game. Every line is marked EXAMPLE, and none is approved.

**This report gives nothing of the story away.** The fact sheet, the lines and the paths to each ending are in `tools/talk/`, in files marked SPOILER and in `thanksgiving.py`. Jay doesn't open that folder before he has played.

```powershell
$env:PYTHONPATH = 'src'
py -3.14 tools/talk_story.py
```

It ends with the same four questions as the first story. The answers stay on his computer, in `bench-results/talk/`.

## 1. What was asked, and what is there

| Asked | There |
|---|---|
| Two meetings with her, one with her family between | Three meetings, in that order |
| At least one unkind choice at most places, with a real answer and a cost | At all 35 places. None is marked as unkind |
| At least four clearly different endings | 9 |
| What happened is fixed, how it ends is not | The last page shows both: what was fixed, and what followed from the player. No score |
| Replies written for one choice, and memory | Yes. What was said in the first two meetings changes the third |

## 2. The figures

| | |
|---|---|
| **Lines in all** | **307** |
| Replies | 124 |
| Openings that depend on what came before | 20 |
| What the player can say | 123 |
| Scenes, endings, and what followed | 3, 9 and 28 |
| **Different replies in one play** | **10 to 15 of the 124,** nearly always 13 or 14, plus two of the openings |
| **Possible paths** | **11,807,532** |

**Paths to each ending,** most common first, without their names:

| Ending | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Share of paths | 27.4% | 14.6% | 13.7% | 9.5% | 9.0% | 9.0% | 7.9% | 7.9% | 1.1% |
| Paths | 3,236,760 | 1,726,920 | 1,618,380 | 1,119,744 | 1,057,536 | 1,057,536 | 933,120 | 933,120 | 124,416 |

These are shares of all paths, not chances: people don't choose at random.

**Cost:** 307 lines against 191 for the first story, because there are three meetings and two people to talk to. One play shows about a tenth of the replies.

## 3. How it was checked

`py -3.14 tools/talk_story.py check` follows every path in about seven seconds. `tests/test_talk_story.py` repeats it.

- **Every line and every ending can be reached,** and there are always at least three choices.
- **No contradiction was found in what the player knows:** on no path does the player use one of 18 key names and facts before it has come up. Since his play, the same holds for every name the telling uses.
- **Who knows what fits every ending.**
- **Nothing of the counting is ever shown** to the player.

**What the program can't see.** It checks marks and key words, not meaning. So I also read 34 whole plays, one for each way the story's turns and endings combine. That turned up several awkward or contradictory spots, all corrected. Millions of paths are unread, and I wrote the lines myself, so a second reader may still find something.

## 4. What only playing can tell

- Whether it asks something else of the player than the first story did.
- Whether the unkind choices are ones a player really wants to take.
- **Stop if** Jay wouldn't play a third ([plan](../superpowers/specs/2027-01-02-a-few-written-people.md#7-steps)).

## 5. Jay's play test (2027-01-02)

| Question | His answer |
|---|---|
| Did they take in what you said? | "think i made them mad" |
| Did you want to know more about them? | yes |
| Was there a reply that broke it? | nope |
| Would you talk to them again? | yes |

- **The unkind choices were used.** He took several, and noticed what they did to the people. His ending followed from them.
- **Seen in his play:** the story uses the main person's first name before anybody has said it. My check looked for 17 key words, and that name wasn't one of them. **Corrected the same day:** the name is now said at the very beginning. The check covers it, and found one more name used too early, which is corrected too. The figures above haven't changed.
- **He said that he would play again,** and did so the same day.

**The second play,** with the corrected names: yes, yes, no, yes. Nothing broke it. He reached another ending, and only 2 of the 13 replies were the same as in the first play. He already knew the secret and still wanted to know more about them.

This is two plays by one person, of two endings out of nine.

Casting, the plaque, the engine and the game are untouched, and nothing was done with the model. E7 followed as the [third story](stage1a-third-written-story.md).
