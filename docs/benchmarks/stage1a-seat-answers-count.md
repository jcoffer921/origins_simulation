# The seat, third version: every move gets an answer

**Jay's verdict after playing (2027-01-01): it felt like pressing a button, because nobody took in what he said.** Some options had no fitting reply, and it felt scripted rather than alive. The cause: apart from asking, each kind of move has only two replies, whatever it is about and whoever it is said to. The count did not notice, because "a move with an answer" only meant that something visible followed. This version is kept and not tuned, and its lines are not written. Next: [one conversation, two versions](stage1a-one-conversation.md). What follows was written before he played.

**Result: one of the six reasons is met. The times are still too alike.** Every move gets an answer, nothing gives the truth away, and no way is always right. Nothing was tuned after the count. Jay can play three circles now: `py -3.14 tools/seat_play.py`. The work stops for him.

2027-01-01. Step 1 of [friends, partners, and who knows what](../superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md), section 11, with one changed principle. A test outside the game, marked EXAMPLE. Plain facts only, no lines and no art. It follows Jay's [two stories in chat](../superpowers/specs/2027-01-01-chat-play-tests.md) and the [second count](stage1a-seat-friend-count.md). **Sections 1 and 2 were written before the count was run.**

## 1. The rules

**Chance no longer decides whether something happens, only which answer comes.** Each answer is picked from a table, by the truth, by who they are, and by how you have treated them.

- **Two answers to every move.** In the conversation you see how somebody takes it. On the next evening they show it again: they sit down beside you or far away, bring you a coffee, don't greet you, or send word if they aren't there.
- **What you set off is seen as well.** Somebody you encourage asks the friend out, and the friend answers that: comes alone, brings a third, leaves early or doesn't come.
- **Four truths, drawn for each circle:** the friend feels the same, feels nothing, loves somebody else, or already knows. Earlier they came out of two years or three months of rules. Now a table sets how often each comes.

### Six people

Whoever confided, the friend, and four others. **Five of them have a worry of their own:** rent, a sick father, a broken car, an exam, being new, a quarrel, work in another town, a brother who died. It gets worse by itself and ends by itself, well in about a third. Each can be eased in its own way. **One of them is touched by the two:** they live with the friend, have known both since school, and take a side or are left out.

### Eleven ways to act

| Way | Offered when | What comes of it |
|---|---|---|
| Ask | Always, once about each thing | You learn something. Nothing in the world changes |
| **Dodge:** let it pass, or turn it around | Somebody asks you something | They let it go or notice it, and then find out in their own way. Turned around, they tell you something of their own |
| **Refuse** | Somebody asks you something | They take it well or not, and go on without you |
| Encourage to speak, **or to wait** | Whoever confided, the friend, or somebody with a secret worry | They do it. Twice is pushing |
| Share something of your own | Once with each | They tell you something too, act on it, or understand more than you said |
| **Speak up for somebody** | Two people are at odds | The one you talk to sits down with the other |
| **Help with something real** | You know the worry, and it can be helped | It is over, and everybody can see it |
| Bring together | The two, somebody new, or a quarrel | They meet. Whoever avoids the other feels set up |
| Tell | The friend, or the one it touches | They ask outright, or show that they know. Others may pass it on |
| Apologize or admit | You did something to them, or they ask you | Part of the trust comes back |
| Just be there | Always | Waiting and hurt get easier |

**People come to you with questions,** at most one each evening: whether to say it, whether something is the matter, whether you said anything, whether you knew. Then only what answers the question is offered, and you may also leave it open.

**All numbers are my guesses** (`tools/seat/answers.json`). None is a value of the game.

## 2. What the words mean, and when to stop

**Fixed before the count.** Circles 1 to 300. Another 1,500 only show how much is chance. Every move is made by a player who does everything by lot. The ways are compared by players who always do one thing wherever it is offered, and nothing else.

| # | Reason, from Jay | Met if |
|---|---|---|
| 1 | **A kind of move after which nothing can be seen or heard by the next evening** | The next evening is exactly as it would have been without this move, in more than 5% of its uses. Asking is answered in the conversation itself. Moves on the last evening don't count |
| 2 | **An answer or sign that gives the truth away** | Found in at least 20 circles, and after it one of the four truths is at least 75% likely, or at most a quarter as likely as usual |
| 3 | **A way that is almost always the right one** | At least as good as every other way in closeness, hurt and honesty, each by itself, in more than half of the circles in which the ways don't all end alike. Under 5 points of closeness count as equal |
| 4a | **Too alike: the ways** | More than half of the ways end like doing nothing, in the three figures and in how many of the five worries end well |
| 4b | **Too alike: the times** | More than 25% of the circles are of one kind. There are only 18 kinds: whether the two were seen talking, whether they end near, apart or with a third, and whether one of them blamed you |
| 5 | **Nothing moves when the player does nothing** | Something new happens on fewer than half of the evenings, or something between the two in fewer than two thirds of the circles |

