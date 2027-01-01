# Theft in the living world

2026-12-28. Asked for by Jay that day, as a document only. **Nothing here is authorized for code.** Everything is PROPOSED unless marked CONFIRMED. It comes second in the order, after the handwritten case ([Stage 1A design](2026-12-24-stage1a-ordinary-life-design.md), section 8). It gives nothing away about that case.

**On hold until a second handwritten case has been played (CONFIRMED, Jay, 2026-12-29).** He played the first: following truths and lies to an answer works and was entertaining, but the player only clicks questions and reads. The second, `tools/kitchen_case.py`, tests walking, looking, time, comparing and accusing with evidence. Sections 3 and 4 may change with the result.

**Since then:** Jay accepted the second case as that test (2026-12-29) and authorized a third, `tools/heron_case.py`, which tests whether real graphics make a case more fun. Its look is accepted. This design was to wait until he had played it (CONFIRMED, Jay, 2026-12-29). He has (2026-12-30): he stayed focused, but ran out of time, so the case was given a timeline and a recap. Nothing here is authorized. **Order since 2026-12-31 (CONFIRMED, Jay): it is J2a.2, after J2a.1 and before J2b and J3 of the [jobs plan](2026-12-31-finish-jobs.md).** This replaces "jobs are finished before theft" and is not an authorization. **Jay's [design for J2a.2](2026-12-31-j2a2-theft-in-real-places.md) (v1.2) wins over this document where they differ.** Who can steal, what is taken and from where are decided there. Its first step, J2a.2a, is accepted in principle, and its changes await his review; the others are not authorized.

## In short

- **The heart of it: when something is taken at work, the engine saves where each person really was in that last hour.** Nothing is made up later. Who saw whom, what each can say, and how a lie can be found out all follow from that.
- **A thief tells one false story, and it is saved with the theft.** It can be found out because others really were where the thief claims to have been.
- **About six cases a year** in 2,000 people. That is fewer than in real life, so nothing has to be exaggerated.
- **Not every case can be solved,** and nothing is added to make it so. In a rough model with guessed numbers, 90% have at least one contradiction and 64% have two.
- **Naming someone is the first thing the player does that changes the world.** What follows is lived, never announced as right or wrong.
- **It is cheap:** about 0.03 s a year at 2,000 people without Rust (estimate).

## Questions for Jay

| # | Question | Suggested answer |
|---|---|---|
| 1 | How many cases a year in 2,000 people? | **Six** (section 5) |
| 2 | Is robbery in the first version? | **No.** Only theft, at a workplace, unseen. Your older decision (MYS-002) named both |
| 3 | Who can be a thief? | **Adults at their own workplace.** No children, no strangers, no homes yet |
| 4 | Are you told whether you were right? | **Not directly.** You see what follows: someone admits it, or denies it. In the handwritten case you are told, so your play there will help you decide |
| 5 | What happens to a thief who is named and admits it? | **Pays it back, loses the job in half the cases,** and loses trust with everyone there |
| 6 | What happens to an innocent person who is named? | **Real harm that can be mended:** some coworkers trust them less, and they may leave. The thief may own up because of it |
| 7 | Can a name be taken back? | **No.** One name for each case, once |
| 8 | How many questions for each case? | **Twelve,** apart from the six a year, for 60 days after the theft is found out |
| 9 | Who is the player, that people answer and act on a name? | **Leave it open, but decide before step 3.** The page can say "word gets around" without saying whose |
| 10 | May people at the workplace suspect someone themselves? | **Later.** MYS-002 says investigations can go wrong. In the first version only the player names anyone |
| 11 | Does a lie also become possible outside theft? | **No.** Nobody lies about arguments and apologies |
| 12 | Should arguments carry real facts? | **Yes, as a separate step after thefts work** (section 8) |

## 1. Why someone takes something

**A person decides alone, at a free moment of their own while at work.** They have about two free moments a year today. Nearly always they do not even think of it.

