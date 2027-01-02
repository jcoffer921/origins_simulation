# Origin • J2a.2: Theft in Real Places

Version 1.3 · December 31, 2026 · Owner: Jason Coffer (Jay)
Coding-agent handoff · jcoffer921/origins_simulation · branch phase1/stage1a-m2a
Checked against commit 8721a41.

**Status (Jay, 2026-12-31).** J2a.1 is accepted. The nine answers in section 13 and the points below them are CONFIRMED, and so is what version 1.1 adds, where it says so. **Step J2a.2a, the truth, is accepted (aef3137, [report](../../benchmarks/stage1a-j2a2a-theft-truth.md)). Step J2a.2b is built as a test outside the game, `tools/diner_cases.py`, and played: not enough to investigate yet (2027-01-01, [report](../../benchmarks/stage1a-j2a2b-playable-case.md)). Step K2 answered that with three new cases and questions, `tools/diner_questions.py`, also played ([report](../../benchmarks/stage1a-k2-questions.md)). The gate is not met, so theft stops here (CONFIRMED, 2027-01-01, [decision](2026-12-31-case-kinds-and-questions.md)). The rules stay as they are in every world that has them. Since 2027-01-02 new worlds have no thefts, until Jay brings them back (CONFIRMED). J2a.2c, cases inside the normal game and the second version are not authorized.**

**Version 1.1** adds who can steal, what is taken, and what the first version must leave open for the second. It changes sections 2 to 5, 11 and 12, and the end of section 13.

**Version 1.2** adds his decisions after the first report, all CONFIRMED (2026-12-31) and for new worlds only:

