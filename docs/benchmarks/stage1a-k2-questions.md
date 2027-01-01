# Stage 1A: questions in the diner (K2)

2027-01-01. Three new theft cases in the painted diner, with questions that follow from what people tell you. **Built as a test outside the game (4d95ae8) and played by Jay (told on 2027-01-01):** some improvement, but cases 2 and 3 were essentially the same. The culprit lied about where they were, lied again when questioned, and checking with one other person was enough. **The gate is not met, and theft stops here (CONFIRMED, Jay, 2027-01-01).** The test stays. [What was learned, with figures](../superpowers/specs/2026-12-31-case-kinds-and-questions.md#10-what-was-learned). The [design](../superpowers/specs/2026-12-31-case-kinds-and-questions.md) is his, and so are all 92 [lines](../superpowers/specs/2027-01-01-theft-follow-up-lines.md).

**This report gives nothing about the three cases away.** Their answers are in [a separate file](stage1a-k2-questions-SPOILER.md). Do not open it before playing.

## Start it

```powershell
py -3.14 tools/diner_questions.py
```

Then open http://127.0.0.1:8036/ in Edge or Chrome. It first makes the worlds, which took 9 seconds with the Rust part and 13 without it here. Ctrl+C ends it. Starting it again begins with the first case, and the cases are always the same. The first three cases are as they were: `py -3.14 tools/diner_cases.py`.

**The question for Jay:** are at least two of the three about as interesting as the pottery studio? If not, theft stops here.

**Two of the three are harder than usual.** They can't be solved from everybody's first answer. Only about one case in five is like that, so don't take them for the average.

## How to play

| To | Do |
|---|---|
| Ask somebody | Click them, or stand beside them and press E. Then choose a question |
| Hold a statement against them | "Hold somebody's statement against them", then the quarter of an hour, then whose statement |
| Ask what follows from what you heard | At most three such questions, newest first. Older ones are under "Earlier ones" |
| Ask somebody who isn't in the room | Notebook (N), at the bottom |
| Name somebody | The button at the top right, once for each case |

- **Any statement can be held against any other,** also one that fits. The game never says which ones don't.
- **If somebody changes their story,** it gets its own row under the first one.
- **If the thing came back,** the case card says so, and the notebook has a second table for that hour.
- **The recap** explains every lie, the harmless one with its real reason, and which questions could have settled the case.

## How the cases were chosen

Worlds from seed 301 on, ten years each, with today's rules. Each case is the newest that fits, from the first world that has one, and all three come from different worlds. A draw settled their order. Nobody chose or improved them.

## Does a reaction give the thief away?

How often naming one of those who react like this is right. Provable cases in 23 worlds, **not** the three above:

| They … | Right | Random guess |
|---|---|---|
| give in | **90%** | 15% |
| leave out the hour it came back | **44%** | 16% |
| stand by their story | 12% | 15% |
| were seen putting something away | 3% | 14% |

**Two of the four say too much, above all giving in.** The design wants none to be better than a guess. My K1 report said giving in tells nothing, and that was wrong. If the thief gave in less often and innocent liars more often (25 and 75%), it would be right 65% of the time. I changed nothing, because that value is Jay's. [More figures](stage1a-k1-harmless-lies.md#4-naming-by-the-reaction-alone).

## What I decided myself

- **Who was with them is noted as soon as somebody changes their story.** The reason comes with "Why didn't you say so?". Only if it was a private talk can you then ask the other person about it.
- **A changed story can be questioned too,** like any other.
- **Whoever worked only when the thing came back** can be asked about that hour from the start. They are in the notebook, not in the room.
- **Two more rules are told at the start,** beside Jay's: "Whoever lies does so about one quarter of an hour only. All else that people say is true, but some will not talk." And if the thing came back: "Nobody lies about the hour in which it came back, but some leave it out. Whoever took it was working then, and was alone with its place again." Without them a case can't be worked out for certain. The labels on buttons and in the notebook are mine too.
- **Somebody who won't talk** says so to every question, also about a talk, something put away or a sale.
- **A case that only its buyer's word can settle** also counts as one that the first answers can't solve.

## Checks

| Check | Result |
|---|---|
| Nothing unasked reaches the browser: page, data, links, errors, order | True |
| Another thief in a copy | The same questions, until an answer differs |
| Each case asked through in four orders, three of them random | Every question gets the same answer |
| Every spoken fact beside the save | True, except what the thief and the innocent liar lie about |
| Each of Jay's three cases | One answer, with at most 12 questions |
| 126 other cases, solved from the notebook alone | One answer each, with at most 12 questions |
| The choice of the three, worked out a second way | The same three |
| The 92 lines | The approved ones, word for word |
| Playing | Changes nothing in any world |
| The first three cases | The same, compared with their saved spoiler file |
| In a real browser | Asking, holding a statement, both tables, older questions, the recap, a small screen |
| All tests, with Rust and with Python alone | 1,343 each, all passed, none skipped |
