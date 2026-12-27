# How people affect each other

**Origin, Stage 1A, M3 design, v1.1, 2026-12-27. Awaiting the owner's review.** It replaces v1.0 and any earlier message with this title.

**The question:** can a player notice a change between two people without being told what either of them feels?

**Status**

- Jay's eleven decisions below are CONFIRMED. Everything else is PROPOSED unless marked, including every number, example, test and part.
- Design only. It authorizes no code, measurement, commit or push. It neither holds up nor authorizes part 3 of step A.
- The speed work is finished: year ten takes 7.89 s, or 9.07 s by the stricter figure, against 9.4 s ([speed plan](2026-12-26-m2b-speed-plan.md)).
- Nothing was run for this document. Its estimates are arithmetic on stated guesses.

**What changed from v1.0**

| Subject | Now | Section |
|---|---|---|
| Four new decisions | Outward acts, wording, bookmark summary, routines | Decisions 8 to 11 |
| Friendship, courtship, partnership, separation | Added, with choices on both sides | 3 and 4 |
| Personality | One strong trait moves an even choice to 67%, not 52% | 2 |
| Old hurts | People reconsider them on their own initiative | 5 |
| Part 1 | Works for family, neighbors and coworkers, in places that exist | 7 |
| How much happens | About 3 public moments for each person in ten years, against about 1.4 | 9 |
| Costs | Higher: 1.8 to 5.7 s and 17 to 33 MB a year | 10 |

## Jay's decisions (CONFIRMED)

1. **Three levels.** Public events include marriages, deaths and jobs. Observable behavior actually occurred in a public setting, such as an argument outside a shop. Private events, feelings and motives never appear in player view.
2. **Where evidence appears.** In the prototype, major public events go in the news feed. Smaller observations appear only on the pages of the people involved, and in the bookmark summary (decision 10). Bookmarks confer no extra knowledge. In the full game, Origin needs a credible source for smaller moments. The means of discovery remains **OPEN**.
3. **Limits of the record.** Report only what was seen. Never imply that contact ended. The wording is in decision 9.
4. **Appearances.** People can conceal feelings and keep up appearances. True observations can mislead. The simulation never fabricates clues.
5. **Two perspectives.** Each person has independent feelings toward the other. Neither has exact access to the other's feelings.
6. **Lasting consequences.** Remembering, hurting, forgiving, trusting again, rebuilding and retaliating are distinct. Forgiveness can coexist with permanent distrust. Elapsed time alone cannot settle a grudge. A lifelong grudge is possible but rare.
7. **Information.** Separate what happened, what someone knows, what they believe and what they tell others. Someone may keep a confidence for life, disclose it selectively, betray it, disbelieve a report or confront someone. Distorted gossip comes later.
8. **What is observable (2026-12-27).** A real outward act in a public setting. No witness is needed in the prototype.
9. **Wording (2026-12-27).** "Last recorded together in 2029", not "Last seen together". The line is left out for people who share a household or workplace.
10. **Bookmark summary (2026-12-27).** Small observable moments also appear there, because they are already on that person's page. They stay out of the news feed, counts and search.
11. **Public routines (2026-12-27).** A public routine, such as regular lunches, is saved once when it starts and once when it stops. The player may read "Often seen together, 2027 to 2029". Never say why it stopped or that contact ended. Private visits never show.

## 1. What the player can read

A small moment appears when three things are true:

1. It happened in a public place (below).
2. Someone there could have seen or heard the act itself.
3. **The act is of a kind that is always shown,** whatever either person felt. If a line appeared only when feelings changed, the line itself would give the change away.

**Kinds that are always shown:** a shared task finished or walked away from, raised voices, an audible apology, someone walking away from an approach, a handshake after a talk, and an accepted invitation to a public place. Greetings and ordinary work together are never recorded. Meetings within a routine are covered by its one line.

### Public places

These already exist in the world. There are no recorded streets, parks, homes or railway stations. A workplace called "Station" is a police or fire station.

| Place | Public? |
|---|---|
| Inside a Trading or a Kitchen, such as Millbrook Trading 3 | Yes. Every settlement has both |
| Outside any other open workplace, such as Harbour School 1 | Yes |
| Inside a school, workshop, farm, depot, office or any other workplace | No |
| At a Clinic, Law office or Care office | Only for people who both work there. For anyone else, the place would hint at a private matter |
| Anyone's home | Never |

### Visibility table

Existing events keep the wording the pages use today. "Both pages" means the two people's own pages and the bookmark summary, never the news.