| Decision | Where |
|---|---|
| Whoever works at one of the eight places and has a reason thinks of it once every 30 days, on a day of their own. The chance is 10% each time for somebody of average integrity | [Section 3](#3-what-happens) |
| A reason lasts a year at most. A job lost at home ends as a reason when that person starts a new job | Section 3 |
| A watch, a jacket and a notebook of recipes can be taken too. No single thing is more than about a quarter of all thefts | Section 3 |
| The owner of a thing is never the one who sees it being hidden | Section 3 |
| People change rooms less during the saved hour: `stays` is 0.8, not 0.5 | [Section 4](#4-what-is-saved) |
| The part of the daily rule about work is frozen | Section 4 |
| About one provable case a year is accepted for the eight places. The aim of three waits until shops, garages and farms join | [Section 8](#8-how-often-and-what-it-may-cost) |
| The tip jar stays out. A refused promotion points to something the workplace owns | [Section 13](#13-questions-for-jay) |
| How an answer fills in the notebook (J2a.2b, design only) | [Section 6](#6-playing-it) |

**Version 1.3** adds his decisions with the order to build J2a.2b, all CONFIRMED (2026-12-31):

| Decision | Where |
|---|---|
| Money half the time when both are possible, recipes only for a grudge, and nothing happens on a day off | [Section 3](#3-what-happens) |
| The owner of a stolen thing always talks, and is never the one who later sees it with its buyer. For new worlds only | Section 3 |
| One click asks about the whole hour. No question counter in this version. The checker keeps its limit of 8 | [Section 6](#6-playing-it) |
| The notebook says "no coworkers", never "alone", and "Did not say" for somebody who will not talk | Section 6 |
| All 64 [lines](2026-12-31-theft-witness-lines.md) are approved | Section 6 |
| Who is in the diner: staff can be asked, up to 4 guests cannot, 14 people at most. Age shows only on the head. Confirmed after he had walked around in the test | [Section 6](#who-is-in-the-room) |
| Naming is only a guess in the test and changes nothing. The recap always follows | [Section 9](#9-steps) |

**Goal.** Someone in a real diner takes something, for a real reason. Jay walks in, talks to the people who were there, finds the lie and names someone. Nobody wrote the case.

**Authority.** This is a design. It authorizes no code, commit or push. J2a.1 must be accepted first. Then each step in section 9 needs Jay's own go-ahead.

**It builds on two documents** and wins where they differ:

- [Theft in the living world](2026-12-28-theft-living-world.md), called "the older plan" here. Its reasons, privacy rules and sources still hold.
- [What a crime leaves behind](2026-12-31-what-a-crime-leaves-behind.md), called "the crime note".

Everything is PROPOSED until Jay says otherwise. The new order is his: **theft now, as part of J2a, then J2b and J3** (CONFIRMED, 2026-12-31). It replaces "jobs are finished before theft". J4, J5 and going out to the library stay later.

## 1. What changed since the older plan

| | Older plan | Now | Why |
|---|---|---|---|
| **Who was there** | The whole staff, from staff sizes | **Only those really on duty** | J1 and J2a gave every post its hours |
| **Where** | Any workplace | **Places to eat and drink first** | They have the right number of people on duty (section 2) |
| **Which cases the player gets** | All that become public, solvable or not | **Only those that can be proven.** The rest stay in town life | The crime note asks for it, and an unfair case feels broken |
| **How it is played** | A page with questions | **A room to walk around in** | Jay: clicking and reading is not enough, and walking made it more fun |
| **How often** | Six cases a year | **About one to start with,** three when more places join | Only eight places are used at first |
| **A trace of the thing itself** | None | **What became of it is saved** | A lie alone proves too little when few people are there |

## 2. Where it can happen, and who can steal

**Who can steal grows in three versions (CONFIRMED, Jay, 2026-12-31):**

| Version | Who | Where |
|---|---|---|
| **First** | Staff on duty | Restaurants and bars |
| **Second** | Any adult who was really there: staff or customers, with or without a job | Shops join |
| **Later** | Former employees with a grudge, break-ins, homes | Anywhere |

- **No children in any of these versions (CONFIRMED).**
- The second version is a plan only ([below](#the-second-version-a-plan-only)).

**Measured** in 8 worlds at the start, over three weeks. "On duty" means there for the same whole hour.

| Kind of place | How many | Usually on duty | Hours with 4 to 9 on duty |
|---|---|---|---|
| **Diner** | 4 | 6 | **80%** |
| **Tavern** | 1 | 8 | **71%** |
| Evening restaurant | 1 | 11 | 23% |
| Bakery | 1 | 4 | 56% |
| Café | 1 | 7 | 14% |
| Grocery | 2 | 8 | 46% |
| Hardware, clothing, general store | 4 | 3 to 4 | 49 to 58% |
| Pottery and antique shops | 2 | 2 to 3 | 0 to 25% |
| Business offices | 2 | 23 | 8% |
| Distribution centers | 2 | 34 | 14% |

- **Too few people:** no witnesses, and the thief is obvious.
- **Too many:** a list of twenty suspects is work, not a mystery.
- **First version:** diner, tavern, evening restaurant, café and bakery, in an hour with **4 to 9 people on duty**. Those eight places can share one kind of room and one set of lines.
- **Next:** shops, in the second version. **OPEN:** when garages and farms join; version 1.0 had them join together with the shops. Offices and warehouses only when a case can narrow the list first.

The rule looks at the hour, not at the name of the place. If a diner has three people on duty, nothing worth a case happens there.

### The second version, a plan only

Not authorized. It is written down so that the first version does not stand in its way.

- **Customers come from the daily rule,** which already works out who shops and eats where. That part is still a draft. **It must be frozen for new worlds first.**
- **Customers can be witnesses, suspects or thieves.** They stay at the front unless the engine saves that they went somewhere else.
- **A former employee may really be there as a customer.** They are treated like anybody else, guilty or innocent.
- **Measure how many people are there at once with customers included.** The limit of 4 to 9 may need a new rule.

## 3. What happens

1. **Someone decides alone,** on a day they work. In the first version only staff on duty can (section 2). **Once every 30 days, on a day of their own, they think of it. The chance is 10% each time for somebody of average integrity (CONFIRMED).** If that day is a day off, nothing happens that time (CONFIRMED). They need a reason, a chance, and to be the kind of person who might.
2. **The reason is a real, saved event:** someone at home lost a job, a promotion was refused, their post is about to be cut, or they resent someone there. No reason, no theft.
   - **A reason lasts a year at most (CONFIRMED).** A job lost at home ends earlier, when that person starts a new job. This reads the saved event of starting it, never whether somebody has a job now.
   - **Being unemployed is never a reason by itself, and never raises the odds by itself (CONFIRMED).** A reason is a real saved event, such as losing the job, a long search or a grudge. People with jobs have reasons that are just as strong.
   - **Employment status is never evidence (CONFIRMED).** No line, page or hint suggests that somebody did it because they have no job.
3. **The thing is real too.** It has an owner, a place where it is kept, and a mark or number.
4. **At the end of that day,** the engine works out who was on duty and saves the last hour (section 4).
5. **Something becomes of it.** One of these is drawn and saved: hidden there, taken home, sold to a real resident, or put back unseen within a week. Somebody may see it being hidden or later with its buyer, but never its owner (CONFIRMED). **The owner always talks** when asked (CONFIRMED).
6. **Someone notices,** usually the next working day. Only then is anything public.

**Never used:** sex, age group, ancestry, faith, orientation, town, or how humble a job is. Also never: bookmarks, what the player does, or how long it has been quiet. Household means are not used, because they never change yet. Whether somebody has a job is not used either.

**What is taken (CONFIRMED, Jay, 2026-12-31)**

- **Items and money both.** Aim for about two items for each money theft. This is set once for a world and never adjusted during play.
- **When both are possible, it is money half the time (CONFIRMED).**
- **It fits the saved reason.** A notebook of recipes is taken only for a grudge (CONFIRMED). A grudge points to something that belongs to that person. Need points to money or to something that can be sold.
- **Every item has an owner, a place where it is kept, and a mark or number.**
- **Money is always in something:** an envelope, a cash box or the tip jar. The container can be found, hidden or recognized. The cash cannot.
- **No amounts, prices, debts or bank accounts in any line.** "The week's tips" is fine.

**From which parts of a place,** in the first version: **only the kitchen, the storeroom or the office,** where customers do not go. So leaving customers out cannot make a case unfair. Nothing is taken from the front.

| Thing | Kind | Kept in |
|---|---|---|
| A cash envelope, a cash box | Money | Office |
| The tip jar, **left out of the first version (CONFIRMED)** | Money | Front during the day, so it cannot be taken there. It can be taken only once it is in the office after closing, while staff are still on duty |
| A set of knives, a case of bottles, a phone, a coworker's ring | Item | Kitchen, storeroom or office |
| A watch, a jacket, a notebook of recipes (chefs and bakers only). Each belongs to one person (CONFIRMED) | Item | Kitchen or storeroom |

## 4. What is saved

Only at a theft, and only about people really there then. In the first version these are the staff on duty.

| Saved | How much |
|---|---|
| The theft: place, thing, owner, thief, true reason and the event behind it | 1 row |
| When the thing was last seen, by whom, and when it was first missed, by whom | In the same row |
| Where each person was in each quarter of that hour | 1 row a person |
| **Each person's role** | In the same row. For now always "staff"; later it can be "customer" or "former employee" |
| **What kind of thing was taken:** an item or money | In the row of the theft |
| The thief's false place, for one quarter of an hour | In their own row |
| What became of the thing, with date and people | 1 row, and one more if it changes |

**The parts of a place:** front, kitchen, storeroom, office, outside. The bakery and café use the same five.

**How much they move (CONFIRMED):** at each new quarter of an hour, somebody simply stays 8 times in 10. Otherwise their work decides the room, which can be the same one. A new room or new company begins another stretch of the hour.

**Nothing else may assume that everyone there works there:** no rule, page, line or check. Whoever needs to know asks for the role.

**Everything else follows from these rows,** so it cannot contradict itself: who saw whom, who had the chance, and who can tell that a story is false.

**Agreement with daily places.** The older documents left a problem open: the rule for where people are is still a draft. This settles it:

- The theft saves its own hour. It is never worked out again.
- `days.py` treats that hour as fixed, as it already does with public small moments.
- It is worked out **after that day has ended,** when every small moment of the day is known. Somebody in a small moment elsewhere cannot be in the storeroom.
- **The part of the daily rule about work is frozen for new worlds with this step (CONFIRMED).** Errands and library visits stay a draft.
- Shifts across midnight are left out for now. None of the eight places has one.

## 5. A fair case

**A theft becomes a case only if it can be proven.** A checker reads the saved rows and asks what the player could learn in the time and questions they have. It never adds or changes anything.

- **It takes a list of people with their roles, not a staff list.** It treats every role alike.
- **It does not know that customers may have been there,** because the first version leaves them out. That is fair only because nothing is taken from the front and customers do not go elsewhere (section 3).
- **No line may claim that nobody else was in the building.** Customers may really have been there. Somebody alone at the front can say "None of the others were out front with me", but not "I was the only one there".

**The test for each case:**

1. **The story breaks.** At least one person who will talk was where the thief claims to have been and did not see them, or saw the thief elsewhere.
2. **Nobody else fits.** For each other person on duty, assume that *they* are the one who lied. If everything the player can learn still fits together, the case is not proven. Often the witness fits too: it is one word against another. Then a second witness or a trace of the thing must decide.
3. **It can be solved with at most 8 of the 12 questions,** so that a few wrong turns do not lose the case. Jay ran out of time in The Heron Vase.

The checker uses only what the player could really learn. It never reads the true thief to decide what counts as proof.

**What that means for the numbers.** A rough model outside the game, with guessed movement and a useful trace of the thing in half the thefts. It leaves out the limit on questions:

| On duty | Can be proven, if 80% tell what they saw | If only 60% do |
|---|---|---|
| 3 | 33% | 25% |
| **4** | 48% | 37% |
| **6** | **69%** | 56% |
| **8** | 83% | 71% |
| 9 | 88% | 76% |

**Without any trace of the thing, only 53% can be proven with six on duty, and 26% with four.** That is why what became of it is saved. These are guesses until step 1 measures them. If fewer than 3 in 10 can be proven there, stop and bring Jay the options. Never add clues to reach a number.

**Thefts that cannot be proven** still happen, have the same effects and may become public. They are news, not a case.

**Report how often items and money can be proven, separately.**

## 6. Playing it

**A room to walk around in,** as in the pottery studio and the library. It follows what Jay has already confirmed: a painted room seen from a fixed angle, shown with Phaser, while every rule stays in the Python engine.

- **One room for the diner first:** front, kitchen, storeroom, office and a back door. The tavern, café, bakery and evening restaurant use the same room with other furniture and colors.
- **The people** are the real residents who were on duty, with their own portraits and figures.
- **The room shows the case, not the present.** Its heading says "The people who worked that day". It never claims that somebody is there now, so nobody's whereabouts are shown.
- **Looking is free, and so is asking in this version (CONFIRMED).** One click on a person asks about the whole hour. Nothing counts the questions. The older idea, twelve questions for each case, is not used here; the checker still allows at most 8 (section 5).
- **People stand at their places** and do not walk around inside a case yet. How somebody stands is never a clue.
- **The notebook** has one row for each person asked ([below](#one-answer-one-row)) and keeps anything else they told. No page ever marks, sorts or hints at a contradiction.
- **At the start the player knows** what is missing, whose it is, where it was kept, when it was last seen and first missed, and "Whoever took it was alone with it."
- **A recap with a short timeline,** which Jay liked.

**What people say**

| Who | What they do |
|---|---|
| Most people | Tell what they saw, naming a person, a part of the place and a time |
| Someone with something private to protect | Leaves it out. They do not lie |
| Someone who will not talk | One line, and no reason is shown. The owner always talks |
| The thief | Lies about one quarter of an hour. Everything else is true |
| Whoever bought the thing | Tells the truth about who sold it. They can be asked once somebody has named them |

### Who is in the room

**CONFIRMED (Jay, 2026-12-31), for the diner. Not built yet.**

| Who | How many | Can be asked |
|---|---|---|
| Staff on duty that day | 4 to 9 | Yes, everybody |
| Guests | 0 to 4 at a time | No. They walk in, eat and leave |
| The buyer | 0 or 1 | Once somebody has named them, from the notebook |
| The player | 1 | |

- **14 people at most** in the room.
- **Guests know nothing about the case.** They are there today, not on the day of the theft. They show no sign for asking.
- **PROPOSED:** guests are real residents on a visit the screen makes up, as in the library. It is never saved and never a fact.
- **PROPOSED:** what staff do in the room follows from their job alone. It is never a clue.
- **Age shows only on the head,** so that each movement is drawn once for every age. A [first picture of three ages](../../design/characters/README.md#three-adult-ages) is accepted for now. The game does not use it yet.

**What to draw for it,** measured in 8 worlds after four years, over three weeks of diner hours with 4 to 9 on duty: food service workers are always there, 4.6 of them on average; a chef in 60% of these hours, a cleaner in 33%, a manager in 29%, a baker or a bartender in about 5% each. By the daily rule, still a draft, a diner has 0 to 3 guests 87% of the time.

### One answer, one row

**CONFIRMED (Jay, 2026-12-31).** Asked about that hour, a person says where they were, plus one remark in their own voice. The notebook then fills in a row for them:

| | 7:00 | 7:15 | 7:30 | 7:45 |
|---|---|---|---|---|
| **Nora** (example) | Kitchen, with Sam | Kitchen, with Sam | Front, no coworkers | Front, with Lee |
| **Omar** (example) | Did not say | | | |

- Each quarter of an hour has the room and who they **say** was there. **"No coworkers", never "alone":** customers may have been there.
- **Somebody who will not talk has "Did not say",** the same for everybody (CONFIRMED).
- **The same person always gives the same answer.**
- **It marks no contradiction.** The player compares the rows.
- **The thief's row shows the false room like any other.** Nothing in the row, its wording or its order tells it apart, and the page is not told.
- A row appears only after that person has answered.

**In the first version only the thief lies.** Later, innocent people may lie too, for a harmless reason, in about one case in three, and a buyer's word is enough to prove a case (CONFIRMED, Jay, 2026-12-31; built for new worlds as step K1, without a screen, [design](2026-12-31-case-kinds-and-questions.md)). The crime note also wants innocent people who lie to hide something of their own. That makes better cases, but only once the simple ones work.

**The lines.** [64 lines](2026-12-31-theft-witness-lines.md) in four voices, written by Astra. Jay approved every one (CONFIRMED, 2026-12-31). The voice comes from traits, never from identity. No text-to-speech and no AI while the game runs.

## 7. Naming someone

**This is J2a.2c and not authorized.** In the test of J2a.2b a name is only a guess.

**Asking changes nothing. Naming does.** It is one saved command for each case, with the person and up to three notes as reasons. It cannot be taken back.

| Named | What follows, by each person's own choice |
|---|---|
| **The thief, with good reasons** | Most admit it. They give the thing back or pay for it. About half lose the job. Coworkers trust them less |
| **The thief, with weak reasons** | More often they deny it. Trust falls by half as much |
| **Someone innocent** | They deny it. Some coworkers trust them less, and they resent it. The thief may own up because of it |
| **Nobody, within 6 months** | It is never found out. Everybody there trusts each other a little less |

- **"Denies it" looks the same** for the thief and for an innocent person.
- **If someone admits it, the player gets the full recap:** what was taken, when, why, and what the lie was.
- **If not, no page gives the truth away.**
- The same seed **and the same commands** give the same world. AGENTS.md must say so.
- No police, court, prison, violence or revenge yet.

## 8. How often, and what it may cost

**About one provable case a year for 2,000 people is accepted for the eight places (CONFIRMED, Jay, 2026-12-31).** The aim of three waits until shops, garages and farms join. Measured: 1.7 thefts and 0.9 provable cases a year.

- With eight places, each has a case about every eight years. Six a year would mean one every 16 months in every restaurant, which feels like a machine.
- People answer questions for 60 days. Someone can be named for 6 months. With one a year, a case is open for naming about 40% of the time. With three it would be 78%.
- When shops, garages and farms join, the aim is three. Whether it may rise to six after that is OPEN.
- The chance is set once for a world. It never reacts to a quiet year.

| Limit, more than J2a | 2,000 people | 100,000 people |
|---|---|---|
| Time a year | 0.05 s, with or without Rust | 1.5 s, with Rust |
| Save size a year | 0.05 MB | 1 MB |
| Memory | – | 20 MB |

- The full M2 limit of 12.0 s stays as it is.
- **Danger:** `days.py` reads the whole world when it starts. Doing that for every theft would be far too slow at 100,000 people. Read only the one workplace.
- Python first. Rust only if it is measured to be too slow, and Jay agrees.
- If a limit is missed, stop and report. Never make fewer things happen to fit.

## 9. Steps

Each ends with something to look at and stops for Jay.

| Step | What is built | What Jay does |
|---|---|---|
| **J2a.2a The truth** | The choice, the thing, the last hour, the lie, what became of it, noticing, and the checker. No player page | Reads ten real thefts on a developer page. Are they believable? |
| **J2a.2b The case** | The diner room, the people, looking, asking, the notebook and the lines. A name is only a guess, followed by the recap | **Plays three generated cases** |
| **J2a.2c Naming** | The command and everything that follows | Plays a few years, with real consequences |

**The gate after J2a.2b:** of three cases the simulation made itself, at least two should be about as interesting as the pottery studio. **If not, stop.** Go on to J2b and rethink theft on paper, instead of adding more of it.

In J2a.2b the recap is always shown, because it is a test. From J2a.2c on, only if someone admits it.

**Then J2b, J3.** Job titles make cases better too: "the dishwasher" says more than "food service worker".

## 10. Nothing private may leak

The table in section 6 of the older plan stays, with these changes:

| Danger | Rule and test |
|---|---|
| The page differs with the thief | Swap the thief in a copy. Every page must be the same until someone is asked. **Compare only copies in which the theft is still a case,** because a swap can change what can be proven |
| Being a case tells something | It tells that it can be proven, and nothing else. That is meant |
| A public theft that is not a case | One plain line in the news. No hint that it cannot be proven |
| The buyer | Named only by somebody the player asked |
| Where the thing is hidden | The room draws nothing until it is found, and the page is not told |
| Who worked that day | Becomes visible through the case. List it in the table of what a player sees |

## 11. Tests

1. Same seed and same commands, same world: stepped, skipped, reopened and killed while saving, with Rust and with Python alone.
2. Worlds without thefts, including those of J1, J2a and J2a.1, continue exactly as before.
3. Swapping identity, town or job changes no odds.
4. Every theft has a saved reason that points to a real event before it.
5. Everybody in the last hour was really on duty, and nobody is in two places. Daily places agree with it.
6. Everything people say is true, except the thief's one lie.
7. The checker is right: solve every case of 20 worlds from what a player could learn, and find exactly one answer each time.
8. Looking at a case, asking or leaving it changes nothing in the world. Only naming does.
9. No theft outside the eight places, or with fewer than 4 or more than 9 on duty.
10. Swapping only whether somebody has a job, with the same saved events, changes no odds.
11. Nothing is taken from the front in the first version.
12. No line says that nobody else was there.
13. No owner ever sees their own thing being hidden.
14. No theft uses a job lost at home after that person started a new job.
15. Swapping only who told the lie in a copy changes nothing in the notebook but the facts in the rows (J2a.2b).
16. No owner refuses to talk, or is the one who sees their own thing with its buyer.
17. Every provable diner case of 20 worlds is solved from the notebook alone, with exactly one answer (J2a.2b).

**Measure, in seeds 31 to 33 and 101 to 120:** thefts and cases a year, share that can be proven (all, items, money), items for each money theft, reasons, places, people on duty, repeat thieves, lost jobs, quiet lives, time, memory and save size.

## 12. Not in J2a.2

Robbery, violence and murder. Children as thieves, in any version. Strangers. Former employees with a grudge, break-ins and homes: later. Police work. Innocent people who lie. Suspicion among the residents themselves. Arguments with real facts. People who walk around inside a case. Anything supernatural.

**In the second version, not in the first:** customers, as witnesses, suspects or thieves, and shops ([section 2](#the-second-version-a-plan-only)).

## 13. Questions for Jay

| # | Question | Suggested |
|---|---|---|
| 1 | Restaurants and bars first? | **Yes.** They have the right number of people |
| 2 | Only provable thefts become cases? | **Yes** |
| 3 | Three cases a year to start? | **Yes,** six when more places join. Changed by version 1.2: about one, and three when more places join |
| 4 | Only the thief lies in the first version? | **Yes** |
| 5 | The truth is shown only if someone admits it? | **Yes,** except in the test step |
| 6 | Does a thief who admits it lose the job in about half the cases? | **Yes** |
| 7 | Who is the player? | **A visitor,** as in the library. "Word gets around" is enough |
| 8 | Questions instead of a clock? | **Yes,** twelve for each case. Changed by version 1.3: nothing counts them in the test |
| 9 | The look of the diner? | **One painted room in the library's style, from Jay.** Until then, simple drawn shapes |

**Jay confirmed all nine suggested answers (CONFIRMED, 2026-12-31).** Version 1.1 makes the first more exact: restaurants and bars, with staff on duty only. **He also confirmed these six points:**

1. Step J2a.2a measures how many cases a believable chance gives. If it is fewer than three a year, Jay chooses between fewer cases and more places.
2. He decides whether it is fine that spite is mostly the reason, or whether a new kind of reason is needed.
3. Count on about six places, mainly the diners.
4. Once somebody has named the buyer, the player may question that person too, for one question.
5. "The last hour" is the hour in which the thing was taken.
6. Four notes, in the notebook and in naming. This replaces "up to three notes" in section 7.

**Points left after version 1.1.** 1, 2, 6 and 7 are settled (CONFIRMED, 2026-12-31). The others are OPEN. 4 is built as suggested:

1. **The tip jar can never be taken yet.** It needs an hour after closing with 4 to 9 people on duty. Read from three worlds, over the last 60 days of year six: no such hour in any of the eight places. At the diners, the tavern and the evening restaurant everybody leaves at closing time. **It stays out.**
2. **What does a refused promotion point to?** It is neither need nor a grudge against one person. **Something the workplace owns.**
3. **What is a long search?** It lasts, and the rule asks for an event. **Suggested:** the day a search passes a set length. Staff on duty have a job, so in the first version it could only be a search that ended before.
4. **Two items for each money theft, or what fits the reason?** Both cannot be set freely, because the reasons decide a part of the mix. **Suggested:** the reason decides, and the ratio is the aim for the choice that is left.
5. **A child at the front** in the second version: a witness, or left out? Leaving them out makes "who was there" incomplete.
6. **Lines for the remark (J2a.2b).** The 64 approved [lines](2026-12-31-theft-witness-lines.md) have them, and fit every thing that can be taken.
7. **Does the row of somebody who will not talk stay empty?** **Yes, with "Did not say",** the same for everybody.
