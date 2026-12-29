# Stage 1A: what arguments are about

2026-12-28. **Built as ordered by Jay that day, from the [plan](../superpowers/specs/2026-12-28-argument-subjects-plan.md). Accepted by him the same day (4b25ba3), with the move of "what an act changes" to Rust.** He also approved the weights, for new worlds, and may still tune them. New worlds only. The 24 lines of section 6 were added after this work, on his order, and are accepted (a0980d4). They cost no measurable time ([report](stage1a-asking-people.md), section 4).

**Every limit is met.** The optional move to Rust was needed and is done (section 5). Without Rust, little is left for Part 2.

| Added by social life | Limit | Step 4 (0d5e7c3) | Now |
|---|---|---|---|
| 2,000 people, a year, **without Rust** | 0.2 s | 0.140 to 0.163 s | **0.157 to 0.168 s** |
| 2,000 people, a year, **with Rust** | 0.2 s | 0.068 to 0.077 s | **0.072 to 0.076 s** |
| 100,000 people, year ten, with Rust, measured | 6 s | 5.00 s | **5.02 s** |
| The same with the M1 reference at 12.9 s (estimate) | 6 s | 5.79 s, measured for step 4 | **about 5.8 s** |
| The same with the usual number of children (estimate) | 6 s | | **about 5.9 to 6.0 s** |
| 100,000 people, memory, with Rust | 300 MB | 219 MB | **231 MB** |

**Both estimates are close to the limit.** The computer was fast that day: the reference was 11.2 to 11.3 s, and never near 12.9 s.

## 1. The weights

**Approved by Jay for new worlds (CONFIRMED, 2026-12-28).** He may still tune them.

| Subject | Both under 18 | One under 18 | Both grown | Working together |
|---|---|---|---|---|
| A game | 40 | 0 | 15 | 0 |
| Whose turn, or whose it is | 30 | 35 | 25 | 25 |
| How to do a job | 15 | 20 | 20 | 50 |
| Noise or space | 20 | 30 | 25 | 25 |
| Chores | 25 | 40 | 30 | 30 |
| Being out of work | 0 | 0 | 75 | 75 |

- A weight counts only against the other subjects possible at that moment. They need not add up to 100.
- **Being out of work was raised from 30 to 75,** because it is so seldom possible: in about 7 arguments a year at 2,000 people. Even so it comes up only 15 to 31 times in ten years.
- The weights are under `subjects` in `config/prototype-values.json` and are saved with each world.

## 2. How often each subject comes up

Six worlds of 2,000 people, ten years (seeds 21 to 26), 42,714 arguments. 40% of them take up an older quarrel and keep its subject.

| | Arguments | A game | Whose turn | A job | Noise or space | Chores | Out of work |
|---|---|---|---|---|---|---|---|
| **All, public** | 9,942 | 17% | 29% | 26% | 29% | 0 | 0 |
| **All, private** | 32,772 | 13% | 26% | 23% | 26% | 11% | 0.4% |
| *By age* | | | | | | | |
| Both under 18, public | 1,083 | 42% | 29% | 8% | 22% | 0 | 0 |
| Both under 18, private | 2,569 | 40% | 30% | 6% | 20% | 3% | 0 |
| One under 18, public | 504 | 2% | 46% | 11% | 42% | 0 | 0 |
| One under 18, private | 3,453 | 1% | 31% | 8% | 27% | 34% | 0 |
| Both grown, public | 8,355 | 14% | 28% | 29% | 29% | 0 | 0 |
| Both grown, private | 26,750 | 12% | 26% | 27% | 26% | 9% | 0.5% |
| *By tie* | | | | | | | |
| Household, public | 1,747 | 13% | 36% | 20% | 30% | 0 | 0 |
| Household, private | 12,993 | 10% | 24% | 15% | 23% | 28% | 1% |
| Family, public | 1,236 | 18% | 28% | 23% | 31% | 0 | 0 |
| Family, private | 3,320 | 18% | 29% | 23% | 30% | 0 | 0 |
| Neighbors, public | 3,833 | 19% | 28% | 23% | 30% | 0 | 0 |
| Neighbors, private | 7,483 | 19% | 29% | 23% | 29% | 0 | 0 |
| Coworkers, public | 1,914 | 0.1% | 24% | 49% | 27% | 0 | 0 |
| Coworkers, private | 6,163 | 0 | 25% | 48% | 27% | 0.2% | 0 |
| Schoolmates, public | 1,102 | 39% | 30% | 9% | 23% | 0 | 0 |
| Schoolmates, private | 2,477 | 39% | 32% | 8% | 22% | 0.4% | 0 |
| Former coworkers, public | 110 | 21% | 22% | 25% | 33% | 0 | 0 |
| Former coworkers, private | 336 | 16% | 27% | 24% | 34% | 0 | 0 |