| What happened | What the player reads | Where |
|---|---|---|
| Two people became partners | "Became partners (Sam …)" | News and both pages |
| A partnership ended | "Partnership ended (Sam …)" | News and both pages |
| Someone started a job | "Hired: Food service worker (initial), Harbour Kitchen 2" | News and their page |
| Someone died, cause not public | "Died", "Cause: unknown" | News and their page |
| Partners moved in together, or one moved out | "Moved", and the household shown on their pages | News and the page of whoever moved |
| They finished a task together | "Dana and Eli carried boxes together outside Millbrook Trading 3." | Both pages |
| Both raised their voices | "Dana and Eli raised their voices at each other outside Millbrook Trading 3." | Both pages |
| One raised their voice | "Eli raised his voice at Dana outside Millbrook Trading 3." | Both pages |
| An apology could be heard | "Dana said 'I'm sorry' to Eli outside Millbrook Trading 3." | Both pages |
| An approach was turned away from | "Eli spoke to Dana outside Millbrook Trading 3. Dana walked on." | Both pages |
| They talked, then shook hands | "Dana and Eli talked and shook hands outside Millbrook Trading 3." | Both pages |
| An accepted invitation to a public place | "Dana and Eli ate together at Millbrook Kitchen 1." | Both pages |
| A public routine that is still going | "Often seen together since 2027." | Both pages |
| A public routine that has stopped | "Often seen together, 2027 to 2029." | Both pages |
| The newest public moment of this pair was in 2029 | "Last recorded together in 2029." | Beside those lines. Left out if they share a household or workplace |
| Friendship, courtship, being turned down, a private quarrel, a promise, a secret, a private visit, avoiding someone, forgiving, trying for a child, pregnancy | Nothing | Nowhere |

### Rules for these lines

- **The act alone chooses the words.** A handshake can follow making up, ordinary politeness or an effort to look civil. All three read the same. Never write "made up", "avoided her", "close friends", "dating" or "clue".
- **No reason is ever shown for a small moment,** not even "Reason unknown". That phrase stays with its approved list ([Stage 1A design](2026-12-24-stage1a-ordinary-life-design.md), section 6.2).
- Quote only words recorded as audible. Whispered content stays private even in a public place.
- **"Last recorded together"** uses the newest public moment, or the end of a public routine if that is later. It is left out while a routine is going. A private visit never changes it. Whether they share a household or workplace is judged on the date being viewed.
- **"Often seen together"** appears once a routine has lasted three months, because "often" is not true on the first day. One that stops sooner is never shown. If it began and stopped in one year, it reads "Often seen together in 2027".
- **Coworkers may have this line** for meetings away from their workplace. People who share a household do not, since it would say nothing.
- **An earlier date hides everything later.** In 2028 the player cannot learn that a routine stopped in 2029.
- **Bookmark summary:** small moments are listed below the larger changes, at most three, then "More on their own page". No number is given, because decision 10 keeps them out of counts. "Latest event" at the top of a profile keeps to the larger changes.
- A later birth never reveals a pregnancy record.

## 2. How personality changes a choice

A choice starts from a real occasion: a request, a shared task, a missed promise, or the person's own initiative. Only options that are possible count: time, place, age, consent and what the person knows. Waiting, declining and walking away are included. The other person decides separately.

**The first trial**

1. Give each possible option a weight from the person's circumstances, needs, aspirations and relationship.
2. Multiply it for personality: a **strongly relevant** trait by 2, a **mildly relevant** one by 1.4. A trait that works against an option divides instead.
3. A deeper quality multiplies by up to 1.25, or divides by as much, depending on how high it is. If a trait already describes the same tendency, only the trait counts.
4. **Limit:** personality never makes one option more than 3 times as likely, beside another, as circumstances alone would. If it would, all its effects shrink in proportion.
5. Draw among the options, keyed to the person and the occasion.

| Two options, for example help or decline | No trait | One strong trait | Strong and mild | All of personality, at most |
|---|---|---|---|---|
| Even | 50% | **67%** | 74% | **75%** |
| Help starts at 1 in 3, because it is costly | 33% | 50% | 58% | 60% |
| Help starts at 1 in 10 | 10% | 18% | 24% | 25% |

- **Nothing is forced.** Every possible option keeps some chance. Personality cannot make an impossible one possible.
- **I read "everything together" as all of personality.** Circumstances can still move a choice further: a heavy cost can make declining far likelier than 75%.
- Two strong traits that disagree cancel out.
- **One choice proves nothing.** Someone Generous helps in about 67% of even choices and someone Selfish in about 33%. The player sees that over several occasions, not one.

### The first 12 traits

