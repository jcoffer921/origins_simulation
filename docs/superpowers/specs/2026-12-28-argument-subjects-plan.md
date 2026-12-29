# What arguments are about, new lines, and one odd job move: plan

2026-12-28. **Jay's answers are recorded in section 5 (CONFIRMED, 2026-12-28). Built and accepted by Jay on 2026-12-28 (c82271b): the 36 lines that need no subject, both changes from Alexander's case, and gender on the profile page. Subjects were authorized that day and are built with the 28 lines that waited for them. They await his review ([report](../../benchmarks/stage1a-argument-subjects.md)).** Sections 1 and 2 are the plan as approved, so their counts and costs are estimates from before building. It follows Jay's review of [step 3](2026-12-27-social-life-part-1-plan.md) (section 14). Step 5 has not started. All counts come from one saved world of 2,000 people over ten years (seed 2612), unless marked as an estimate.

## 1. Argument subjects

**The rule (CONFIRMED): the engine picks a subject from the facts of that moment, saves it, and only then looks for a line.** Who argues, when, how often, and what they feel afterwards all stay as they are now.

Two other ways were considered. Working the subject out from the line would leave private arguments with none, and the words would still decide the facts. Tying every argument to a saved event, such as a lost job, would be richer, but few arguments have one, and looking them up costs more time.

### The subjects

| Subject | Possible when | Can start in public | Lines today |
|---|---|---|---|
| **A game** (rules, score, turns) | Both are under 18, or both are adults who are not at work together | Yes | 29 |
| **Whose turn, or whose it is** | Always | Yes | 21 |
| **How to do a job** | They work together, or both are 13 or over | Yes | 17 |
| **Noise or space** | Always | Yes | 7 |
| **Chores** | They share a home | No | none |
| **Being out of work** | Both are adults who share a home, and one left or lost a job in the past year, has no job now and has not retired | No | none |

- **The choice is a keyed draw among the subjects possible at that moment,** each with a weight that Jay sets. Coworkers lean towards the job, and children towards games.
- **Money is on hold (CONFIRMED).** Household means are set once, when a world is made, and never change: in the world checked, all 882 rows still date from its first day. So they cannot say that a home is short of money today. Money can become a subject once it rests on current facts.
- **What is real and what is new:** being out of work, and who shares a home or a workplace are current facts, read for that date. A game, a turn, a chore or a noise is decided in that moment, as a mishap is today.
- **A subject is a kind, not an object.** "Whose turn" is saved. The salt or the window seat exists only in the line, if there is one.
- **Chores and being out of work never happen in public (CONFIRMED).** If they did, plain wording in a place where every ordinary subject has a line would give a private one away.

### Keeping the same subject (CONFIRMED)

- **Quarrels:** if the person who starts an argument still has an open quarrel with the other, the new argument keeps that quarrel's subject, even if the subject could no longer start today. Once the quarrel is settled for that person, their next argument gets a new subject. About 4 in 10 arguments follow an open quarrel now.
- **Apologies:** an apology points to its quarrel, and so has the same subject. It may use only a line for that subject, or one that names none. Apologies for a mishap are not affected.
- **Quarrels about chores or being out of work are taken up again in private.** At most 72 of 1,677 public arguments would move, so the share of moments in public would fall by at most 0.3 points, from about 24%.

### Lines

