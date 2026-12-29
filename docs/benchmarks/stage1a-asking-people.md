# Stage 1A: asking people about a public moment

2026-12-28. **Built on Jay's order of that day, from the [proposal](../superpowers/specs/2026-12-28-asking-people.md), first version only. Accepted by him the same day (9a62323).** **His play test:** only slightly more interesting. It still feels like reading. Answers are vague and repetitive, and lead nowhere. The game needs a mystery the player can solve. It works in worlds already made. No rule of the world changed, and nothing moved to Rust.

- 64% of questions get a real answer, 25% a true but empty one and 11% a refusal.
- **Six questions a year bring about four real answers.**
- A world where many questions were asked is identical to one where none were.
- Time stays within the limit of 0.2 s, but without Rust it came close on a slow day (section 4).

## 1. Ten questions from one world

**The rule was written before any answer in that world was read.** World 2612 after ten years, with everything that can be asked about that day, in the order of the moments' addresses, which says nothing about them. First three moments where "What was it about?" is offered, then the next four arguments, then the first three apologies. In an argument, the last digit of the address decides which of the two is asked. Anyone under 13 is passed over.

| # | What the player reads | Question | Answer | What they really thought |
|---|---|---|---|---|
| 1 | Minh Rios and Gavin Gomez raised their voices at each other at Oakridge Trading 2. | What was it about? | Minh: "It was over a game." | About a game. Blames Gavin |
| 2 | Fiona Jackson raised her voice across the table. Holly Allen put down her cup and said nothing. | What was it about? | Holly: "That's a fair question." | About noise or space. Blames Fiona. **Held back** |
| 3 | Anh Butler spoke sharply to Alice Butler, loud enough to be heard from the street. Alice kept quiet. | What was it about? | Alice: "Mine or yours. That's what it came down to." | About whose turn it was. Blames Anh |
| 4 | Hayden Zhao drew the chair closer to his table. Brent Haddad pulled it back and said "That one's in use." | Who was in the wrong? | Hayden: "That one's on me." | Blames himself |
| 5 | Alfred Mazur drew the chair closer to his table. Alexander Banerjee pulled it back and said "That one's in use." | Who was in the wrong? | Alexander: "I'd rather not talk about it." | Thinks it was his own fault. **Refused** |
| 6 | Janelle Rosario raised her voice across the table. Leslie Rosario put down his cup and said nothing. | Who was in the wrong? | Janelle: "If you want my answer: Leslie." | Blames Leslie |
| 7 | "I'm talking to you," Milan Delgado said, loud enough for the next table. Audrey Delgado looked at the menu. | Who was in the wrong? | Milan: "Well, you know how these things go." | Blames Audrey. **Held back** |
| 8 | Veronica Dawson said "I'm sorry" to Alice Ricci outside Oakridge Services 1. | Did you accept the apology? | Alice: "Yes, I accepted her apology." | Accepted it |
| 9 | Kai Butler apologized to Miriam Berger and offered another try with the footbag. | Did you accept the apology? | Miriam: "Yes. I accepted it." | Accepted it |
| 10 | Veronica Cooper said "I'm sorry" to Phyllis Cooper at Millbrook Kitchen 1. | Did you accept the apology? | Phyllis: "No, I didn't." | Did not accept it |

## 2. Six worlds

Seeds 21 to 26, 2,000 people, ten years. Every question that could be asked at the end of each year, 31,830 in all. In brackets, the lowest and highest world.

| Question | Tell | Hold back | Refuse |
|---|---|---|---|
| Starting shares (Jay) | 65% | 25% | 10% |
| **All** | **64.1%** (63.4 to 65.3) | **24.8%** (24.3 to 25.6) | **11.1%** (10.3 to 12.1) |
| What was it about? | 63.8% | 25.1% | 11.1% |
| Who was in the wrong? | 64.2% | 24.6% | 11.3% |
| Did you accept the apology? | 64.5% | 25.3% | 10.3% |

