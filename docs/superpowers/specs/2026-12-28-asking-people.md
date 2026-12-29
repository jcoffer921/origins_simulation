# Asking people about a public moment: proposal

2026-12-28. **A proposal for Jay's review. Nothing is built, and no code is authorized.** Everything is PROPOSED unless marked CONFIRMED. Counts come from one saved world of 2,000 people over ten years (seed 2612, made with step 4). Its lines are saved, but it has no argument subjects yet.

## In short

- The player opens a small moment, chooses one of the people in it and asks one question.
- The first version has three questions: **What was it about? Who was in the wrong? Did you accept the apology?**
- That person tells, holds back or refuses. Nobody lies.
- The player has **six questions a year**, for moments of the past twelve months.
- It needs about 52 short lines. It adds nothing to the world's save and no time to a skip.
- **One conflict needs Jay's decision first:** two accepted rules say that feelings and reasons are never shown (section 8, question 1).

## 1. Decided (CONFIRMED, Jay, 2026-12-28)

- The prototype needs something for the player to do, not only more to read. The first small player action to try is asking people about public moments they were part of.
- In the first version nobody remembers being asked, and asking changes nothing in the world.
- The order is in the [Stage 1A design](2026-12-24-stage1a-ordinary-life-design.md), section 8. Each step still needs its own authorization.

Jay's order also set these rules for the design:

- Only a public moment the player can already see, and only the people who were in it.
- An answer comes from that person's own saved side and what they could know. No motive or event is invented.
- The engine decides whether someone tells, holds back or refuses, from their traits and feelings.
- A refusal or a vague answer never reveals that something private exists.
- The same question gives the same answer, also after reopening the save.
- A world where the player asked is identical to one where they did not.
- No AI model. Jay approves every line of dialogue.

## 2. What the player sees and clicks

1. Arguments and apologies on a person's page, and in the bookmark summary, get a link: **Ask about this**.
2. It opens a page for that moment: the date, the line and the place, as already shown, and the people in it.
3. Under each person are the questions they can be asked. Beside them: "4 questions left in 2027".
4. A click asks. The answer appears there in the person's own words and stays there. Both people's pages link to it.
5. Someone who refuses will not talk about that moment at all, so their other question goes away.

An answer is always shown as what that person said, never as a fact: "Jackie Hayes said: …".

The link depends only on the kind of moment, its date and the people's ages, all of which the page already shows. **It never depends on whether there is an answer.**

### Three exchanges

The moments and what each person thought come from the saved world. The answers are drafts, not approved lines, and who tells or refuses is made up here.

**EXAMPLE 1: the accounts agree.** Outside Millbrook Kitchen 3, 2026.

> Sasha Mitchell and Alex Flanagan talked over each other about whose turn it was to carry the box.

| Question | Asked | Answer |
|---|---|---|
| Who was in the wrong? | Sasha | "Alex was, if you ask me." |
| Who was in the wrong? | Alex | "I was. I can admit that." |

**EXAMPLE 2: the accounts differ.** At Millbrook Kitchen 2, 2026.

> "I'm using that," Jackie Hayes told James Kang, reaching for the salt. "So am I," James replied.

| Question | Asked | Answer |
|---|---|---|
| Who was in the wrong? | Jackie | "James was. I'd say so again." |
| Who was in the wrong? | James | "Not me. That was Jackie." |

**EXAMPLE 3: a refusal.** At Millbrook Trading 2, 2026.

> Peter Fernandez and Kevin Mazur each pointed to a different spot for the returns bin and raised their voices.

| Question | Asked | Answer |
|---|---|---|
| Who was in the wrong? | Peter | "I'd rather not talk about it." |

The player learns nothing more from Peter. They may still ask Kevin.

## 3. The questions

| Question | Asked about | Asked of | Saved today? |
|---|---|---|---|
| **What was it about?** | An argument | Either person | **No.** It needs [argument subjects](2026-12-28-argument-subjects-plan.md), the step before this one |
| **Who was in the wrong?** | An argument | Either person | Yes, for every side |
| **Did you accept the apology?** | An apology | Only the person who received it | Yes, for every side |

Arguments and apologies are 2,534 of the 5,166 public moments, or 49%. Offers of help are nearly all the rest, and have no question in the first version.

**How often accounts differ.** In the 1,646 public arguments:

| | Share |
|---|---|
| Both say the same person was in the wrong | 50% |
| Each blames the other | 22% |
| Each blames themselves | 29% |

So hearing both sides is worth a second question about half the time.

**Why not "Why did you do that?"** I recommend leaving it out, for two reasons:

- 58% of sides hold no reason, because nothing in particular stood out. For someone declining help it is 96%. Most answers would be "No special reason".
- The reasons that are saved are where private things sit. 221 of the 525 apologies for a quarrel follow one that nobody else saw.

## 4. What the saved data can answer

**Enough today:** whom each person blames, whether an apology was accepted, who was there, and personality for deciding who talks.

**Missing:**

| Missing | What the first version does |
|---|---|
| What an argument was about | Argument subjects are built since, and await review. In worlds made before them, this question is not offered |
| What each person knows about the other's view | A person speaks only for themselves. Whoever apologized is never told whether it was accepted, so they are not asked |
| Who else was present | Only the two people in the line can be asked |
| Reasons for most acts | No "why" question |

**When a brother or sister stands up for a pupil** (C-08), it can be asked about only later, if at all. The third child's part is hidden on that child's page, and an answer could give it away.

## 5. How someone answers

| | Starting share | More often with |
|---|---|---|
| **Tells** what they thought | 65% | Outgoing |
| **Holds back**: a true but empty answer | 25% | Reserved, Diplomatic |
| **Refuses** | 10% | Stubborn, or if this moment left them resentful |