| Trait | Strong effect | Mild effect | Used in part 1 |
|---|---|---|---|
| Generous | Helping when it costs time | Offering to put something right | Yes |
| Selfish | Declining help that costs time | Dropping a promise when something better comes | Yes |
| Compassionate | Helping someone who is visibly struggling | Admitting that the other was hurt | Yes |
| Loyal | Standing by family or a friend | Keeping a routine going | Yes, for family |
| Forgiving | Letting go of an old hurt | Accepting an apology | Yes, mild only |
| Vindictive | Holding on to a hurt, or a small payback | Refusing an apology | Yes, mild only |
| Stubborn | Keeping to a refusal | Not being the first to apologize | Yes |
| Diplomatic | A quiet reply instead of a challenge | Apologizing | Yes |
| Impulsive | Answering at once, including in anger | Apologizing soon after | Yes |
| Patient | Waiting instead of challenging | Leaving an invitation open | Yes |
| Outgoing | Inviting someone | Speaking up in public | Yes, mild only |
| Reserved | A private reply instead of a public one | Declining an invitation from someone little known | Yes, strong only |

Twelve traits do not reach everybody. Each person has three of 72, so:

| Traits with an effect | People with at least one | Proposed for |
|---|---|---|
| 12 | 43% | Part 1 |
| 24 | 71% | Part 2 |
| 36 | 88% | Part 3 |
| 48 | 97% | Part 4 |
| 60 | 99.6% | Part 5 |
| 72 | 100% | Part 6. All reviewed before M3 is accepted |

- **Until about part 3, many people differ only through their deeper qualities.** The review of part 1 should follow people who have one of the 12.
- Each trait needs a stated situation and direction. A whole category is never one effect, and an unrelated trait adds nothing.
- Some traits, such as Artistic or Studious, may have little to do with other people. Their reviewed effect may belong to training or work (question 6).
- Demographic identity gives no weight and suggests no trait.

### Deeper qualities

| Quality | A higher value favors |
|---|---|
| Empathy | Helping with visible difficulty, and admitting harm the person understands |
| Ambition | Protecting a job when it competes with a commitment. Helping when it serves a shared goal |
| Integrity | Keeping a promise or a confidence, and admitting a failure |
| Aggression | A direct verbal challenge when provoked. Never physical |
| Sociability | Starting contact or resuming it |
| Curiosity | Asking the source before acting on a report |
| Risk tolerance | Confiding, or courting, when the answer is uncertain |
| Self-discipline | Following through when something more attractive appears |
| Resilience | Trying again after a setback. It never forces forgiveness |
| Adaptability | Offering another time or form of help when plans conflict |

Today only ambition and adaptability affect any choice, and no trait does.

## 3. What people can do

The same action can happen in public or in private. Only section 1 decides what the player reads.

| Action | Who, and why | What can change | What is saved |
|---|---|---|---|
| Help | Someone aware of a need. The other may decline | A task is done or late, time is used, trust may rise | Task, offer, answer, cost and result |
| Argue | Someone aware of a disagreement. The other can walk away | A plan, resentment on either side, or a misunderstanding clears | Issue, each response, results, outward acts |
| Apologize | Someone who thinks they caused harm, even if mistaken | The listener rejects it, reconsiders, or accepts without trusting again | The harm as understood, the answer, any repair offered |
| **Invite** | Someone who wants company. The other accepts, declines or puts it off | Familiarity and affection, separately on each side | Invitation, answer, place |
| **Start or stop a routine** | Either proposes it and both must agree. Either can stop it alone | A standing arrangement begins or ends | One record at the start and one at the stop, with private reasons |
| **Court** | An adult attracted to another adult. The other accepts, declines or needs time | Both sides' attraction and affection, or a refusal to live with | Each step and each answer |
| **Become partners** | Either adult asks. Both must agree | A partnership, and perhaps a shared home | Both decisions, and the public event |
| **Separate** | Either partner, alone | The partnership ends, one may move out, and feelings change on each side | The decision and its reasons, and the public event |
| Make a promise | Someone offers a task and a date, and the other acknowledges it | Both can plan around it | People, task, date, conditions |
| Break a promise | The maker withdraws, or the date passes. It may be unavoidable | The task is undone. The other reacts only once they learn of it | Link to the promise, real constraints, who learned what and when |
| Confide | Someone shares a private matter with a chosen listener | The listener knows a claim and may agree to keep it | Claim, speaker, listener, agreed limits |
| Keep a secret | A holder is asked, or has a chance to tell, and does not | A request closes or a dispute follows | Only an answer that has consequences. Long silence saves nothing |
| Tell a secret | A holder passes a claim to one person | A new listener. Betrayal hurts trust only once discovered | Claim, source, listener, permission, date |
| Avoid someone | Someone expecting to meet changes a plan | A visit is canceled or a task left uncovered | Changed plan, and what the other noticed |
| Make up | Either offers, and both must agree | Contact resumes, even while hurt or distrust remains | Offer, both answers, both effects |