**All three are needed:**

| | What it is | From what the world already saves |
|---|---|---|
| **A reason** | Someone in the home lost a job or has been out of work for long; a refused promotion; resentment towards someone there; a job about to be cut | Yes, all of it |
| **An occasion** | Something worth taking, and nobody in that place just then | Drawn when it happens, and saved |
| **A person who would** | Integrity and a few traits move the odds, by three times at most, as in any other choice | Yes |

- **Household means are not used.** They never change yet, so they would always point at the same homes.
- **Never used:** sex, age group, ancestry, town, faith, orientation, or whether the job is a humble one. A test swaps these and expects the same odds.
- **Never used either:** bookmarks, how long there has been no case, or how many the player has solved.
- **The true thief, the strongest reason and its link to a real event are saved in that second.** Without a reason there is no theft.
- What is taken comes from a short list for each kind of workplace: an envelope of cash, a tool, a phone, a box of stock. No prices, debts or bank accounts exist, so no line may claim one.

**A thief can change their mind.** Within a week some put it back unseen, moved by integrity. Then no case ever becomes public.

## 2. What the engine must start to save

**Only at a theft, only for people really at work there that day, and never afterwards.**

| Saved | Size |
|---|---|
| The theft: when, where, what, who, why, and when it was noticed | 1 row |
| For each person there: where they were in each of the last four quarter hours | 1 row each, about 8 |
| For the thief: the false place, and for which quarter hour | In their own row |
| After a name is given: who was named, and what followed | A few rows |

**Places are few:** the front, the back, the office, the yard, outside, gone home.

**Everything else follows by rule from those rows, so it cannot contradict itself:**

- **Who saw whom:** two people in one place in the same quarter hour.
- **Who can say someone was not there:** anyone who really was in the place that is claimed.
- **When it was taken:** the last time someone saw it, and the first time someone saw it gone.

**This is the first time the world has a clock within the day.** It exists for that one hour only. Simulating it for everyone every day would be expensive, and nothing needs it. **Who was at work that day, and when,** comes from [daily places and times](2026-12-30-daily-places-and-times.md), step 1, which works it out when asked. This hour is still saved by the theft itself.

**An event is made public only when someone really notices,** usually the next working day: "Money missing at Oakridge Services 1". Some thefts are never noticed. Those stay in the developer view.

This is the first real use of [MYS-003](../../mysteries.md): what is saved is the truth, and never evidence the player has.

## 3. What people say

| Who | What they do |
|---|---|
| **Most people** | Tell what they saw, in answers that name a person, a place, a time or a thing |
| **Someone with a reason to be careful** | Holds back part of what they know, if telling would show something private of their own that the world really has saved |
| **Someone who likes the thief** | May say "Ask someone else about that". It is a refusal, and the same words are used by people who know nothing |
| **The thief** | Lies about one quarter hour. All else they say is true |
| **People who saw nothing** | Say where they were, which still rules others out |

**How a lie can be found out**

1. Someone was in the place the thief claims, and did not see them.
2. Someone saw the thief somewhere else at that time.
3. The player passes one of these on. The thief changes the story once, and that is saved too.

**No page ever marks a contradiction.** The player has to notice it. That was the point of the handwritten case.

**The new kind of answer.** Today an answer shows a person's opinion. Here it carries a fact from the saved rows: "Nora was in the yard just before we closed." Every such line is a pattern with places for a name, a place and a time, and each pattern needs Jay's approval. About 60 lines, in at least four voices, so that people sound different. The voice comes from traits, never from identity.

**Solvable?** A throwaway model with 12,000 invented thefts, on the real staff sizes of three worlds after ten years. How people move about, and that 80% tell what they saw, are guesses:

| | Share of cases |
|---|---|
| At least four people there | 99% |
| At least one contradiction somebody would tell | 90% |
| At least two | 64% |
| An innocent person someone else can vouch for | 62 to 63% of them |