- The shares are first guesses for Jay to set. Personality moves them by the accepted amounts, at most ×3, so nobody always tells or always refuses.
- **The choice is a keyed draw** from the world's seed, the person, the moment and the question. It uses traits and how that moment changed their feelings, as saved then, not how they feel now. The same question therefore gives the same answer in any later year.
- Whether they refuse is drawn once for the whole moment. Telling or holding back is drawn for each question.

### Why silence gives nothing away

- **The engine chooses between telling, holding back and refusing before it looks at the answer.** It never checks whether the answer is awkward or whether something private lies behind it.
- People with nothing to hide hold back and refuse for the same reasons, in the same lines.
- A question costs the same whatever the answer. The page has the same parts, and no count of refusals exists.
- A request for a moment that is private, unknown or not open to questions gets the same "not found".
- An answer never mentions an earlier quarrel, even if there was one.

**A limit to accept:** because feelings play a part, a refusal makes hard feelings slightly more likely. It never makes them certain.

### Lying: not in the first version

I recommend that nobody lies yet. The player could not discover a lie, so it would look like a fault in the game. Honest people already disagree half the time. Lying belongs with crime, where evidence can show it.

## 6. What limits asking

A player who follows 20 random people meets about 5 askable moments a year, with about 14 possible questions. With 40 people it is about 10 moments and 28 questions.

| | A. A few questions a year (recommended) | B. One question per moment |
|---|---|---|
| **Rule** | Six questions each calendar year, for moments of the past twelve months. Unused ones are lost | Any number of moments, but one question to one person in each |
| **The choice** | Which moments matter, and whether to hear the second side | Whom to believe |
| **Weakness** | The number needs tuning in the play test | The player never hears both sides. There is still a button to press on every moment |

**I recommend A.** It makes hearing both sides a real choice, and a long skip has a price: older moments can no longer be asked about. The time limit is a rule for the player. The people do not forget.

Six is a guess: a little under half of what a player following 20 people could ask.

## 7. What it takes

### Lines: about 52

| Lines | Number |
|---|---|
| What it was about: four public subjects, 4 each | 16 |
| "I was in the wrong" and "the other was", 6 each | 12 |
| Accepted the apology, and did not, 5 each | 10 |
| Holding back, for any question | 8 |
| Refusing, for any question | 6 |

Each must suit any adult or teen, name no feeling or event the save does not hold, and never use "again". Jay approves each one before use. Holding back and refusing get the same lines for everyone.

### Time and save size (estimates)

| | Cost |
|---|---|
| Skipping time | None. No rule of the world runs or changes |
| The world's save | None |
| The player's own file | About 0.2 KB an answer: 1 to 2 KB a year at six questions |
| Opening the page or asking | A few small reads, too short to notice |

**Questions and answers live in a separate file beside the save,** as bookmarks do. It keeps the date asked, the person, the moment, the question and the words of the answer. It does not note whether someone held back. If the file is lost, the world still opens and the engine gives the same choices again. The player then gets that year's questions back, and the wording is the same unless the lines have changed.

Asking opens the world for reading only, and waits while a skip is running.

### Tests

- One world with many questions asked and one with none: the same digest after further years, stepped, skipped and reopened, with and without Rust.
- The same question gives the same answer after reopening, after ten more years, and with the player's file deleted.
- Change every private record that neither the answer nor the choice uses: the choice and every page stay the same.
- Change whom someone blames: whether they tell, hold back or refuse stays the same.
- Every told answer matches that person's own saved side.
- Private, unknown and closed moments give the same refusal page.
- When somebody stood up for a brother or sister, nobody can be asked about it, and no page hints at the third child.
- The yearly limit holds after reopening, and a refusal uses up one question.
- No internal number appears in a page, an address or the player's file, except person numbers as today.

## 8. Questions for Jay

| # | Question | Suggested answer |
|---|---|---|
| 1 | **Two accepted rules in the [M3 design](2026-12-27-m3-how-people-affect-each-other.md) conflict with this.** Decision 1 says private feelings and motives never appear in player view. Section 1 says no reason is ever shown for a small moment. An answer such as "I didn't accept it" shows something private. May a person's own words be an exception? | **Yes:** a person may tell the player their own view when asked. It is shown as what they said, never as a fact. Everything unasked stays hidden |
| 2 | Are these the right three questions? | Yes, without "Why?" |
| 3 | Does anyone lie in the first version? | No |
| 4 | What limits asking? | Option A, six a year, and the past twelve months. Change the number after the play test |
| 5 | Who can be asked? | Everyone who is 13 or older now. Children of 6 to 12 are about 5% of the people in these moments, and would need lines of their own |
| 6 | Are 65, 25 and 10% good starting shares? | Yes, to judge in the play test |
| 7 | Who is asking? The prototype has no Guardian to walk up to someone | Leave it open. No line says who the player is |
| 8 | Two identical moments on one day would need a number to tell them apart. May they be numbered in the order they happened, as identical public events already are? | Yes. It never happened in the world checked |
| 9 | The new order does not say where steps 5 (speed) and 6 (report) of social life part 1 belong | After the play test and before Part 2. Part 1 meets its limits today, so neither is urgent |

## 9. What it could lead to

**Crime:** investigations could use the same page, with more people to ask, such as those who were present. Lies, mistakes and evidence would then matter, and a wrong conclusion would have a cost. **Being remembered:** someone could trust the player more, tire of questions or mention them to a friend. From then on asking would change the world, so each question would become a saved command, and the rule that both worlds are identical would end. Both need their own design and Jay's decision.