- Completing a promised task counts as help. An agreed new date replaces the old one without a breach. A death ends an obligation without implying betrayal.
- An apology from one side never means both have made up. Ending an unwanted conversation needs no agreement.
- Retaliation stays within ordinary choices, such as declining optional help. Theft, threats and violence wait for the Crime milestone.

## 4. Friends and partners

### How each begins and ends

| Stage | One person's choice | The other person's choice | If they differ |
|---|---|---|---|
| Friendship | Invite, invite again, or let it rest | Accept, decline or put off | Each decides privately whether the other is a friend. One may think so while the other does not |
| Drifting | Stop inviting, or stop accepting | Ask why, keep trying, or let it go | One may stay attached |
| Courtship | Show interest, from attraction | Return it, turn it down, or wait | Interest ends or goes unreturned. They may stay friends |
| Partnership | Ask | Agree, refuse, or say not yet | No partnership. The courtship may go on |
| Separation | Leave | May ask to try again, but cannot prevent it | It ends. Trying again later needs both |

### What each looks like from outside

| What is really happening | What the player may read | What else it could be |
|---|---|---|
| Two people become friends | "Dana and Eli ate together at Millbrook Kitchen 1.", later "Often seen together since 2027." | Relatives, colleagues, a courtship, or a duty |
| Two people are courting | **Exactly the same lines as friends** | Friendship |
| Someone is turned down | Usually nothing. In public: "Sam spoke to Dana outside Millbrook Trading 3. Dana walked on." | A quarrel, or being in a hurry |
| They become partners | "Became partners". Perhaps "Moved", and a shared household | Not in doubt, but never why |
| A partnership is in trouble | Nothing, unless they raise their voices in public | Any other argument |
| They separate | "Partnership ended". Perhaps "Moved" | Never why, or who decided |

### Rules

- **Attraction and courtship are between adults only (CONFIRMED).** Both must be 18 or over. Attraction is never worked out, stored or generated for anyone younger. When someone turns 18, nothing from before counts towards it.
- Attraction is never possible between close relatives by birth or adoption, or between someone and a person who was their guardian or carer.
- Each step needs both to agree. Ending needs one.
- Nobody has to have friends or a partner. A life without either is complete. No rate is adjusted to pair people up.
- In these parts a person with a partner does not court anyone else. Affairs are left for later.
- **Marriage has no record of its own in the prototype.** Partnerships are the public event (question 7).
- Partners may move in together, which is a simple move already approved for M3. Separating needs one more (question 2).
- Friendship is open to anyone from 6. Up to 12 it grows from school and home, without the full set of actions. From 13, when beliefs form, a person has all of them except courtship and partnership.

## 5. What sticks, and who knows

**Feelings, separately in each direction:** trust (would I rely on you?), affection (do I want to be close to you?) and resentment (does this still weigh on how I treat you?). Familiarity joins in part 2, because friendship needs it, and attraction in part 4. Respect, loyalty and fear come later. Values run from 0 to 100. Nobody can read another person's values.

| Question | What is kept |
|---|---|
| Do I remember? | A personal memory that points to the event, with my interpretation. I may remember without resenting |
| Does it still hurt? | Current resentment. There is no second, permanent hurt score |
| Did I forgive? | A dated, private decision about one grievance. It may still hurt. A later injury is separate |
| Do I trust again? | Only what the other person actually does can restore trust |
| Are we rebuilding? | Agreed plans and what each really does. Affection and trust move at different speeds |
| Did I retaliate? | A real act, with that motive saved only if it contributed |

- **An experience changes a person once, when it happens** ([N-012](../../npc-system.md)). Later choices read the present feelings and never count the old injury again. Hearing the same report twice does not hurt twice.
- If a memory fades, the event and the resulting feelings stay.

### Reconsidering an old hurt

**From time to time, someone thinks about an old hurt again on their own.** It uses the initiative each person already has, about twice a year on average.

| | First guess |
|---|---|
| How often | At about 15% of these moments, so roughly once in three years, and one hurt at a time |
| Other occasions | An apology, a kindness, a request, a new explanation, or a loss in the family |
| What they may choose | Hold on to it, ease it, forgive it, try to make up, or think worse of it |
| What makes letting go likelier | Forgiving, resilience, fair treatment since, a shared family or friend, or learning it was not deliberate |
| What makes it less likely | Vindictive, Stubborn, a repeated injury, or no sign of regret |

**Time alone still settles nothing.** Resentment falls only through a dated decision or a new experience, and both are saved. Someone who chooses to hold on each time holds on for life.

**The check: serious grievances still held after 20 years.** Expect fewer than 1 in 10. It is a check, not a quota: no hurt is removed to meet it.