- **A few subjects appear where they could not start,** such as a game between a child and an adult. Those quarrels began earlier, while it was possible.
- **Who argues, when, how often and how they feel afterwards did not change.** Keeping some repeat quarrels private takes the public share of all moments from 23.99% to 23.82%.

## 3. Plain wording

The share of public arguments and apologies shown in plain wording, because no line fits. The same six worlds.

| | Before | Now |
|---|---|---|
| **All public arguments** | 7.6% | **9.0%** |
| Both raise their voices | 6.3% | **8.8%** |
| Only one does | 9.6% | **9.3%** |
| Apologies | 52.8% | **55.0%** |

- By subject now: whose turn 13%, noise or space 11%, a game 8%, a job 3%.
- The plan expected about 9% when both raise their voices.
- **An apology for a quarrel nobody saw uses only wording that shows no subject.** Otherwise the line would give away what the quarrel was about.

### The ten apology lines that show a subject

**Approved by Jay (CONFIRMED, 2026-12-28).** The plan gave a subject to every argument line, but not to apologies. These ten show one. All other apology lines fit any subject.

| Subject | Lines |
|---|---|
| A game | **CX01** passing the ball back · **CX03** puts the sliding tile back · **TX03** another try with the footbag · **FX06** hands over the beanbag |
| Whose turn | **CX11** holds out the puzzle piece · **CX12** “You go first” · **FX05** “Your turn” |
| Noise or space | **CX08** gives room on the bench · **NX01** moves the basket aside · **NX03** turns the cart around |

## 4. Three quarrels from start to finish

**The rule, written before the world was made:** in world 2612, an argument that takes up no earlier one, with everything that follows from it. It has at least three acts and ends settled for both. The first to begin of each kind is shown.

**1. Between two under 18, at home, about noise or space.** Charlie Turner (17) and Brianna Turner (8). All of it is private, so no page shows it.

| Date | What happened | What each made of it (private) |
|---|---|---|
| 2026-04-20 | Charlie starts an argument, and both raise their voices | Charlie blames Brianna. So does Brianna |
| 2026-05-07 | Brianna takes it up again. Charlie, now 18, does not raise their voice | Each blames themselves |
| 2026-05-26 | Charlie apologizes | Brianna accepts |

**2. Between coworkers, about noise or space.** Casey Boyer (44) and Kelly Shah (29), at Fairmont Kitchen 2.

| Date | What happened | On their pages | What each made of it (private) |
|---|---|---|---|
| 2026-02-04 | Casey starts an argument, and both raise their voices | They “raised their voices at each other” (plain wording) | Both think it was Kelly's fault |
| 2026-02-19 | Kelly apologizes | Nothing | Casey does not accept |
| 2028-10-15 | Casey takes it up again | “Turn that radio down,” Casey called. “It's hardly on,” Kelly called back. | Both think it was Kelly's fault |
| 2029-01-17 | Kelly apologizes | Nothing | Casey accepts |

**3. At home, about chores.** Ariel Collins (36) and Keith Collins (39). Chores are always private, so no page shows it.

| Date | What happened | What each made of it (private) |
|---|---|---|
| 2026-02-11 | Ariel starts an argument, and both raise their voices | Each blames themselves |
| 2026-03-02 | Ariel starts it again. Keith does not raise their voice | Each blames themselves |
| 2026-03-12 | Keith apologizes | Ariel does not accept |
| 2027-04-25 | Ariel apologizes | Keith accepts |

## 5. Time and memory

Each figure is the middle of three runs, taken in turn with the version before.

| 100,000 people, year ten, with Rust | Time added | Memory added | Estimate at 12.9 s | With the usual number of children (estimate) |
|---|---|---|---|---|
| First version | 5.46 s | 241 MB | | |
| After a correction in Python: birthdays are looked up only for the young | 5.22 s | 233 MB | 5.8 to 5.9 s | 6.0 to 6.1 s |
| **After the move to Rust** | **5.02 s** | **231 MB** | **about 5.8 s** | **about 5.9 to 6.0 s** |