Refusals are slightly above 10% because arguments that left someone resentful raise them.

**What six questions a year bring.** These players follow people drawn at random, and at the end of each year ask about their moments, newest first: who was in the wrong, or whether the apology was accepted, then what it was about. They stop asking anyone who refuses.

| | Follows 20 people | Follows 40 people |
|---|---|---|
| Questions asked a year | 5.3 | 5.9 |
| Real answers a year | 3.5 | 3.9 |
| Years with all six used | 75% | 97% |
| Real answers when all six are used | 4.0 | 3.9 |
| Of those years, with two or fewer | 11% | 11% |

So a player who follows 20 people runs out in three years of four. Six makes them choose, as intended.

## 3. Checks

All 809 tests pass in both versions, 50 of them new. They cover each test in section 7 of the proposal and Jay's four:

| Check | Result |
|---|---|
| A world with many questions beside one with none: stepped, skipped, reopened, in both versions | Identical. The save file is the same byte for byte after asking |
| An earlier date, a reload or a second press | Never a second question or another answer |
| Changed or invented addresses, and invented questions | The same page as for a private moment |
| A damaged, foreign or missing player's file | The world opens, what can be read is still shown, and the old file is kept under another name |
| Ten more years, with the player's file deleted | The same answers |
| Every private record removed from a world | Every page is the same, those of the moments included |
| Worlds made with a0980d4, and before arguments had subjects | Both work. The second never offers "What was it about?" |

**One leak was stopped on the way.** The link first read what kind of act the world had saved. An older privacy test caught it. The link now goes by the words of the line alone.

## 4. Time

A person's page after ten years needs 0.4 ms to read their moments, and the page of a moment 1 ms.

Added by social life for each year at 2,000 people, with the 24 new lines. Medians of three runs for each of three worlds:

| | Limit | Last time (4b25ba3) | Now |
|---|---|---|---|
| **Without Rust** | 0.2 s | 0.157 to 0.168 s | **0.179 to 0.199 s** |
| **With Rust** | 0.2 s | 0.072 to 0.076 s | **0.070 to 0.083 s** |

**The new lines are not the cause.** The computer was slower: its reference run took 12.9 s, against 11.2 s last time. Timed in turn with the older version, without Rust:

| World | 4b25ba3 | Now |
|---|---|---|
| 21 | 0.196 s | 0.188 s |
| 22 | 0.199 s | 0.188 s |
| 23 | 0.194 s | 0.196 s |

**The limit is met, but two of the nine single runs without Rust reached it (0.200 and 0.219 s).** On such a day nothing is left for Part 2 without Rust.

## 5. What was unclear, and what was chosen

| Unclear in the proposal | Chosen |
|---|---|
| How strongly personality moves the shares | A trait doubles its option: Outgoing for telling, Reserved and Diplomatic for holding back, Stubborn for refusing. Never more than ×3 |
| When a moment "left them resentful" | If it added 10 or more, true of 42% of people in arguments. Refusing is then ×1.4. Someone whose resentment is already at its highest gains none, so it does not count for them |
| What the twelve months are counted from | The world's present date, day by day |
| The link once there is an answer | It reads "What they said" and stays for good. After twelve months only what was said is shown |
| The person who apologized | The page says "There is nothing to ask them about this." |
| A question to someone who has just refused, from a page still open | Nothing is spent, and the refusal is shown |
| A page left open into a new year | The question is refused with a message and not spent |
| A copy of a world | It takes the answers along, and those already spent this year |
| Changing the numbers later | They reach every world after a restart. Answers already given stay as they are |
| Two identical moments on one day | The page says which number this is |

The numbers are in `config/prototype-values.json` under `asking`. The words are in `src/origin/world/answers.toml`.

## 6. To repeat it

```powershell
$env:PYTHONPATH = 'src'
py -3.14 tools/social_report.py asking <empty folder>
py -3.14 tools/run_tests.py 8
```