- **Serious** means that one event took resentment to 50 or more. **Still held** means not forgiven, with resentment toward that person still at 50 or more.
- Count grievances whose holder is alive 20 years later. Report holders who died sooner separately. Include those where the other person has died.
- Show the number behind the share, by personality. With fewer than 50 cases, report the count and draw no conclusion.
- Above 1 in 10, find the cause and report it. Near zero is also a finding, because a lifelong grudge must remain possible.

**Why fewer than 1 in 10 is plausible:** assume a hurt is reconsidered 0.4 times a year, counting every occasion.

| Chance of letting go each time | Still held after 20 years |
|---|---|
| 1 in 5, someone Vindictive or Stubborn | 20% |
| 1 in 3, typical | 7% |
| 1 in 2, someone Forgiving | 2% |

### Who knows what

Dana tells her sister she has accepted a job and asks her to keep it private. Her sister agrees, then tells Eli. The engine holds the acceptance. The sister knows what Dana told her. Eli knows only that his sister said so, and may doubt it. Dana does not learn that it was passed on. The player reads nothing until Dana starts the job.

- Each claim is kept once, with separate records of who heard it, from whom, when, and whether they believe it. It is passed on unchanged, to one chosen person at a time.
- Nothing spreads to a household by itself, and nobody can trace a source they were not told about.

## 6. What a save keeps

**Keep a moment when it changes a decision, plan, resource, relationship, promise, memory or belief, or when it is of a kind that section 1 always shows.** Never create one to make a page more interesting.

- **One event for each moment:** date and order, people, occasion, the options that were possible, reasons that really contributed, result and changes. Text is written when read.
- **Two sets of effects,** one for each person. Up to 20 important memories each, as already planned. An open promise or confidence is never dropped to make room.
- **The outward act separately:** who was visible, what they did, where and when. Both pages read the same record. The player gets no internal ID, action name, cause or sign that something was left out.
- **Routines:** one record at the start and one at the stop. Private standing visits are stored the same way and never shown. Single meetings are not saved.
- **Reading changes nothing.** Neither view creates a witness, draws a random number, alters a memory or fills in a missing reason.

**The present code needs these changes when this is built:**

| Now | Needed |
|---|---|
| Every kind on the player's allow-list also reaches the news | A second list for small moments, read only by a person's page and the bookmark summary |
| Family links have a start but no end | An end date for partnerships, so that a former partner can be shown |
| Households and settlements are not kept for past dates | Dated households, so that decision 9 also holds when viewing an earlier year. M3's moves need them too |
| The bookmark summary says "N earlier, on their own page" | That number counts only the larger changes |

## 7. Playable parts

These are the social parts of M3 only, played in the ordinary region of 2,000 people. Follow people in player view first, then compare the same dates in developer view. A prepared case is labeled **fixture** and never counts as proof that people do it on their own.

| Part | What is added | What Jay can see, and what the review must show |
|---|---|---|
| **1. Two accounts of one encounter** | Help, argue, apologize. Trust, affection and resentment. The first 12 traits | The same public act on two people's pages and not in the news, and two different private reactions. It works for people without jobs |
| **2. Friends** | Invitations, friendship, drifting, public routines, familiarity | A pair often seen together, then no longer. One may stay attached |
| **3. A promise comes due** | Promises, avoiding, forgiving, payback, making up, memories, reconsidering old hurts | Someone helps again in public while privately refusing to rely on the other |
| **4. Partners** | Attraction, courtship, partnership, moving in, separating | A courtship that looks like a friendship, and a refusal. Then partners, and a separation nobody explains |
| *Births are switched on* | *Existing M3 work, with its own conditions* | |
| **5. A confidence travels** | Confide, keep, tell, ask directly | Two cases that look identical, only one with a betrayal |
| **6. A family responds** | A parent's example, hopes or pressure, through existing aspirations | Siblings who agree, differ or choose neither. No copied aspiration and no public sign of pressure |

- **Why friendship is second, not first:** it grows from feelings, and part 1 creates them. Nothing else comes between.
- **Order within M3:** the privacy audit and the confirmed first task ([births and deaths without reloading](2026-12-26-births-deaths-memory.md)) still come first. That task makes births fast. It does not have to switch them on.
- Each part ends with a report and waits for Jay.

### Part 1 in detail

**Who meets whom,** using only what the world already knows:

| Tie | Who counts | Example occasion | Place |
|---|---|---|---|
| Household | People who live together | Shopping, and disagreeing about who carries it | Millbrook Trading 3 |
| Family elsewhere | Parents, grown children, brothers and sisters | A request to help carry something | Outside a Trading or Kitchen in either settlement |
| Neighbors | Nearby households (below) | A heavy load, or a complaint | The same |
| Coworkers | People at one workplace on that date | A delivery to unload, and who stays to finish | Outside that workplace |
| Schoolmates | Pupils from 13 of one settlement who started school within a year of each other | Carrying things for a school event | Outside that settlement's school |