- Each argument line gets one subject. So does each apology line that shows one. All 74 argument lines fit one of the four public subjects ([list](#4-subject-of-each-argument-line)).
- **The gap lines come first, with Jay's approval (CONFIRMED).** When both raise their voices, plain wording would go from 6% to about 36% of public arguments (an estimate, with trial weights). The 21 drafts in section 2 bring that to about 9%.
- The largest gaps, all for adults who do not work together: noise or space in a shop, outside a shop and outside a restaurant; a job inside a shop; and a game outside either.
- The engine never picks a subject because a line exists for it.

### Saved, and private

- One subject on each argument, public or not. It is the same for both people. What each of them makes of it stays on their own side, as now.
- No player page shows it or hints at it, beyond a line that already does. The developer view shows it.
- **For asking people later:** the subject, the quarrel it came from and each side's own view will all be there to answer from. Asking people has its own [proposal](2026-12-28-asking-people.md) and is not built.

### Cost

| Added each year | 2,000 people | 100,000 people |
|---|---|---|
| Time, rules in Python | under 0.01 s | about 0.2 to 0.3 s |
| Save size | under 0.01 MB | about 0.1 MB |

These are estimates, from timing the extra draws and reads alone. **Step 3 is already over its limits, so this adds a little to the miss** carried to step 5. The limits do not change.

It needs save format 11, and new rules and preset versions. New worlds only: older ones go on as they are.

### Checks

- The same world with and without subjects, apart from the subjects, the lines and the quarrels kept private.
- Every subject is possible on its date, and every line fits its subject.
- Two worlds that differ only in private subjects give identical player pages.
- The same world when stepped, skipped, reopened or killed while saving, in both versions.

## 2. New lines, for approval

**Jay's decisions (CONFIRMED, 2026-12-28):**

| Lines | Decision |
|---|---|
| NH16–NH27, NH29, WH16–WH19, CH16–CH18, TH16, TH17, FH16, FH17, NA16–NA22, WA16–WA18, CA16, TA16 | **Approved and built** (36) |
| NA23–NA25, NA27, WA19, CA17, TA17, and all 21 gap lines | **Approved** (28). In the lines file since subjects were built |
| NH28 | **Not approved:** it invents an earlier event. Not to be replaced now |
| NA26, WA20 | **Not approved:** the other person gives in, but the engine only decided that they did not answer. Not to be replaced now |

**The rule used:** a line shows what was offered or said, and the answer others could see or hear. It may add a small object that suits the place, as the approved lines do. It never gives a reason, a feeling, an earlier event, the weather or what happened next.

| In that world | Times | Plain wording now | With these lines (estimate) | Most used line then |
|---|---|---|---|---|
| Help declined | 814 | all | 7% | about 50 times |
| One raised voice | 674 | all | 10% | about 70 to 80 times |

All 46, and the 21 gap lines below them, pass the game's own wording checks. The estimates in the table are for all 46. **Measured with the 36 that were built,** in six worlds over ten years: plain wording is 7% for declined help and 10% for one raised voice, and the most used line comes up about 80 times in a world.

"Not coworkers" means the `family` and `others` ties.

### Help declined (25)

| ID | Line | Ages | Place | Who |
|---|---|---|---|---|
| NH16 | “Shall I take that tray?” {A} asked. {B} kept hold of it. “I’m fine, thanks.” | 18+ | Kitchen | Not coworkers |
| NH17 | {A} went to pull out a chair for {B}. “I can get it, thanks,” {B} said. | 18+ | Kitchen | Not coworkers |
| NH18 | “Want a hand wiping that up?” {A} asked. “Nearly done,” {B} said. | 18+ | Kitchen | Not coworkers |
| NH19 | {A} held out a napkin. {B} shook {B.his} head. “I have one, thanks.” | 18+ | Kitchen | Not coworkers |
| NH20 | {A} offered to reach a tin down from the top shelf. “I can get it,” {B} said. | 18+ | Trading | Not coworkers |
| NH21 | “Can I carry one of those?” {A} asked, nodding at {B}’s bags. “They’re light, thanks,” {B} said. | 18+ | Trading | Not coworkers |
| NH22 | {A} offered {B} a spare bag. “I brought my own,” {B} said. | 18+ | Trading | Not coworkers |
| NH23 | {A} offered to push {B}’s cart. {B} kept both hands on it. “No, thanks.” | 18+ | Trading | Not coworkers |
| NH24 | {A} held out a hand for one of {B}’s bags. “I’ve got them, thanks,” {B} said. | 18+ | Outside shop | Not coworkers |
| NH25 | “Shall I get the door?” {A} asked. “I’ve got it,” {B} said, and pushed it open. | 18+ | Outside shop | Not coworkers |
| NH26 | “Shall I hold that while you find your keys?” {A} asked. “No need,” {B} said. | 18+ | Outside restaurant | Not coworkers |
| NH27 | {A} offered to carry {B}’s takeaway box. {B} tucked it under one arm. “I’m all right, thanks.” | 18+ | Outside restaurant | Not coworkers |
| NH28 | {A} bent to pick up a glove {B} had dropped. “I’ll get it,” {B} said. | 18+ | Any exterior | Not coworkers |
| NH29 | {A} offered to take one end of {B}’s parcel. “It isn’t heavy,” {B} said. | 18+ | Any exterior | Not coworkers |
| WH16 | {A} offered to help {B} with the cartons. “Two left. I’ll finish,” {B} said. | 18+ | Trading | Coworkers |
| WH17 | {A} reached for the other end of the table. “I’ll slide it, thanks,” {B} said. | 18+ | Kitchen | Coworkers |
| WH18 | “Need a hand with that?” {A} asked. {B} shook {B.his} head. “Not with this one, thanks.” | 18+ | Any exterior | Coworkers |
| WH19 | {A} offered to hold the door for {B}. {B} tapped the wedge under it. “It stays open.” | 18+ | Any exterior | Coworkers |
| CH16 | {A} offered to carry {B}’s bag. “I can do it,” {B} said. | 6-12 | Outside school | Anyone |
| CH17 | “Want me to tie that?” {A} asked, pointing at {B}’s lace. “I know how,” {B} said. | 6-12 | Outside school | Anyone |
| CH18 | {A} offered to reach a book down for {B}. {B} stood on tiptoe. “I can get it.” | 6-12 | Trading | Anyone |
| TH16 | “Want me to hold that?” {A} asked. {B} moved the folder to the other arm. “No, I’m good.” | 13-17 | Outside school | Anyone |
| TH17 | {A} held out a pen. {B} shook {B.his} head. “I’ve got one, thanks.” | 13-17 | Outside school | Anyone |
| FH16 | {A} held out a hand for {B}’s basket. “I can carry it,” {B} said. | 6-17 and 18+ | Trading | Family |
| FH17 | {A} offered to carry {B}’s bag. “I’ve got it,” {B} said. | 6-17 and 18+ | Any exterior | Family |

### One raised voice: fits any subject (12)

These could be used before subjects are built.

| ID | Line | Ages | Place | Who |
|---|---|---|---|---|
| NA16 | {A} raised {A.his} voice across the table. {B} put down {B.his} cup and said nothing. | 18+ | Kitchen | Not coworkers |
| NA17 | “I’m talking to you,” {A} said, loud enough for the next table. {B} looked at the menu. | 18+ | Kitchen | Not coworkers |
| NA18 | {A} raised {A.his} voice beside the shelves. {B} waited and did not answer. | 18+ | Trading | Not coworkers |
| NA19 | “Are you listening?” {A} said loudly. {B} went on looking at the shelf. | 18+ | Trading | Not coworkers |
| NA20 | {A} raised {A.his} voice at {B} by the shop door. {B} let {A.him} finish and said nothing. | 18+ | Outside shop | Not coworkers |
| NA21 | {A} spoke sharply to {B}, loud enough to be heard from the street. {B} kept quiet. | 18+ | Outside restaurant | Not coworkers |
| NA22 | “Will you listen?” {A} called out. {B} looked away. | 18+ | Any exterior | Not coworkers |
| WA16 | {A} raised {A.his} voice behind the counter. {B} carried on without a word. | 18+ | Trading | Coworkers |
| WA17 | {A} raised {A.his} voice by the counter. {B} went on folding napkins. | 18+ | Kitchen | Coworkers |
| WA18 | {A} called out sharply to {B}. {B} kept {B.his} eyes on the work. | 18+ | Any exterior | Coworkers |
| CA16 | “That’s not fair!” {A} shouted. {B} didn’t answer. | 6-12 | Outside school | Anyone |
| TA16 | {A} raised {A.his} voice by the school doors. {B} pulled at a bag strap and said nothing. | 13-17 | Outside school | Anyone |

### One raised voice: only once subjects are built (9)

| ID | Line | Ages | Place | Who | Subject |
|---|---|---|---|---|---|
| NA23 | “I was sitting there!” {A} said loudly. {B} did not answer. | 18+ | Kitchen | Not coworkers | Whose turn |
| NA24 | “Can you turn that down?” {A} called across the table. {B} said nothing. | 18+ | Kitchen | Not coworkers | Noise or space |
| NA25 | “There’s a line here!” {A} called. {B} did not turn around. | 18+ | Trading | Not coworkers | Whose turn |
| NA26 | “You’re blocking the aisle!” {A} called. {B} moved the basket without a word. | 18+ | Trading | Not coworkers | Noise or space |
| NA27 | “Not there!” {A} called as {B} set the box down. {B} left it where it was. | 18+ | Any exterior | Not coworkers | How to do a job |
| WA19 | “Those go at the back!” {A} called across the shelves. {B} kept stacking. | 18+ | Trading | Coworkers | How to do a job |
| WA20 | “Other way up!” {A} shouted. {B} turned the sign over without a word. | 18+ | Any exterior | Coworkers | How to do a job |
| CA17 | “You were out!” {A} shouted. {B} bounced the ball and said nothing. | 6-12 | Outside school | Anyone | A game |
| TA17 | “That didn’t count!” {A} shouted. {B} picked up the ball and said nothing. | 13-17 | Outside school | Anyone | A game |

### Gap lines: both raise their voices, only once subjects are built (21)

| ID | Line | Ages | Place | Who | Subject |
|---|---|---|---|---|---|
| NA28 | “Your cart’s in the way,” {A} said. {B} pointed at the gap beside it. “There’s room.” | 18+ | Trading | Not coworkers | Noise or space |
| NA29 | {A} asked {B} to stop rattling the basket. {B} replied, “It’s the handle.” | 18+ | Trading | Not coworkers | Noise or space |
| NA30 | “You’re standing on my bag,” {A} said. “It’s in the aisle,” {B} answered. | 18+ | Trading | Not coworkers | Noise or space |
| NA31 | {A} told {B} to lower {B.his} voice. “You lower yours,” {B} said. | 18+ | Trading | Not coworkers | Noise or space |
| NA32 | {A} asked {B} to move the chair off the path. {B} answered, “People can get past.” | 18+ | Outside restaurant | Not coworkers | Noise or space |
| NA33 | “Not so loud,” {A} said by the door. “I’m not being loud,” {B} replied. | 18+ | Outside restaurant | Not coworkers | Noise or space |
| NA34 | “You’re blocking the door,” {A} said. {B} pointed to the other side. “Use that half.” | 18+ | Outside shop | Not coworkers | Noise or space |
| NA35 | {A} told {B} to stop ringing the bicycle bell. {B} rang it again. “It’s only a bell.” | 18+ | Outside shop | Not coworkers | Noise or space |
| NA36 | “The heavy ones go underneath,” {A} said. {B} kept packing. “They won’t fit there.” | 18+ | Trading | Not coworkers | How to do a job |
| NA37 | {A} and {B} argued over how to fold the big paper bag. | 18+ | Trading | Not coworkers | How to do a job |
| NA38 | “Read the list in order,” {A} said. {B} turned it around. “This way is quicker.” | 18+ | Trading | Not coworkers | How to do a job |
| NA39 | “That was my point,” {A} said, picking up the coin. {B} shook {B.his} head. “It hit the line.” | 18+ | Any exterior | Not coworkers | A game |
| NA40 | {A} and {B} argued over how many guesses were left. | 18+ | Any exterior | Not coworkers | A game |
| NA41 | “You looked,” {A} said. “I did not,” {B} replied, holding out both closed hands. | 18+ | Any exterior | Not coworkers | A game |
| WA21 | “Your turn to sweep,” {A} said, holding out the broom. {B} left it there. “It’s yours.” | 18+ | Any exterior | Coworkers | Whose turn |
| WA22 | “Turn that radio down,” {A} called. “It’s hardly on,” {B} called back. | 18+ | Any exterior | Coworkers | Noise or space |
| CA18 | “Stop kicking the fence,” {A} said. “I’m not even near it,” {B} answered. | 6-12 | Outside school | Anyone | Noise or space |
| CA19 | “I’m looking at that one,” {A} said. {B} held the book tighter. “So am I.” | 6-12 | Trading | Anyone | Whose turn |
| TA18 | {A} told {B} to stop humming. “I can hum here,” {B} replied. | 13-17 | Outside school | Anyone | Noise or space |
| FA16 | “Stop swinging that bag,” {A} said. “It isn’t hitting anyone,” {B} replied. | 6-17 and 18+ | Any exterior | Family | Noise or space |
| FA17 | “I’ll push the cart,” {A} said. {B} held on to it. “No, I will.” | 6-17 and 18+ | Trading | Family | Whose turn |

### Estimate made before building: the 46 lines

| | |
|---|---|
| **Lines file** | One entry for each approved line. The 9 that need a subject stay out until subjects are built, so at most 37 now |
| **Code** | About 5 lines in `lines.py`: a help line may say it shows `refused`, and an argument line `none`. Without that entry a line means what it does today |
| **Tests** | A declined line is never shown for accepted help, nor a one-voice line for a mutual argument, and the reverse. Every new line can appear. A wrong answer is refused by name |
| **Not touched** | Rust, the save format, and what anyone does. Only the words change, in new worlds, because each world keeps its own copy of the lines |
| **Running cost** | Too small to notice: a few more lines to try for each public moment |
| **Risk** | Low |
| **My time** | About 10 to 15 minutes, nearly all of it the full tests on both versions (5 to 6 minutes a run) |

## 3. Alexander Banerjee's move

**It is a real step down that he chose, and the rules worked as written. It is not a coding fault, but the rule gives an odd result and the page hides it.**

| Date | What happened (the parts in italics are private) |
|---|---|
| 2033-08-14 | *Out of work, he applies for two farmer posts at Oakridge Farm 1: one senior, one experienced* |
| 2033-08-24 | *He accepts the senior post, the first to answer* |
| 2033-09-07 | He starts as a senior farmer |
| 2033-09-12 | *The round for the experienced post closes. His old application still stands, and he is offered it* |
| 2033-09-19 | *He accepts* |
| 2033-10-03 | He moves to the experienced post, one grade and one pay band lower |

- **Why he was still in the running:** applications stay open after someone starts a job, and a later offer counts as an ordinary chance to change jobs ([employment](2026-12-25-m2b-employment.md), section 3).
- **Why he said yes:** the lower pay counted 4 points against the move. Chance gave the new offer 15 points: 7 for how the opening struck him, and 8, the most possible, for how he felt when he answered. On the other side, staying put got 9: 6 by chance for how settled he was, 6 for the effort of changing jobs, and 3 off because he likes risk. So the offer won by 2 points.
- **What nobody weighed:** that he had started the better post 12 days before, at the same farm. The farm did not object either, and the senior post then stood empty for almost a year.
- **Why it reads badly:** the page says "Moved to an experienced post" whether the move is up, level or down.

**How common it is:** of 351 moves straight from one job to another, 40 came from an application sent before the job they left had begun, and 8 of those were to a lower grade. In all, 19 moves were to a lower grade at the same workplace. Alexander's is one of 3 that are both.

### The two changes (CONFIRMED and built)

**1. The rule.** When someone starts a job, their older applications for a **lower** grade in the same occupation are dropped. Those for the same or a higher grade, or for another occupation, stay open.

- **Lower** means below the grade of the post they are starting. It applies at any workplace.
- **Exception:** nothing is dropped if the job they are starting already has notice of ending. By today's rules that cannot happen: notice is given only to someone already in a post, and an empty post that is cut cancels a hiring that has not started. The check would still be built and tested, so that a later rule cannot break it. Notice that comes after the first day does not bring dropped applications back.
- **Someone dropped is out of that round:** not ranked, not offered the post, and not counted among its applicants. The record says they withdrew because they started another job, not that they were refused. The player never sees any of it.
- They may still apply for a lower post later, of their own accord.

**2. The words.** "Stepped down to an experienced post at Oakridge Farm 1", for any direct move to a lower grade in the same occupation.

- **Direct** means leaving one job and starting the next on the same day, as "Moved to" does now. At another workplace, "Left job" stays, and "Stepped down to…" takes the place of "Hired".
- **Not a step down (CONFIRMED):** someone who was out of work first, or who lost the job or retired from it, is still shown as "Hired". They took a job, rather than stepping down from one.
- Lower is measured from the grade they had reached, including a promotion. The page already shows both grades, so nothing private is told.

**How much changes, in the world checked:**

| | Ten years |
|---|---|
| Direct moves that came from an older application for a lower grade in the same occupation | 7 of 351. The rule prevents these |
| Direct moves to a lower grade in the same occupation, which would read "Stepped down" | 58: 19 at the same workplace, 39 at another |
| Hired at a lower grade in the same occupation after time out of work, still "Hired" | 221 |

Those 7 are not simply removed: each frees a post for somebody else, so new worlds take a different course from there. About 50 step-downs would remain, chosen while working, as now.

### Before and after, six worlds of 2,000 people over ten years

Seeds 21 to 26, with `tools/step_a.py dropped`. Averages:

| | Before | After | Change by world |
|---|---|---|---|
| Hirings a year | 125.5 | 125.4 | −2.3 to +3.0 |
| Of them, people who already had a job | 37.7 | 37.5 | −2.0 to +3.5 |
| Posts empty | 5.61% | 5.59% | −0.3 to +0.2 points |
| People looking for work at one time | 82.1 | 82.0 | −1.5 to +0.8 |
| Days between jobs, middle | 151 | 147 | −14 to 0 |
| Days between jobs, average | 295 | 291 | −21 to +3 |
| Direct moves to a lower grade, all ten years | 54.8 | 50.7 | −16 to +3 |
| The same, from an older application | 3.7 | **0** | none left in any world |
| Applications dropped, all ten years | 0 | 28.7 | 22 to 36 |

**The rule does what it should, and the job market as a whole does not visibly change.** The differences go both ways from world to world. People between jobs are counted only once they have a new one.

An older world, continued for two years by the version before this and by this one in Python and in Rust, came out the same all three times.

### Estimate made before building: Alexander's case

| | |
|---|---|
| **Rule** | About 30 lines in Python (`hiring.py`, `work.py`) and about the same in Rust (`hiring.rs`, `world.rs`). Python first, then Rust, compared over whole worlds |
| **New worlds only** | A setting saved with each world. Older worlds do not have it, so both their rules and their wording stay as they are |
| **Words** | About 25 lines in `player.py` and `pages.py`, for a person's page, the bookmark summary and the news |
| **Versions** | New rules and preset versions. The save format stays 10 |
| **Tests** | Lower, same and higher grade; another occupation; a job with notice; a round still open and one being decided; an older world unchanged; the wording in all three places; one world in both versions, stepped, skipped and reopened |
| **Running cost** | Too small to notice: one look at a person's few open applications on the day they start a job |
| **Risk** | Medium. It changes the job market, so I would report hirings, empty posts and time out of work before and after, over six worlds |
| **My time** | About 25 to 35 minutes, mostly full tests, the Rust build and the six worlds |

## 4. Subject of each argument line

| Subject | Lines |
|---|---|
| A game | CA01, CA03, CA04, CA05, CA06, CA07, CA09, CA11, CA12, CA13, CA15, TA01, TA02, TA03, TA04, TA07, TA08, TA09, TA11, TA14, NA07, NA13, FA01, FA05, FA06, FA08, FA09, FA11, FA15 |
| Whose turn | CA02, CA08, CA10, CA14, TA10, TA13, TA15, WA06, WA08, WA09, NA01, NA02, NA04, NA05, NA10, NA11, NA14, NA15, FA04, FA12, FA14 |
| How to do a job | TA12, WA01, WA02, WA03, WA04, WA05, WA07, WA11, WA12, WA13, WA14, WA15, NA03, NA06, FA03, FA10, FA13 |
| Noise or space | TA05, TA06, WA10, NA09, NA12, FA02, FA07 |

## 5. Jay's answers (CONFIRMED, 2026-12-28)

| # | Question | Answer |
|---|---|---|
| 1 | The subjects | **Approved, except Money,** which waits until it can rest on current facts. That leaves six |
| 2 | Private subjects | **Chores and being out of work stay private,** including when the quarrel is taken up again |
| 3 | Repeat quarrels and apologies | **They keep the subject until it is settled** |
| 4 | Gap lines | **Written and approved by Jay before subjects are switched on.** Drafts are in section 2 |
| 5 | Which new lines are approved | **Decided by ID,** in section 2 |
| 6 | Alexander's case | **Both changes,** as in section 3, in new worlds only and the same in Python and Rust |

## 6. What remains

1. Step 3's miss on speed and memory. Solved and accepted (Jay, 2026-12-28; [report](../../benchmarks/stage1a-social-speed.md)). Step 4 is accepted, pending his play test. Whether subjects still fit is in [its report](../../benchmarks/stage1a-social-step-4.md). The limits do not change.
2. Argument subjects, next after step 4 ([order](2026-12-24-stage1a-ordinary-life-design.md), section 8), with their 28 lines. Authorized by Jay on 2026-12-28 and built; awaiting his review ([report](../../benchmarks/stage1a-argument-subjects.md)). The weights are trial weights, used in test worlds, and are not approved until he says so.
3. Money as a subject, once household means follow people's work ([step A plan](2026-12-26-m2b-step-a-plan.md), part 5).