**The other 10% cannot be proven,** and that is right: clues are never added to make a case solvable ([S-007](../../singularities.md)). After playing, the odds of moving about can be set for a whole world.

## 4. Naming someone

**Asking changes nothing. Naming does.** (CONFIRMED, Jay, 2026-12-28)

- **It is a saved command,** like advancing time: an operation number, the date, the case and the person. It is in the world's save, not in the player's file.
- **The same seed with the same commands at the same dates gives the same world,** in both versions, skipped or stepped. AGENTS.md says "the same seed and rules". It would have to add "and the same commands".
- A world where nobody was named is the same as one where the player never looked.
- **A copy lets a player try a name and go back.** That is accepted for the prototype already.

| | What happens, by each person's own choice | What the player can see |
|---|---|---|
| **The thief is named** | Confronted by the others. Most admit it, more so if someone has told the player what contradicts them. They pay it back over time. The workplace keeps them or lets them go. Coworkers trust them less, and those who liked them are hurt most | "Admitted taking it", perhaps "Lost a job", and later small moments |
| **The thief is named and denies it** | They are believed by those who like them. Trust falls by half as much | "Named over the missing money. Denies it" |
| **An innocent person is named** | They deny it. Coworkers who could vouch for them do so. Others trust them less, and they resent it. They may look for another job. **The real thief may own up,** moved by integrity and by liking them | **The same words as the row above** |
| **Nobody is named within 60 days** | People stop talking about it. Everyone there trusts each other a little less. The thief may put it back, tell someone, or do it again, though rarely | "Never found out" |

- **"Denies it" looks the same whether they did it or not.** Otherwise the page would give the answer.
- **Is that satisfying?** It is the main risk. If Jay wants certainty, the truth could be shown a year later, as "It came out that…", when someone really tells. I would try the version without it first.
- **No police, court, violence or revenge.** Those come later.
- A child of someone named hears nothing in the first version. Leave that for grief and family influence.

## 5. How often

| | Real figure | For 2,000 people | |
|---|---|---|---|
| Thefts known to the police, US 2024 | About 1,335 for each 100,000 people [1] | About 27 a year | All kinds, mostly not at work |
| Property crime in homes, asked in a survey, US 2024 | 97.6 for each 1,000 households [2] | About 86 a year | 3 in 10 are reported |
| Shop workers caught taking something, US 2019 | 1 in 50, large chains only [3] | Up to 18 a year, if all 880 workers were like them | 1 in 40 the year before |

**There is no good figure for theft among the staff of small workplaces.** So the realistic value here is a guess: 10 to 20 a year, most of them small and never talked about.

**Proposed game value: 6 public cases a year. It counts only thefts worth talking about.**

| Public cases a year | Chance that at least one is open at a given time, if each stays open for 60 days | For 6 months |
|---|---|---|
| 3 | 39% | 78% |
| **6** | **63%** | **95%** |
| 12 | 86% | 99.8% |

- **"A player usually has a case to follow" needs either 6 a year and long cases, or 12 and short ones.** Few and long is better: a flood of missing envelopes would feel like a machine.
- **So I suggest that a case can be asked about for 60 days, but can be named for 6 months.** After 60 days people only repeat what they have said.
- With about 17 or 18 shops and kitchens and 45 workplaces in all, one workplace would have a case about every seven years.
- A skip of a year brings about six cases, most of them already closed. **Someone who wants cases should advance by months.** The overview should say so.
- **The odds are set once for a world,** by a test on other worlds. They never react to a quiet year. Jay sets the value, and it goes in the [list of rates](2026-12-27-liveliness-rates.md).

## 6. Nothing private may leak