- **Neighbors:** the world stores no addresses. Each settlement's households would be split into fixed groups of about ten by a keyed draw, and a new household joins one. The groups are never shown to the player and follow no other fact about people (question 3).
- **People without a job** meet family, neighbors and their household. The review follows at least one retired person, one adult out of work, one pupil and one person living alone.
- Many older people have no recorded parents or siblings, so neighbors matter most for them.

**The first case:** two people have a load to move and disagree about who stays to finish. One may help, challenge or leave. After a challenge, either may apologize at the next occasion. One may be grateful while the other resents the lost time.

**The test:** can Jay point to a real change, give two plausible explanations and say what is missing? If only developer view shows anything, look at the occasions for public acts. Never add an incident or reveal a motive to pass.

## 8. Example: Dana and the bakery

**A fixture, not a result.** Dana and her brother Eli are adults in different households in Millbrook, and work at different places. Ruth is their mother.

| When | What the engine saves | What the player reads |
|---|---|---|
| March 2027 | Dana and Eli agree to have Sunday lunch at Millbrook Kitchen 1. One record | From June, on both pages: "Often seen together since 2027." |
| May 12, 2029 | Dana helps Eli unload supplies. He is readier to rely on her | Both pages: "Dana and Eli carried boxes together outside Millbrook Trading 3." |
| May 19 | At home, Dana promises to help him set up on June 8. He cancels his other helper | Nothing |
| May 25 | Dana accepts a job in Harbour that starts on June 8. Steady pay matters more to her here. She does not warn him | Nothing. An accepted offer is private |
| June 8 | She starts work. The help does not come. Eli's trust falls and resentment rises, but affection stays. He does not know why. Dana feels as close as before | News and Dana's page: "Hired: Food service worker (initial), Harbour Kitchen 2" |
| June 17 | Eli stops the lunches instead of asking her about it. One record, with his reasons. Dana notices, and does not know why | Both pages: "Often seen together, 2027 to 2029." and "Last recorded together in 2029." |
| 2030 to 2038 | Twice Eli thinks about it again. He holds on, then forgives without telling her. He still would not rely on her | The same two lines. A private call or making up at home would change nothing here |
| June 2039 | Ruth's illness stops her work on June 10. Both children are told. Dana comes to help. Eli cannot get away from his shift | Ruth's page, June 10: her illness. Nothing about either visit |

**The last row is the test.** A player may think Eli stayed away because of 2029. Here that is wrong. In a second fixture the old hurt does play a part, and every public line is identical. The engine never uses the player's guess.

**What this needs:** Ruth's illness and care belong to M4. The bakery is a one-off task, because owning a business is not in the prototype. Shifts, message systems and travel are not modeled, so the arrival at a station in v1.0 is gone.

## 9. How much one person's life shows

**v1.0 implied 0.6 consequential moments for each person a year:** 30,000 moments, two people each, among 100,000. With the public share below, that is about 1.4 public moments in ten years, and at least a quarter of people would have none.

**The estimate for one person aged 13 or over, in ten years.** Every input is a guess to be tested by play.

| | Low | Expected | High |
|---|---|---|---|
| Own initiative that turns to someone. People have about 20 such moments in ten years | 6 | 10 | 16 |
| Someone else turns to them | 6 | 10 | 16 |
| Shared tasks and requests | 3 | 5 | 8 |
| **Occasions** | **15** | **25** | **40** |
| Share with a consequence | 40% | 50% | 60% |
| **Consequential moments, public or not** | **6** | **12.5** | **24** |
| Share that is in a public place and of a visible kind | 15% | 24% | 30% |
| **Public moments** | **0.9** | **3** | **7** |
| People with none, at the very least | 41% | 5% | under 1% |
| **Public routines started** | **0.5** | **1** | **2** |

**So a bookmarked person would show about three small moments and one routine in ten years,** beside about two larger changes for someone of working age. The last-but-one row assumes that everyone is alike. Real people differ, so more will have none.

**What drives the number, strongest first:**

1. **How often initiative turns to people.** The existing timer is not made faster. About half of the moments that do not turn to work would turn to someone. Looking for work comes first, so job searches do not fall.
2. **Who is within reach.** Someone living alone without a job has only neighbors, and perhaps family.
3. **Whether anything changes.** Many occasions end with nothing worth keeping.
4. **Whether it is in public.** Reserved people choose private replies, so their pages stay quieter.
5. **Routines lower the count of single moments,** because regular meetings become one line.

**After each part, report the real numbers** by age and by work, household and settlement, with the share of people who have none. If life is too quiet, find which of the five is responsible and bring it to Jay. **Never add an event to reach a number.** Small moments are counted apart from the quiet-lives check, which keeps counting work and school only.