- **Why the move was needed:** the estimate with the usual number of children was over 6 s. That was your condition.
- **What moved:** only what an act changes, which is feelings, whose fault it was, open quarrels and meeting again. It is in [changing.rs](../../rust/src/changing.rs). Python stays the reference, in `engine/social_changes.py`. The choice of a subject, and every other rule, is still in Python only.
- **How the estimates are made:** step 4 took 5.79 s with the reference at 12.9 s, and the new version adds 0.02 s to step 4. The usual number of children adds about 0.15 s.
- **The save** grows by 10.0 MB in the year, against 9.9 before. The limit is 15 MB.

### Room for Part 2

| | Limit for Parts 1 and 2 | Left now | Left on a slow day (estimate) |
|---|---|---|---|
| 2,000 people, without Rust | 0.2 s | 0.03 to 0.04 s | **0 to 0.02 s** |
| 2,000 people, with Rust | 0.2 s | about 0.12 s | about 0.12 s |
| 100,000 people, time, with Rust | 9 s | about 4 s | about 3 s |
| 100,000 people, memory, with Rust | 300 MB | 69 MB | 69 MB |

**Part 2 will probably not fit without Rust.** Nothing is decided about that. As you ruled, a rough version is measured in Python before its rules are final.

## 6. The 24 lines for declined games, standing up and races

**Approved by Jay (CONFIRMED, 2026-12-28), with new words for FS01, and in the lines file for new worlds.** They show only what was said or done and the answer others could see.

**Plain wording before and after.** Six worlds of 2,000 people, ten years (seeds 21 to 26). Public moments only:

| | Moments | Plain before | Plain now |
|---|---|---|---|
| A declined game | 172 | 172 (100%) | **7 (4%)** |
| Standing up for a brother or sister | 84 | 84 (100%) | **5 (6%)** |
| A race | 15 | 15 (100%) | **4 (27%)** |
| A declined race, always plain | 6 | 6 | 6 |
| All public moments | 31,336 | 16.6% | **15.8%** |

- **Only the words changed.** In all six worlds every other record is the same as with 4b25ba3, and so is every line for anything else.
- 23 of the 24 were used at least once. FP18, for a child and a grown brother or sister, was not: it is for a rare pair. A test shows that it can appear.

### A declined game (12)

| ID | Line | Ages | Place | Who |
|---|---|---|---|---|
| CP16 | {A} held out one end of a jump rope. {B} shook {B.his} head. | 6–12 | Outside school | Anyone |
| CP17 | “Want to play tag?” {A} asked. “No, thanks,” {B} said. | 6–12 | Outside school | Anyone |
| CP18 | {A} held out a marble. “Not today,” {B} said. | 6–12 | Outside school | Anyone |
| CP19 | “Catch?” {A} called, holding up a ball. “No!” {B} called back. | 6–12 | Outside school | Anyone |
| CP20 | {A} drew a tic-tac-toe grid on a napkin and turned it toward {B}. {B} slid it back. “No, thanks.” | 6–12 | Kitchen | Anyone |
| CP21 | “I spy something green,” {A} said. “I’m not playing,” {B} answered. | 6–12 | Kitchen | Anyone |
| CP22 | {A} pointed to the checkerboard on the display table. “One game?” {B} said “No.” | 6–12 | Trading | Anyone |
| CP23 | {A} rolled a toy car toward {B}. {B} put it back on the shelf and said “No, thanks.” | 6–12 | Trading | Anyone |
| CP24 | {A} held out a fist. “Rock, paper, scissors?” “Not now,” {B} said. | 6–12 | Any exterior | Anyone |
| FP16 | “You can start,” {A} said, holding out the chalk. {B} did not take it. “No.” | 6–12 | Outside school | Family |
| FP17 | {A} pushed a paper cup across to {B}. “Drum with me?” {B} pushed it back. “Not now.” | 6–12 and 13–17 | Kitchen | Family |
| FP18 | “Guess which hand,” {A} said, holding out two fists. {B} shook {B.his} head. “Not today.” | 6–12 and 18+ | Any exterior | Family |