**Also reported, without a limit:** how often a move changes something between the others, and how often it changes how things end.

**Jay's three circles are numbers 9001 to 9003.** Fixed here, before the count. I haven't looked at them.

## 3. The result

| # | Reason | Counted | The other 1,500 | |
|---|---|---|---|---|
| 1 | A move without an answer | The worst is apologizing: 96.0% answered | 97.2% | Not met |
| 2 | Something gives the truth away | Nothing does | Nothing | Not met |
| 3 | A way that is almost always right | The best is "encourage to speak", in 28% | 34% | Not met |
| 4a | The ways end alike | 38% end like doing nothing | 38% | Not met |
| 4b | **The times are too alike** | **The most common kind: 42%** | 49% | **Met** |
| 5 | Nothing moves by itself | Something new on 93% of evenings, between the two in 87% of circles | 92%, 85% | Not met |

### Why the times are alike

**Whatever you try, you soon bring the two to talk.** With the player who does everything by lot, they have been seen talking by evening 4 in 75% of the circles, and in 93% by the end. If you do nothing, it is 46% by the end. Bringing together, a second push, admitting a hint and sometimes telling all lead to the same scene in the parking lot. In your chat it came on evening 3, too, but the interesting part was what people did with it afterwards. **Here too little follows after the talk:** they sit near, apart, or with a third.

**My measure is also coarse on one side:** "blamed you" counts a single cold sign from either of the two. This player refuses and dodges by lot, so he gets one in 92% of circles.

### 1. What each move does

| Way | Uses | Answered by the next evening | Something between the others is different | Something ends differently |
|---|---|---|---|---|
| Bring together | 209 | 100% | 100% | 42% |
| Encourage | 272 | 100% | 92% | 25% |
| Help | 140 | 100% | 87% | **52%** |
| Speak up for somebody | 73 | 99% | 73% | 23% |
| Tell | 168 | 100% | 66% | 46% |
| Dodge | 308 | 98% | 60% | 18% |
| Refuse | 298 | 98% | 59% | 13% |
| Share | 463 | 100% | 35% | 21% |
| Apologize | 150 | 96% | 16% | 10% |
| Be there | 468 | 100% | 16% | 5% |
| Ask | 451 | in the conversation | 0% | 3% |

- **The first column of answers is high because I built it in:** everybody you talk to shows on the next evening how they took it. So look at the fourth column instead. In the second count, telling changed the room in 5%.
- **Asking changes nothing by itself.** The 3% come from what it makes possible: whoever knows a worry can help.
- **In 6% of asks somebody only wants to know why you ask.**

### 2. After each answer and sign

**None of the answers and signs that came up in at least 20 circles gives the truth away.** In the count the friend was asked directly only 14 times, too few to judge. So I asked them in 1,500 circles, as early as they were there:

| The friend says | Cases | The same | Nothing | Somebody else | Already knows | The same, without this answer |
|---|---|---|---|---|---|---|
| Just a friend | 401 | 17% | 35% | 22% | 26% | 31% |
| A joke | 297 | 29% | 27% | 17% | 27% | 27% |
| Talks about something else | 264 | 24% | 17% | 22% | 37% | 28% |
| Must not break | 229 | 34% | 20% | 16% | 30% | 26% |
| Has wondered | 160 | 49% | 24% | 8% | 19% | 25% |
| There may be somebody | 149 | 21% | 15% | 45% | 19% | 28% |

What you see, in the 300. Usually it is 25%, 28%, 24% and 23%:

| Before they talk | Circles | The same | Nothing | Somebody else | Already knows | The same, without it |
|---|---|---|---|---|---|---|
| The friend brings a third | 187 | 25% | 25% | 24% | 26% | 25% |
| The two alone in the booth | 175 | 26% | 32% | 25% | 18% | 24% |
| At the big table with others | 117 | 15% | 28% | 34% | 23% | 32% |
| The friend comes over by themself | 53 | 32% | 26% | 15% | 26% | 23% |
| A kept place, and the friend sits elsewhere | 45 | 18% | 31% | 36% | 16% | 26% |
| The friend leaves early | 38 | 13% | 18% | 26% | 42% | 27% |