## 10. Time and save size at 100,000 people

**These are guesses about unbuilt work, not measurements. Limits are decided after measurement.**

### The expected year

About 85,000 people are 13 or over. That gives 106,000 occasions and 180,000 decisions a year: about 1.6 for each occasion, plus 10,000 for old hurts. It also gives 53,000 consequential moments, against 30,000 in v1.0.

| Added time | Basis | Seconds a year |
|---|---|---|
| Finding contacts and weighing options | 180,000 × 4–12 microseconds | 0.72–2.16 |
| Deciding and saving results | 53,000 × 15–45 microseconds | 0.80–2.39 |
| Routines starting and stopping | 8,500 × 15–45 microseconds | 0.13–0.38 |
| Writing to disk | Allowance, unchanged from v1.0 | 0.20–0.80 |
| **Total** | | **1.8–5.7** |

| Added size | Basis | MB a year |
|---|---|---|
| Moments, reasons and outward acts | 53,000 × 240–480 bytes | 12.8–25.5 |
| New feelings toward someone | 20,000 × 64–128 bytes | 1.3–2.6 |
| Memories and knowledge | 27,000 × 64–128 bytes | 1.7–3.4 |
| Routines | 8,500 × 100–200 bytes | 0.9–1.7 |
| **Total** | | **17–33** |
| Starting relationships, once | 4 for each person × 64–128 bytes | 26–51 MB |

| Case from section 9 | Moments a year | Seconds a year | MB a year | v1.0 |
|---|---|---|---|---|
| Low | 25,500 | 1.2–3.7 | 8–17 | |
| **Expected** | **53,000** | **1.8–5.7** | **17–33** | 1.05–3.35 s, 8.8–17.6 MB |
| High | 102,000 | 3.0–9.2 | 31–62 | |

### Beside what is already there

| Year ten, seconds | Measured basis | Stricter basis |
|---|---|---|
| Now | 7.89 | 9.07 |
| The rest of M2, expected ([step A plan](2026-12-26-m2b-step-a-plan.md), section 6) | 1.7 | 1.7 |
| Births and deaths at their aim of 0.5 s a quarter | 2.0 | 2.0 |
| **Before any social part** | **11.6** | **12.8** |
| With the expected social parts | 13.4–17.3 | 14.6–18.5 |

- **M3 as designed would not fit in 12.0 s.** By the stricter figure, M2 with births and deaths already passes it. Whether 12.0 s covers M3 is still to be decided after the speed check.
- **Size:** saves grew by 5.0 to 6.3 MB a year before step A. Steps A and B should add 4 to 5. With the social parts that is **26 to 45 MB a year,** against an aim of 25 and 50 as the point to investigate. The high case would pass 50.
- A century of the expected case alone would add 1.7 to 3.3 GB.
- The starting save was 289 MB, already above its aim of 250. Starting relationships would bring it to 315 to 340.
- **What moves the cost most is the number of moments:** each 10,000 more a year costs 0.15 to 0.45 s and about 2.4 to 4.8 MB.
- Not counted: births, deaths, other systems, backups and temporary files.

### Measuring before building (needs its own approval)

1. After births and deaths are fast, take copies of a 100,000-person world near year ten.
2. Compare the unchanged world with invented social work at the expected level, and again at twice that. Include quiet people and busy ones.
3. Three runs of each in alternating order, under the [benchmark rules](2026-12-25-m2b-plan.md) in force. Report time, memory, and size by kind of record.
4. Check that stepping, skipping, reopening and interrupting give one world.
5. Bring the results to Jay, who then sets the limits. Savings come first from smaller records and fewer writes, never from less activity, lost history or favoring people who are watched.

## 11. Checks

| Test | Required result |
|---|---|
| Same outward act, different private causes | Identical pages, links, bookmark summary, news, counts and exports |
| A friendship and a courtship with the same public acts | Identical in player view |
| Small moments | On both people's pages and in the bookmark summary. Never in the news, search or any count |
| Never viewed, bookmarked, inspected often, or opened in developer view | The same world |
| A private visit after a public meeting | "Last recorded together" does not change |
| Two people who share a household or workplace on the viewed date | No "Last recorded together" line |
| A routine starts and stops | Two records. The line gives years only, on both pages, and an earlier date does not show the stop |
| Many even choices with one strong trait | About 67%. Never above 75% from all of personality, and every possible option is sometimes chosen |
| Unrelated traits and demographic identity | No effect |
| Someone under 18 | No attraction, courtship or partnership, in any record |
| One person wants to court, partner or make up, and the other does not | It does not happen |
| One partner wants to separate | It happens |
| Nothing happens for 20 years after an injury | Resentment is unchanged. Any fall has a dated decision or experience behind it |
| A forgiven breach, then a lost memory | Still forgiven. Trust may stay low. The old injury cannot count again |
| A promise missed, explained, then mentioned again | One missed promise. The explanation can change belief once |
| A secret told to one sibling | Only that sibling learns it, and may doubt it. No sign for the player |
| People without jobs in part 1 | They have occasions with family, neighbors or their household |