| Danger | Rule and test |
|---|---|
| The page of a case differs with the thief | **Swap the thief in a copy of the save. Every page must be the same until someone is asked** |
| Number or order of questions, or who can be asked | The same for everyone who was there that day. In order of name |
| Who was at work that day | Becomes visible through the case. **This is new:** say so in the table of what the player sees |
| A thief's reason | Never shown. Only what they say if they admit it |
| Somebody's private business | Only in their own words, when asked, as with asking today |
| Thefts nobody noticed | No count, gap in numbers, or error shows them. Case numbers are public numbers that follow no order |
| Naming someone who was not there | The same refusal as for someone who does not exist |
| Error messages and how long a page takes | The same path in the code for thief and innocent |
| "Lost a job" after a theft | Its link to the case is public only if they admitted it |

**A conflict to decide:** the design says public pages never reveal causes or culprits (MYS-002, PROPOSED). "Admitted taking it" does. I suggest that a confession in front of others is a public act, like an apology.

## 7. Cost and limits

**Measured** on this computer, in Python, while other work was running, so rather too high: one choice takes 6.5 millionths of a second. One theft with 7 people saves in 2.1 ms and 0.4 KB, each in a write of its own. **The rest is arithmetic,** with two choices a year for each adult.

| More than today, a year | 2,000 people | 100,000 people |
|---|---|---|
| Choices | 0.02 s without Rust | 1.0 s without Rust. With Rust 0.1 to 0.2 s, a guess |
| Thefts, 6 or 300 a year | 0.01 s | 0.6 s, and less when saved with the page |
| **Together** | **0.03 s, with and without Rust** | **About 0.8 s with Rust, 1.6 s without** |
| Save size | Under 0.01 MB | About 0.2 MB, with the public events |
| Memory | Nothing to notice | Under 5 MB |
| **Proposed limit** | **0.05 s and 0.05 MB** | **1.5 s, 1 MB and 20 MB, judged with Rust** |

- **Separate from the 0.2 s of social life,** which has almost nothing left without Rust.
- The choice belongs to the same loop as other free moments, which already runs in Rust. **Whether it may move there is Jay's decision,** after Python is measured.
- As always: if a limit is missed, stop and report. Never make fewer things happen to fit.

## 8. Later: arguments with real facts

Jay found answers vague and repetitive. The reason is in the save: an argument keeps a **kind** of subject, such as "how to do a job", and nothing about **what** it was. So no true answer can say more.

**The step:** let an argument point to one real event that both know of, when one exists. If none does, it stays as it is.

| Real event | An answer it allows |
|---|---|
| One of them was promoted, and the other works there too | "He got made senior in March. I've been here longer." |
| An earlier argument that was never settled | "It's still about what she said at the Kitchen in June." |
| A post was cut, or a workplace is closing | "They're cutting a post, and we both know whose." |
| A race or a declined game | "She said I started early. I didn't." |
| A theft, and who was named | "He thinks I should have spoken up." |

**How many could have one?** In three worlds after ten years:

| Public arguments | Could point to a real event |
|---|---|
| All, about 1,640 in each world | 49%: 38% follow an earlier quarrel, the rest a change of job in the year before |
| Between coworkers, about 300 | 51% |

- **"Could" is not "was".** The event must be chosen when the argument starts, as its true cause. It is never matched to one afterwards.
- A private event, such as a refused application, may be told only by the person it happened to.
- **A lead follows naturally:** the answer names a person, a place or a date the player can open.
- It changes the rule in Rust for what an argument is about, and needs new lines. So it needs its own approval.

### Residents who act on their own

Asked for by Jay on 2026-12-29. **Order changed (CONFIRMED, Jay, 2026-12-30).** Step 1 is built at his go-ahead that day, off unless asked for. **It is accepted as a trial, not as final (Jay, 2026-12-30, 9597c12), and he has played it. **Nothing more may be built without his authorization,** steps 2 and 3 included. What is not marked CONFIRMED is PROPOSED.

**His play test (Jay, 2026-12-30),** of the version with movement only:

- **Movement:** the animation is good, and the room is more alive. It still feels like the screenshot.
- **What he wants:** people who move as the player does, between things in the room or in their own part of it. Every walk has a sensible reason, such as going to the sink to wash their hands quickly. No aimless movement.
- **Theory:** he does not like HOW and WHY. They seem pointless and take up time.
- **Recap and music:** he likes both. He did not mention the timeline or the notice.
- **Look:** the scenery, or perhaps the characters, could be more like a game.

**OPEN after it:** when step 2 is built, and what changes in the look. HOW and WHY are replaced by [a person and up to four notes](2026-12-30-pottery-more-game.md#2-a-simpler-theory) (built 2026-12-30, awaits his play test).

| Step | What | When (CONFIRMED, Jay, 2026-12-30) |
|---|---|---|
| **1** | Small movements in place | Right after his replay of The Heron Vase, as a small test in that case |
| **2** | Walking between spots | **Undecided.** After playing step 1 he chooses whether it comes before or after theft |
| **3** | Choosing where to go from what they want, know and fear | After theft |

**Movement is not evidence for now (CONFIRMED, Jay, 2026-12-30).** It must never contradict the case or seem to hint at the answer. **OPEN:** whether it becomes a clue in a later case.

#### Step 1: small movements in place

**The question for Jay:** does the room feel more alive, or do the movements distract?

**The difficulty:** the four people are not separate figures. They are painted into one picture, `room-people.webp`. When somebody leaves, their piece of `room-empty.webp` is laid over them.

**What could be tried without new art.** Code cuts a piece out of the painting, moves it one or two pixels and fills the gap from `room-empty.webp`:

- **Breathing:** head and shoulders rise and sink slightly.
- **Working hands:** hands and forearms shift a little over the task they are painted doing.

It cannot show a blink, a turned head, a new arm position or a real washing or shaping motion: those have to be drawn. **The risk:** a painted body that slides may look cut out, and `room-empty.webp` is itself a repaired stand-in, so gaps may show around the sink and the right wheel.

**Built (2026-12-30), without new art:** `py -3.14 tools/heron_case.py <folder> --moving`. Everybody's head and shoulders sink by two pixels of the picture, one painted pixel, and their hands shift by as much. P switches it off and on. Without `--moving` nobody moves, so his replay is not affected. It is in `tools/heron_case/motion.js`. Whether it looks right in motion is for Jay to judge.

**Known flaw, not to be fixed yet (Jay, 2026-12-30):** a faint outline stays above Imani's, Theo's and Nora's heads when they sink.

**What new art it would need,** if the trial is not good enough:

| Piece | How many | Must match |
|---|---|---|
| Each person at their task, cut free, on a transparent background: the painted pose and two more | 12 small pictures, 3 a person | The size, style and light of `room-people.webp`. Only the moving parts differ between the three |
| The real `room-empty.webp`, without repairs | 1, [already on the list](../../design/interiors/README.md#needed-next) | `room-people.webp`, to the pixel |

Step 1 does **not** need the shared walk; this document said so before, and that was wrong. Step 2 does ([N-014](../../npc-system.md#walking-animation)).

**Who would make it:** Jay supplies new paintings, as he did the pottery screens. The coding agent cuts them out, lines them up and sets the timing, but does not paint them. **Suggested:** try it without new art first, and ask for the 12 pictures only if Jay likes the idea but not the look.

**Rules, so that movement is never evidence:**

1. **Everybody moves all the time they are in the room,** by a similar amount. Nobody is calmer or more restless than the others.
2. **Movement reacts to nothing:** not the clock, the notes, a question, a lie, an accusation or the player coming near. The code that moves people is told only who is in the room.
3. **No glances, turned heads or pauses.** They look like meaning, and some of the case's texts say where a person is looking.
4. **Nothing that can be examined moves or changes.** Edith's hand moves in front of the open box, which itself stays still.
5. **It takes no time in the case.** Like the rain, it goes on while the clock stands still, and stops with the "reduced motion" setting.
6. **Help says it:** how people move means nothing.
7. **Before Jay plays,** his reviewer checks every movement against every text in the case. Jay is not shown that list. **Done for step 1 (2026-12-30):** the reviewer found no contradiction.

**Smallest test:** all four people, breathing and hands, no new art, with a switch to turn it off so that he can compare. **Then stop for Jay:** keep it, ask for art, or drop it.

#### Step 2: walking between spots

Jay wants walks with a sensible reason (his play test, above). A [plan](2026-12-30-pottery-more-game.md) suggests answers and is accepted (Jay, 2026-12-30); its trial of walking has no case. Inside a case nothing is authorized.

- **OPEN:** What moves people when the case clock stands still? Walking and standing cost the player no time.
- **OPEN:** How do they avoid blocking the player?
- **OPEN:** How do they avoid being hard to reach when the player wants to talk to them?

## 9. Steps

Each ends with something to play and stops for Jay.

| Step | What is built | What Jay can play |
|---|---|---|
| **0** | Nothing. Play the three handwritten cases | Whether solving is fun, and what is missing. The first: fun, but it needs graphics and real gameplay. The second: accepted as a test of how a case is played. The third: to be played |
| **1. The truth** | The choice, the last hour, the false story, the discovery. Python only | A developer page with ten real thefts. Are the reasons believable? |
| **2. Asking** | The case page, answers with facts, passing things on, the twelve questions, the lines | Solve real cases on paper. Nothing can be named yet |
| **3. Naming** | The command and what follows, in both versions | The whole game, for ten years |
| **4. Report** | How often, how many could be solved, time and size, privacy check | Accept, or change the odds |
| **Later** | [Residents who choose where to go](#residents-who-act-on-their-own) inside a case (its step 3; steps 1 and 2 have their own order). Arguments with real facts. Suspicion among the people themselves. Robbery. Homes and strangers | |

**If step 0 is not fun, stop there.** The rest would only make more of it.

**Checks in every step:** skipped, stepped, reopened and killed while saving, the same in both versions. Older worlds go on without thefts. Swapped identity gives the same odds. Every fact somebody tells is true, except the one saved lie.

## 10. What this touches in other documents

| Document | Conflict | Suggested |
|---|---|---|
| [MYS-002](../../mysteries.md) | Theft **and robbery** first; investigations can suspect the wrong person | Questions 2 and 10 |
| [Asking people](2026-12-28-asking-people.md) | Nobody lies, asking is only about moments seen in public, six questions a year | An exception for a case only |
| [Stage 1A](2026-12-24-stage1a-ordinary-life-design.md), section 1.2 | No thefts until the Crime milestone | This is that milestone. Change it when step 1 is authorized |
| [SIM-008](../../simulation.md) | A larger model of evidence and investigations | Too big for now. Sections 2 and 3 are its smallest version |
| AGENTS.md | "The same seed and rules give the same world" | Add "and the same commands" with step 3 |
| Friends (Part 2) come later | Whom a thief would tell, or who would cover for them | Uses liking and trust, which exist |
| [N-012](../../npc-system.md) | A named person's feelings | Uses trust and resentment, which exist |

## Sources

Read through search results on 2026-12-28, not on the original pages. The figures for 2,000 people are my arithmetic, with 880 households and 880 people in work.

1. [Crime known to law enforcement, 2024](https://bjs.ojp.gov/document/ckle24.pdf), Bureau of Justice Statistics: 1,334.5 larceny-thefts for each 100,000 people. A [later edition](https://bjs.ojp.gov/document/ckle25.pdf) gives 1,347.2, and [USAFacts](https://usafacts.org/articles/property-crime-rates/) 1,272
2. [Criminal victimization, 2024](https://bjs.ojp.gov/document/cv24.pdf), Bureau of Justice Statistics. It includes burglary and car theft
3. [Annual retail theft survey, 2019](https://www.securitymagazine.com/articles/92309-annual-retail-theft-survey----more-losses-from-shoplifters-and-dishonest-employees-in-2019), Jack L. Hayes International, in Security Magazine