### Standing up for a brother or sister (8)

{A} stands up and {B} is the brother or sister. The other child is not named, because the act is saved between these two.

| ID | Line | Ages | Place | Who |
|---|---|---|---|---|
| FS01 | {A} walked over and stood next to {B}. “{B} is with me.” | 6–17 | Outside school | Family |
| FS02 | “That’s enough,” {A} said, standing beside {B}. | 6–17 | Outside school | Family |
| FS03 | {A} stepped in front of {B} and said “Stop it.” | 6–17 | Outside school | Family |
| FS04 | {A} put a bag down beside {B} and stayed there. “Talk to both of us.” | 6–17 | Outside school | Family |
| FS05 | “Leave {B} alone,” {A} called, crossing over to {B.him}. | 6–17 | Outside school | Family |
| FS06 | {A} came to stand with {B}. “I’m staying right here.” | 6–17 | Outside school | Family |
| FS07 | “Hey! That’s my family,” {A} said, and stood next to {B}. | 6–17 | Outside school | Family |
| FS08 | {A} moved up beside {B} and folded {A.his} arms. “Leave {B.him} be.” | 6–17 | Outside school | Family |

### A race (4)

| ID | Line | Ages | Place | Who |
|---|---|---|---|---|
| FR01 | {A} counted to three, and {A.he} and {B} ran for the gate. | 6–12 | Outside school | Family |
| FR02 | “First one to the corner!” {A} called, and {B} ran too. | 6–12 and 13–17 | Any exterior | Family |
| FR03 | {A} and {B} raced two toy cars along the display table. | 6–12 | Trading | Family |
| FR04 | {A} and {B} raced to stack the paper cups. | 6–12 and 18+ | Kitchen | Family |

### What the lines file has for them

- **Two new letters in the IDs:** S for standing up and R for a race.
- **The file is refused, with the line named,** if one of these lines breaks a rule below.
- **Standing up** shows no answer. It fits only outside a school, between brothers or sisters who are pupils.
- **A race** shows that the other took part. It fits only family, with at least one of them 6 to 12.
- **A play line may say that the game was declined,** as help lines already can. A line for asking to join cannot follow a declined game.
- **A declined race keeps plain wording.** A line that names tag or marbles would be untrue for it (CONFIRMED). This is one condition in the engine.

## 7. Checks

Of the work accepted as 4b25ba3:

| | Without Rust | With Rust |
|---|---|---|
| All 758 tests | Pass | Pass |
| 2,000 people, four worlds, ten years: skipped, 90-day steps, 7-day steps, reopened | One world each | The same worlds |
| 100,000 people, year ten in one go | One world | The same |
| 100,000 people, killed three times while saving, then carried on | The same | The same |
| 100,000 people, 30-day steps, reopened after each | Not run | The same |
| Three worlds that 0d5e7c3 made and lived for three years, carried on to year ten | As with 0d5e7c3 | As with 0d5e7c3 |
| The same worlds before and after the move to Rust (four, ten years) | The same | The same |

- **Older worlds:** only the rules number stamped on new events differs, now 12 instead of 11. They have no subjects.
- **With and without subjects:** the same acts, times, feelings, jobs and events. Only the subjects, the lines and the quarrels kept private differ.
- **Private subjects:** two worlds that differ only in them give identical player pages.
- **What an act changes** gave the same result in both versions in 20,000 random cases.
- The save format is now 11, the rules version 12 and the preset 13.

Of the 24 lines, added afterwards:

| | Without Rust | With Rust |
|---|---|---|
| All 759 tests | Pass | Pass |
| 2,000 people, six worlds, ten years, beside 4b25ba3 | The same, apart from the chosen lines | The same |
| 2,000 people, four worlds, ten years: skipped, 90-day steps, 7-day steps, reopened | One world each | The same worlds |
| Three worlds that 4b25ba3 made and lived for three years, carried on to year ten | As with 4b25ba3 | As with 4b25ba3 |
| Each line can appear, and never where its place, age, tie or answer is untrue | Pass | Pass |

The note saved with the rates of a new world also says now that you approved the weights. Nothing reads it. The rules version is now 13 and the preset 14. Speed at 100,000 people was not measured again: nothing new is decided, and a few more lines are tried for each public moment.

Counts and quarrels come from `tools/social_report.py subjects <folder>`.