## 12. Conflicts

**Between Jay's decisions and existing documents.** The decisions win. After approval, these documents need the change. None has been edited yet.

| Existing text | Conflict | Change after approval |
|---|---|---|
| Stage 1A 6.2: friendship, courtship and quarrels are private, and any kind without a row is hidden | Decisions 1, 8 and 11 show outward acts and routines | Keep the relationships and the quarrel private. Add rows for outward acts, routines and "Last recorded together" |
| Stage 1A 6.2: the neighbor "witnesses nothing private", and what it sees is fixed by the kind of event | The same act may now happen in public or in private | Visibility follows the kind of act and the place |
| N-012: only facial expressions and walking speed are confirmed | Decisions 1 and 4 extend it to public social behavior | Record the extension as confirmed for this |
| MYS-003: who was present is open | Decision 8 needs no witness | Stays open for incidents. A small moment records only the people involved |
| v1.0: small moments stay out of bookmark summaries | Decision 10 | Changed here |
| Decision 1 names marriage as public | The prototype records partnerships only | Question 7 |

**Between the proposals and existing plans**

| Existing plan | Conflict | Proposal |
|---|---|---|
| Step A plan, section 9: build births and deaths first, then measure relationships | Partnership is to come before births | Do the confirmed speed task first and switch births on after part 4. Relationships are measured before part 1 |
| M3's simple moves are partners moving in, grown children leaving and a child running away | A separation often needs someone to move out | Question 2 |
| All 72 traits before M3 is accepted | Some affect work or learning, whose rules are accepted and balanced | Question 6 |
| N-009: directly contradictory traits should generally be avoided | The generator only avoids repeats, so about 2 people in 2,000 are both Forgiving and Vindictive | They cancel in the choice. Decide which pairs to exclude when all 72 are reviewed. Existing people keep their traits |
| N-009 calls the three traits "displayed" | Stage 1A hides them | Stay hidden |
| Stage 1A 4.1 lists respect and familiarity | Part 1 uses three feelings | Familiarity in part 2, respect later in M3 |
| N-012 allows imperfect memory | Decision 7 defers distorted gossip | People may doubt a report but pass it on unchanged |
| The 2% share of same-sex couples "says nothing about how relationships form later" | Part 4 needs a rule | Question 1 |
| The quiet-lives check counts public events that a page would show | Small moments would make lives look busier | Count them apart |
| 12.0 s and 25 MB a year | Section 10 | Decide after measurement |

## 13. Questions for Jay

Questions 3 to 5 are needed before part 1, and 1, 2 and 7 before part 4.

1. **Who can be attracted to whom?** I recommend a private preference for each adult, drawn once at 18 and never shown or used for anything else. Starting couples would get one that fits them. The shares would be your prototype values.
2. **When partners separate, may one move out within the region?** I recommend yes, as a fourth simple move. Children would stay in one home that both parents agree on, or with the parent who stays if they cannot agree. Both remain parents.
3. **Are fixed, invisible groups of about ten households acceptable as neighbors?**
4. **Does the inside of a Trading or Kitchen count as public?** I recommend yes. Otherwise meals and shopping never show.
5. **Is about three small public moments and one routine in ten years a good first aim to test?** It costs about 1.7 to 1.9 times the v1.0 estimate, in time and size.
6. **May a trait's reviewed effect be on work or learning?** I recommend yes for traits that have little to do with other people. Their effects would be tested against the accepted job balance first.
7. **Should marriage be separate from partnership in the prototype?** I recommend not yet.

**Still open from before:** the limits for M3's time and size, after measurement, and how Origin discovers small moments in the full game.

**Settled since v1.0:** its questions 1 to 3 by decisions 8, 9 and 11, and its question 4 by the proposals in sections 2 and 5.

**Sources:** [N-009, N-010, N-012 and N-015](../../npc-system.md), [C-001](../../npc-catalogs.md), [mysteries](../../mysteries.md), [Stage 1A design](2026-12-24-stage1a-ordinary-life-design.md), [M2B plan](2026-12-25-m2b-plan.md), [step A plan](2026-12-26-m2b-step-a-plan.md), [part 2 results](../../benchmarks/stage1a-m2b-step-a-part-2.md), [speed plan](2026-12-26-m2b-speed-plan.md), and the present code on `phase1/stage1a-m2a`, which was read but not run.

**Stop for review. Nothing here is authorized for code.**