| After they talked | Circles | The same | Nothing | Somebody else | Already knows | The same, without it |
|---|---|---|---|---|---|---|
| At the big table with others | 150 | 29% | 25% | 23% | 23% | 21% |
| The two alone in the booth | 134 | 32% | 22% | 22% | 24% | 19% |
| Apart | 115 | 17% | 30% | 25% | 28% | 30% |
| The one who confided stays away | 113 | 24% | 29% | 18% | 29% | 26% |

The full list with every sign comes from the command in section 6. **That also means you won't be told plainly that two people became a couple.** It follows from your rule that every answer must fit two truths. You find out at the end.

### 3. The ways side by side

| Always | Closeness | Still hurt | Honest | Worries that end well, of five | Both still trust you | As good as every other way |
|---|---|---|---|---|---|---|
| Nothing, or only asking | 75.1 | 44% | 45% | 2.3 | 85% | 11% |
| Be there | 76.2 | **10%** | 18% | 2.5 | **99%** | 10% |
| Encourage to speak | 71.8 | 60% | **100%** | 2.5 | 80% | 28% |
| Encourage to wait | 72.2 | **0%** | **0%** | 2.4 | 84% | 0% |
| Bring together | 71.4 | 62% | **100%** | 2.7 | **20%** | 24% |
| Tell | 73.0 | 49% | 71% | 2.3 | **11%** | 24% |
| Share | 73.0 | 53% | 67% | 2.9 | 86% | 19% |
| Speak up | 75.7 | 43% | 51% | 2.5 | 86% | 11% |
| Help | 75.1 | 44% | 45% | **3.0** | 86% | 11% |
| Dodge | 72.1 | 48% | 51% | 2.2 | 74% | 10% |
| Refuse | 72.1 | 48% | 51% | 2.2 | 79% | 10% |
| Apologize | 75.1 | 44% | 45% | 2.3 | 86% | 11% |

**Peace, honesty and trust now pull in different directions.** Encouraging and bringing together both end in honesty, but only one of them keeps their trust. Closeness still hardly moves.

### 4. When you do nothing

| It was never said | An honest no | No clear answer | A couple | Still waiting |
|---|---|---|---|---|
| 34% | 31% | 13% | 13% | 8% |

## 4. To play

```powershell
$env:PYTHONPATH = 'src'
py -3.14 tools/seat_play.py
```

It asks which circle: 1, 2 or 3. Type numbers. First you choose whom to talk to, then what to do. 0 goes back or goes home. Nothing is saved.

**I know nothing about your three.** A program played each of them 40 times to see that they run to the end, and its output was thrown away. What the text looks like I checked on another circle.

**What you may notice,** and I have left as it is:

- More than half of the worries end badly if nobody helps, mostly in the second half. That may feel like too much at once.
- After a talk the evenings get quieter.
- "Speak up for somebody" is offered only when two people are at odds. You did it more freely in chat.

## 5. What I would change, after you have played

**Only if the evenings after the talk feel empty to you, too:** then what follows should be the second half of the story. Somebody asks for a favor the other can't grant, the one it touches moves out, a friend takes a side. It would be new content, not another number. **If you don't miss it, I'd leave 4b alone.** You judge this time, not the count.

## 6. What was built, and how it was checked

| File | What |
|---|---|
| `tools/seat_answers.py`, `tools/seat/answers.json` | The rules, their tables and the plain facts |
| `tools/seat_play.py` | The text version |
| `tools/seat_answers_count.py` | The count: `py -3.14 tools/seat_answers_count.py 14`. Number of lines: `lines 14` |
| `tests/test_seat_answers.py` | 14 tests |

- **Before the count I looked at 400 practice circles twice.** The first time, reasons 1, 2, 3 and 4b were met. I then corrected what contradicted your design: helped and encouraged people didn't always show it, a walk ruled out two truths, sitting apart ruled out a couple, and hurt healed so fast that pushing early was always best. **The second time only 4b was met, and I changed nothing for it.** You should know that these corrections also moved the results, so the count is a fair check of the finished rules, but not proof that the first idea worked.
- **I made 4a stricter before the count.** As first written it could never be met.
- **A test found a real fault before the count:** whoever you had asked about their worry no longer came to you with it. So asking had changed something.
- **Fixed before the count:** rules, tables, meanings and the numbers of your circles. Their checksums were the same after it.
- **The first two versions are kept.** Engine, worlds and the game are unchanged. The full suite passes on both versions: 1,390 tests in 80 files each, none skipped (2027-01-01).
