# Families, first part: births, deaths and leaving home

2026-12-28. Asked for by Jay that day, as a document only. **On hold since later that day (CONFIRMED, Jay): nothing to build. It now comes third, after the handwritten theft case and theft in the living world.** **Since 2027-01-01 (CONFIRMED, Jay) it comes after friends and partners** ([plan](2027-01-01-friends-partners-and-who-knows-what.md)), so its forecast without new couples must be worked out again. **Nothing here is authorized for code.** Everything is PROPOSED unless marked CONFIRMED, including every number and every line. The order it belongs to is CONFIRMED ([Stage 1A design](2026-12-24-stage1a-ordinary-life-design.md), section 8).

## In short

- **Births dry up without partners.** New couples cannot form yet, so births fall from about 28 in the first year to 7 in the tenth, and to none after about 25 years. A world left running to 2126 would keep about 20 of its 2,000 people. Ten to fifteen years are worth playing. A century is not, until partners are built.
- **Smallest version of death that feels true:** adults only, one risk by age, two public causes: old age and illness.
- **No child is ever without a carer.** The carer is named in the same moment as the death. In 2,000 people about 3 children in ten years lose their last parent, and one of them has no adult relative who could take them in.
- **Leaving home is the most frequent change:** about 20 a year, against 22 deaths.
- **Following 20 people, a player would see** about 3 births, 2 deaths and 2 moves among them in ten years, and about 11 more in their close families.
- **First to build:** dated households with leaving home. It adds something to watch and ask about, and it needs no birth or death.

## Jay's notes for later (CONFIRMED, 2026-12-28)

The rest of this document is as it was written, apart from the EXAMPLE's argument, which is corrected. **Where it differs, these win:**

1. **Spread births more evenly over the first years.** The proposed game rate gives 28 in the first year and 7 in the tenth. The rates in section 7 have to be worked out again.
2. **Use no household means,** because they never change. This removes them from who waits with a child (section 1) and from who leaves home (section 4).
3. **Show no "Reason unknown" when a grown child leaves home.** A public reason is still shown if there is one. Otherwise nothing is said.
4. **The EXAMPLE's argument was about money,** a subject that is on hold. It is now about noise at home.

## Questions for Jay

| # | Question | Suggested answer |
|---|---|---|
| 1 | From what do people die? | **Old age and illness, adults only** (section 2). No accidents and no deaths of children in this part |
| 2 | Real rates or game rates? | **Births: game rate, 1.6 times the real one. Deaths: real. Leaving home: real** (section 7). Births need it most, because they run out |
| 3 | Is it acceptable that births run out? | **Yes, for play up to about 15 years,** with a note on the overview. Otherwise partners must come before the runaway child |
| 4 | Who cares for a child who has lost both parents? | The order in section 3: other parent, grown brother or sister, grandparent, aunt or uncle, then a family in the same town |
| 5 | May a carer refuse? | **Not in this part.** Refusing needs feelings about caring that do not exist yet. The saved reason is honest: "closest who could" |
| 6 | Who has children? | **Couples of a woman and a man who already exist.** About 12 couples in each world are of one sex. Adoption by choice comes later, with partners |
| 7 | Shortest time between two births | **18 months.** The engine now has 300 days, a test value |
| 8 | What happens to a pregnancy when the parent dies? | **From week 28 the child is born that day. Before that it is lost.** Expect one such death in many decades |
| 9 | Whose last name does a baby get? | **The name both parents share. If they differ, that of the parent who gave birth** |
| 10 | Can someone who left move back? | **Not in this part.** Ask again after the play test |
| 11 | Signs of loss | **One:** for 60 days others offer help more often, and the bereaved argue less (section 6) |
| 12 | The new public lines | The table in section 5, one by one |
| 13 | The limits | The table in section 8 |
| 14 | A runaway child: may an answer bring them home sooner? | **No, not in the first version.** Asking keeps changing nothing (section 9) |
| 15 | Runaways: how old, and how often? | **13 to 17, about one every two years in a world,** as a first guess. I have no real figure to compare |

## 1. Births

### How a couple decides

**Each of the two decides alone, about once a year, on a date of their own.** A pregnancy is possible only while both say "try".

| Answer | What it means |
|---|---|
| **Try** | Would like a child now |
| **Wait** | Would like one, but not now |
| **No** | Wants no more children. It can change, but seldom does |

- **A private wish.** Each adult has a number of children they would like, from 0 to 4, drawn once. It is never shown, hinted at or counted. Nobody is pushed towards parenthood, and wanting none is an ordinary answer.
- **What makes someone wait:** the youngest is still small, one of them is out of work or looking, means are low, or a parent has just died.
- **What makes someone try:** a wish not yet met, steady work, an aspiration about family.
- **What never counts:** the cap, the number of people in town, a bookmark, or that a town needs children.
- If one says "try" and the other does not, nothing happens. Both private answers are saved with their reasons.

### Pregnancy

- **Private from beginning to end,** and afterwards ([Stage 1A](2026-12-24-stage1a-ordinary-life-design.md), section 6.2). No page, count or date says that a couple is trying, waiting or expecting.
- While both try, each month has a chance that falls with the age of the parent who would carry the child, and ends at 45.
- About 38 weeks later the child is born. The date varies by a few weeks.
- **A second pregnancy during one is refused.** The engine allows it today, and this must be corrected first.
- **At least 18 months between births.** Twins are exempt, and so are half-siblings through a father, as already confirmed.
- **Twins:** about 1 pregnancy in 65. Both places are reserved at conception, before the parents know (A127). No triplets.
- **Not in this part:** miscarriage, stillbirth, premature birth and the death of a baby. The world is kinder than the real one here, and I would leave it so.

### The rule when a pregnant parent dies (W-006)

The confirmed rule keeps the places while restoration or a viable outcome is possible. **Nobody can be restored in the prototype, so it is settled at once.** The engine saves which of the two it was:

| Weeks of pregnancy | What happens |
|---|---|
| 28 or more | The child is born that day and takes their place. The other parent is the carer |
| Fewer | The pregnancy is lost and its place is free again. **Nothing about it is ever public** |

Today the code marks these cases `needs_canon_review`. That has to go before births are switched on.

### The living cap of 2,600

- A conception needs a free place for every child expected. Without one it does not happen, and nobody's wishes change (A133).
- A death frees its place at once ([N-016](../../npc-system.md)).
- **It should not matter.** In the forecast there are about 2,011 people after one year and 1,951 after ten. The cap still needs a prepared test, because no ordinary world will reach it.
- **The margin for twins is OPEN in [W-006](../../worldbuilding.md).** I suggest none for the prototype, because the exact number is reserved.

### What a newborn needs that the engine does not give yet

| Missing | Proposal |
|---|---|
| A name. The page now says "Person" and a number | Drawn by the confirmed name rules, saved with the birth |
| A date for starting school, and beliefs at 13 | Set at birth, by the rules every child already has |
| A carer | The parents, from the first second |

## 2. Deaths

**Recommended: one risk by age, for adults, and two causes.**

| | Old age only | **Recommended: old age and illness** | A full health system |
|---|---|---|---|
| Who dies | People of 75 and over | Anyone from 18, rarely when young | Anyone |
| Deaths a year in 2,000 people | About 13 | **About 22** | About 22 |
| Children lose a parent | Hardly ever | **About 2 a year** | About 2 a year |
| Feels true? | No. Nobody would lose a parent young | Yes | Yes |
| Needs | One rule | One rule | Sick leave, care and recovery: M4 |

- From 75 the public cause is **old age**. Below that it is **illness**. The engine saves which, on the day.
- **The illness is sudden in this part.** Nobody is ill first, misses work or is cared for. M4 brings that. The page must not suggest anything else.
- **Two causes and no more are used.** "Injury" stays free for M4 and "unknown" for anything the engine cannot say.
- No illness is ever named. The rule allows it only if it was already public.
- **It never looks at who is followed, at grief, or at how a story is going.**
- Each person's date depends only on the person and the year, so a skipped and a stepped world agree.
- A death already ends the job, search, applications and accepted job, and advertises the post. This is built and tested ([report](../../benchmarks/stage1a-births-deaths-numbers.md)).

**Still to settle in the code:** the open school record of a pupil or student who dies, and feelings and quarrels with someone who has died. Those stay as they are: a quarrel with the dead is never settled.

## 3. Children whose parent dies

**The rule: the carer is named in the same moment as the death. There is no hour without one.** If the engine could not find anyone, the death itself would not be saved and the world would stop with an error, so a gap can never pass unseen.

**Who, in this order.** Only living people from 21 to 74 in the three towns, and nobody whose home would then have more than four children:

| Order | Who | The child lives |
|---|---|---|
| 1 | The other parent, by birth or adoption, wherever they live | Where they are, if that parent is there. Otherwise with that parent |
| 2 | A grown brother or sister | With them |
| 3 | A grandparent | With them |
| 4 | An aunt or uncle | With them |
| 5 | A couple of 30 to 60 in the same town, nearest first: the same neighbors, then the town | With them, as their ward |
| 6 | Any adult who fits, in the same town and then in the others | With them, as their ward |

- **Among people equal in order,** whom the child knows and likes best comes first. The world already saves that.
- **Brothers and sisters stay together.** The limit of four gives way before they are parted.
- **Row 5 will hardly run dry:** Oakridge, the smallest town, has about 40 couples of 30 to 60. Row 6 is there so that no rule depends on luck. For the first four rows the limit of four does not count.
- If the carer dies later, the same rule runs again. If both parents die in the same second, it runs once, after both.
- **One parent only:** of 469 children, 120 have only one recorded parent. For them, one death is enough. 142 have no adult relative besides their parents.
- A carer is saved as a **guardian**. Parents stay parents. Nobody is adopted automatically.
- The child stays in school. If the new home is in another town, they change school that day.
- At 18 the care ends and no line says so. They stay in the home until they leave it.

**What it costs in feelings** is left to the child: no loss of trust is invented for the new carer.

**What the page says**

- **The child's page:** "Now cared for by June Reed", dated the day of the death, with a link to the death as its reason. That is the one reason the rules allow for a change of carer. Beside Household: the new home. In the family list, June is shown as "carer".
- **The carer's page:** "Now caring for Maya Reed".
- **Never:** "orphan", why it was this person, or who else was possible.

## 4. Leaving home

**Who:** anyone from 18 who lives with a parent or carer and has finished or left high school. That is about 104 people at the start, and about 25 more turn 18 each year. Nobody over 25 lives with a parent in a starting world, so the first years have only young leavers.

**When:** they think about it about once a year, on a date of their own, and when something changes: a job, the end of school, or a quarrel at home.

**Why.** The reasons that weighed most are saved that day:

| Makes leaving likelier | Makes it less likely |
|---|---|
| A job, above all in another town | No job. It stays possible |
| Resentment at home, or a quarrel never settled | Low means at home |
| Traits such as Independent or Curious, if they are reviewed for it | A parent left alone, or a recent death at home |
| Being older. From 25 the odds rise | A brother or sister under 18 who depends on them |

**Where:** the town where they work, more often than not, if it is not their own. Otherwise their own town, and sometimes one of the other two. About 24% of people in work already have a job in another town. **Nobody leaves the three towns.**

**With whom:** alone, or with a brother or sister who has already left, if both agree. Not with friends or partners, because those do not exist yet.

**No homes, rents or addresses are modeled.** There is always a place to live. That is a simplification the page should not dress up.

### Dated households

- **One row for each stay:** person, date, household. Moves, births and changes of carer each write one.
- **An earlier year then shows who lived where.** Before the world begins it stays "Not recorded" (CONFIRMED).
- A widow or widower stays in the home. The person who died leaves it on that date.
- When the last person dies or leaves, the household ends. Its past can still be read.

### What a move changes

| | |
|---|---|
| **Neighbors** | The new home joins a group where it now is (CONFIRMED, decision 12 of the [M3 design](2026-12-27-m3-how-people-affect-each-other.md)). Meetings with old neighbors stop. Feelings stay |
| **School** | Leavers have finished it. A child who moves to a carer in another town changes school |
| **Work** | Nothing. People already work across the towns |
| **Arguments at home** | They become arguments between family who live apart, so they are rarer. An open quarrel stays open, and may be taken up again or settled |
| **Being seen together** | Family elsewhere meet at a shop or restaurant more often than at home, so more of what happens between them is public |
| **Asking** | Someone who has moved can be asked as before, about the same moments |
| **Social rules in both versions** | They must read the household of that date, never that of the end of the stretch. This is the largest part of the work |

## 5. What the player reads

**Every new or changed public line, for Jay's approval.** "News" means the recent public events on the overview.

| # | When | Line | Where | Status |
|---|---|---|---|---|
| F1 | Birth, on the child's page | "Born" | News, own page | Exists |
| F2 | Birth, on a parent's page | "Child born (Ivy Cole)" | Both parents' pages | Exists |
| F3 | Twins, on a parent's page | **"Twins born (Ivy Cole, Finn Cole)"** | Both parents' pages, news | New |
| F4 | Death | "Died" and "Cause: old age" | News, own page | Exists |
| F5 | Death below 75 | "Died" and "Cause: illness" | News, own page | Exists |
| F6 | Leaving home, same town | **"Moved to a home of their own"** | News, own page | New |
| F7 | Leaving home, other town | **"Moved to a home of their own in Fairmont"** | News, own page | New |
| F8 | Moving in with a brother or sister | **"Moved in with June Hart in Fairmont"** | News, both pages | New |
| F9 | New carer, on the child's page | **"Now cared for by June Reed"** | News, own page | New |
| F10 | New carer, on theirs | **"Now caring for Maya Reed"** | Own page | New |
| F11 | Family list | **"Carer"** and **"In their care"** | Family list | New |
| F12 | Family list, someone who has died | "(died)" after the age | Family list | Exists |
| F13 | Bookmark summary | F1 to F10 as larger changes | Overview | As today |
| F14 | Overview | Births and deaths since the start, as numbers | Overview | Exists, now says "Not built yet" |
| F15 | Overview, until partners exist | **"No new couples form yet, so there are fewer births each year."** | Overview | New |
| F16 | Page of a moment, someone in it has died | **"Died in 2029."** | In place of the questions | New |

- **F6 to F8 give a reason only if a public event really weighed,** such as "Hired" in Fairmont. Otherwise the line stands alone, with no "Reason unknown" (CONFIRMED, Jay, 2026-12-28).
- **F16 corrects a fault that waits for deaths.** Today the page of a moment would call a dead adult "Too young to be asked."
- **Nothing on a parent's page says that a child has moved out.** The child's page and the household do. A line there would be the first of its kind. It could be added if Jay misses it.

**What stays private:** the wish for children, trying, waiting, refusing, pregnancy and its loss, the risk of dying, whether an illness was coming, why someone left, who else could have become a carer, and what anyone felt about any of it.

**The same page for different causes:** someone who left after a quarrel and someone who simply felt ready read exactly alike.

## 6. Small first signs of loss

**One sign, because it is cheap.** For 60 days after a death, for people who shared a home or were parent, child, partner, brother or sister:

- others who turn to them **offer help more often**, and
- they **start arguments less often**.

It uses the acts and lines that exist: "offered to help…". It needs no new line, no new record beyond the death, and one look at recent deaths when a choice is made. It is a change of odds for everyone, never an event made for one person. A player may notice that people came. No page connects it with the death.

**Left for M4:** grief that lasts, changes to traits, missing work, memories and anniversaries.

## 7. How often: forecast for 2,000 people

**How it was made.** A throwaway calculation outside the engine, on real starting worlds (seeds 11 to 16): real ages, couples, children and homes. 40 runs of ten years for each world and each set of rates, and four of a century. It has the rules above in rough form, without means, work or feelings. It says how many, not who.

**Averages over ten years, each year:**

| | Real rates | **Proposed game rates** | Seen among 20 people followed, in ten years (game) | In their close families too |
|---|---|---|---|---|
| Births | 10.2 | **16.3** | 3 | 2 |
| of them twins | 0.2 | 0.2 | | |
| Deaths | 21.8 | **21.8** (real) | 2 | 4 |
| of them 65 and over | 17.6 | 17.5 | | |
| Leaving home | 19.8 | **19.8** (real) | 2 | 5 |
| Children who lose a parent | 2.1 | 2.3 | | |
| Children left with no parent | 0.30 | 0.28 | | |
| of them with no adult relative who could care | 0.11 | 0.11 | | |

- **So about 7 large changes among the 20 people themselves in ten years, and 11 in their families,** beside the changes in work and school that exist today. Without the game rate for births it is about 6 and 11.
- **Few followers see nothing.** With real rates, 9% of players who follow 20 people see three changes or fewer in ten years.
- A brother's or grandmother's death shows only in the family list of the person followed, and in the news.

**What happens later, without new couples** (years 1, 10, 20, 30, 50 and 100):

| Year | Births a year, real | Births a year, game | Deaths a year | Living, real | Living, game | Under 18, game |
|---|---|---|---|---|---|---|
| 1 | 16 | 28 | 18 | 1,997 | 2,011 | 471 |
| 10 | 5 | 7 | 22 | 1,884 | 1,951 | 372 |
| 20 | under 2 | about 2 | 25 | 1,651 | 1,718 | 134 |
| 30 | 0 | 0 | 26 | 1,392 | 1,462 | 12 |
| 50 | 0 | 0 | 25 | 884 | 953 | 0 |
| 100 | 0 | 0 | 6 to 8 | 13 | 20 | 0 |

(Births are the year itself for years 1 and 10, and the average of the ten years before for the others.)

**A higher birth rate does not solve this.** It only uses the same couples sooner. Schools would empty from about year 20, and posts would go unfilled.

### Rates compared

| Rate | Real figure | Realistic value here | Proposed game value | Reason |
|---|---|---|---|---|
| **Births** | 54.5 births a year for each 1,000 women of 15 to 44, US 2023 [1]. 39.5% are to women who are not married, 2024 [2] | 10 a year, falling. The whole US rate (10.7 for each 1,000 people [2]) would be 21, but only existing couples count here | **16 a year: 1.6 times as many** | They run out, and a new child is the best reason to follow a family |
| **Deaths** | By age, for each 100,000, US 2023 [3]: 148 at 25 to 34, 412 at 45 to 54, 1,810 at 65 to 74, 4,346 at 75 to 84, 14,286 from 85 | The same, from 18 | **The same** | Enough happen. More would empty the towns sooner |
| **Leaving home** | 55 to 57% of people of 18 to 24 lived with a parent, US 2022 [4]. 18% of those of 25 to 34, 2023 [5] | 10% a year at 18 and 19, 16% to 24, then 20% | **The same** | Already the most frequent of the three. 57% of those of 18 to 24 live at home in a starting world, so it fits |
| **Time between births** | None that I could confirm | 18 months at least | The same | Jay's to set |
| **Twins** | None that I could confirm. I believe about 3% of babies in the US | 1 pregnancy in 65 | The same | |

- **I could not find** birth rates by the mother's age, or for couples. The split by age here is my guess, set so that the first year comes near the US rate for women in couples. Check it before Jay's choice is final.
- When Jay decides, the values go into the [list of rates](2026-12-27-liveliness-rates.md) with his reasons. They reach new worlds only.

## 8. Limits for time, memory and save size

**Measured on this computer, with births and deaths by command:**

| | With Rust | Without Rust |
|---|---|---|
| 2,000 people: 20 births and 22 deaths a year, ten years, three worlds | **+0.05 to 0.06 s a year** | **+0.04 to 0.06 s a year** |
| The same, save size | +0.02 MB a year | +0.02 MB a year |
| 100,000 people: 250 births and 250 deaths in a quarter | **+0.53 s** | **+0.52 s** |
| The same, most memory used | +15 MB (213 to 228) | +6 MB (229 to 235) |
| The same, save size | +0.56 MB | +0.56 MB |
| 100,000 dated stays with an index, once | 2.7 MB | 2.7 MB |

**Estimated, not measured:** a move costs as much as a death, because it writes about as much and one person is read again. The yearly decisions cost about 1 s at 100,000 people. Reading households by date in the social rules may cost something too, and is the part I am least sure of.

**Proposed limits, a year, more than today:**

| | Expected | **Limit** |
|---|---|---|
| 2,000 people, seconds, with and without Rust | 0.1 | **0.15** |
| 2,000 people, save size | 0.04 MB | **0.1 MB** |
| 100,000 people, seconds, with Rust | 4 to 5 | **6** |
| 100,000 people, save size | 3.6 MB, and 3 MB once | **6 MB,** and 10 MB once |
| 100,000 people, memory | 20 MB | **50 MB** |

- About 64 births, deaths and moves a year in 2,000 people become about 3,200 at 100,000.
- They stand beside the limits for social life (0.2 s and 1 MB; 9 s, 15 MB and 300 MB), which do not change.
- **As before:** if one is missed, stop and report. Never have fewer lives to fit.
- **Without Rust at 100,000** I expect 5 to 7 s: one more quarter of the same work took 0.8 s in an earlier run. No limit is proposed, because the others at that size are judged with Rust.
- No new rule would move to Rust without Jay's approval. The social rules that already are there must learn dated households.

## 9. A child runs away: one page

**What it is.** Someone of 13 to 17 leaves home without saying so and stays with a person they trust. They come back. The player can find out why by asking.

**It must not be entertainment:**

- **The child is safe the whole time, in every case,** with a grown relative or the family of a schoolmate in the three towns. No harm, stranger, search party, countdown or score. The player cannot fail the child.
- **It never comes from a need for a mystery.** It comes from the child's own situation, at odds that are the same for everyone.
- The words stay plain: no "missing", "vanished" or "case".
- It is rare: about one every two years in 2,000 people, if Jay agrees.

**The true reason, saved that day.** It is worked out from what is already in the child's life: resentment towards someone at home, a quarrel never settled, a new carer, or being turned away again and again at school. If none is strong enough, nobody leaves. **There is always a reason, never "none".**

**What the engine saves:** the date, the child, up to three reasons with links to the events behind them, whom they went to, whom they told, who saw them on the way (only people really there), the date they came home and what brought them.

**Who could know something**

| Who | What they can truly know |
|---|---|
| The parents or carer | When they last saw the child, and what was said that day. Not the reason, unless they were told |
| A brother or sister, or a schoolmate | What the child told them, if anything |
| The person they went to | That the child is with them |
| Someone at the place where they were seen | That they saw them, where and when |
| The child, afterwards | Why |

**What the player reads:** "Not at home since May 3" on the child's page and in the news, then "Home again". Never a reason. Both lines are for Jay's approval.

**What the player could ask**

| Question | Asked of |
|---|---|
| When did you last see them? | Family, schoolmates |
| Did they say anything to you? | Family, schoolmates |
| Do you know where they are? | Anyone above |
| Why did you go? | The child, once home. They may refuse, for good |

People tell, hold back or refuse as they do now, and nobody lies. **One exception for safety:** whoever has the child with them tells the parents within a day that they are safe. The player may still be told "I'd rather not talk about it."

**How it ends.** Always at home or with a new carer, usually within two weeks: the child wants to go back, someone at home apologizes, or the person they are with brings them. If home itself is the reason and nothing there changes, the child stays with a relative, by the rule of section 3. **What is solved is the player's understanding, not the child's rescue.** Asking changes nothing in the world, so no child waits for the player.

**What it needs first:** dated households, the carer rule, "told someone" and "was seen by" as records, and a decision on how such questions count against six a year. Suggested: three extra for each case.

## 10. What to build first

Each step ends with something to play and stops for Jay.

| Step | What is built | What Jay can play |
|---|---|---|
| **1. Leaving home** | Dated households, moves, neighbors, the social rules by date in both versions, F6 to F8 | Follow three people of 18 to 24 for five years. Ask about an argument at home, then see who leaves |
| **2. Care** | The carer rule and its check, F9 to F11, with prepared cases only | One prepared world, marked EXAMPLE, in which children lose parents |
| **3. Deaths** | The risk by age, two causes, F4, F5, F12, F16, the sign of loss | Ten years with three older people and their families |
| **4. Births** | Wishes, trying, pregnancy, twins, names, school dates, F1 to F3, F14, F15, the rule for a pregnant parent | Ten years with two young couples |
| **5. Report** | Real numbers beside this forecast, limits, lives to read | Accept, or change the odds |

**Deaths before births,** because every birth needs the rule for care, and only deaths can test it. **Leaving home first,** because it is the only one that gives the player more to ask about.

**A small privacy check belongs at the end of step 4** (section 12).

**Each step needs these checks:** skipped, stepped, reopened and killed while saving, the same in both versions. Older worlds go on without families. Every private record can be removed without changing a page. No page, order, count, address or error shows a pregnancy, a wish or who was born first. Every living child has a living carer after every change.

## 11. EXAMPLE: one family for ten years

**EXAMPLE, written by hand. No world produced it.** Is it worth reading? The Harts of Millbrook in 2026: Dana (43) and Luis (46), their children Eli (17) and June (12). Dana's mother, Ruth Ward (78), lives alone nearby. Dana's sister, Ann Cole (33), lives in Fairmont with Marc (35) and their son Noah (3).

| Date | What the player reads | What only the engine knows |
|---|---|---|
| June 2026 | **Eli:** Finished high school | |
| Mar 2027 | **Eli:** Hired: Warehouse worker (initial), Fairmont Depot 1 | He looked there because it paid more |
| May 2027 | | Ann would like a second child. Marc says "wait" |
| Sept 2027 | **Eli and Luis:** Luis raised his voice at Eli outside Millbrook Trading 3 | It was about noise at home. Eli now resents him |
| *Asked:* "Who was in the wrong?" | **Luis:** "That one's on me." **Eli:** "I'd rather not talk about it." | Eli blames Luis. Luis may still apologize |
| Jan 2028 | **Eli:** Moved to a home of their own in Fairmont. Reason: Hired, March 2027 | The job weighed most. The quarrel came second, and nobody can see that |
| Mar 2028 | | Both now try |
| Aug 2028 | **Noah:** Started school | Ann is pregnant |
| Mar 2029 | **Ivy Cole:** Born. **Ann and Marc:** Child born (Ivy Cole) | |
| Nov 2030 | **Ruth:** Died. Cause: old age. She was 83 | |
| Dec 2030 | **Dana:** a neighbor offered to help her with a box outside Millbrook Kitchen 1, and she let them | More offers than usual, because of the loss |
| Jan 2031 | **Eli and Luis:** Luis said "I'm sorry" to Eli outside Fairmont Kitchen 1 | It is for 2027. Eli accepts, and trusts him no more than before |
| *Asked:* "Did you accept the apology?" | **Eli:** "Yes. I accepted it." | True |
| 2031 to 2033 | A lost job for Marc in 2032 and a new one five months later. Otherwise two or three small moments | Ann wants a third child. Marc says "no" |
| June 2031 | **June:** Finished high school | |
| Sept 2033 | **June:** Moved to a home of their own | She is 20. Luis and Dana are alone. No line says so, but the household does |
| 2034, 2035 | Nothing large | |

**My view:** the best thread is Eli and Luis: an argument, one answer and one refusal, a move, and an apology four years later. The player can connect them, and could be wrong about how much the quarrel mattered. The birth and Ruth's death are clear but thin: no more than a line each until grief and partners exist. **2031 to 2035 is dull.** That is what the rates give, and this family is somewhat busier than the average.

## 12. What the new order breaks

**The order is Jay's and stands. These are the places it no longer agrees with. I have not chosen a side in any of them.**

| # | The documents said | Now | To decide |
|---|---|---|---|
| 1 | Partners first, then births (M3 design, section 7, CONFIRMED) | Births first, for couples who exist | Nothing. Say so wherever a century is forecast. Done |
| 2 | Stage 1A must show whether a family's **century** is worth following (section 1), and First Century runs from 2026 to 2126 | Without new couples almost nobody is left in 2126 | A century cannot be judged before partners. Until then, play 10 to 15 years |
| 3 | Partnership end dates **and** dated households before births | Dated households are needed now. End dates are needed only when couples can separate | May end dates wait for partners? Suggested: yes. A death ends a couple without one |
| 4 | Crime follows M3 (MYS-002, CONFIRMED). Theft is excluded until then (Stage 1A, section 1.2) | Theft comes in the middle of M3 | Its own design must say what replaces friends, grudges and secrets, which do not exist yet |
| 5 | "Theft **and robbery** first, then murder" (MYS-002) | "Small, starting with theft" | Is robbery in the first part? |
| 6 | Illness, care and death are completed in M4 | Deaths by illness now, without being ill first | Question 1 |
| 7 | Asking only reads the world and covers public moments of the past year (CONFIRMED) | A runaway is solved by asking, about something that is not a small moment, and involves people who were not in one | New questions and answers, and question 14 |
| 8 | Nobody lies in the first version, and lying belongs with crime ([asking people](2026-12-28-asking-people.md), section 6) | Crime comes sooner | Decide with the theft design |
| 9 | The second privacy check comes after step B | Births, deaths, moves, runaways and theft are on pages before that | Suggested: a short check with each, and the full one where it is |
| 10 | The M2 speed check comes before most of M3 | It comes after more of M3 | It must run with families and crime switched off too, or it does not time M2 |
| 11 | Friends (Part 2) come before births, and a runaway may go to a friend | No friends yet | They go to a relative or the family of a schoolmate |
| 12 | Household means change in step A part 5 | Later than families | Means are read as they are, and moving out changes none |
| 13 | The [demand rule](2026-12-26-m2b-demand-by-age.md) and the balance of posts expect births "in M3" to keep the ages steady | Births stop after about 25 years | Do not judge the balance of posts beyond 15 years |
| 14 | "Not built yet, so they happen only in the past: births, deaths and moving home" on the overview | True until step 1 | Change the sentence with each step |
| 15 | Social life steps 3 and 4 are accepted pending Jay's play test, and step 6 (report) follows that test | Step 6 comes after theft and the runaway child. He played the asking part on 2026-12-28 | Does that play test also settle steps 3 and 4? Suggested: only if he looked at the small moments themselves as well |

## Sources

Figures were read on 2026-12-28. [1] to [3] on the pages themselves, [4] and [5] through search results only.

1. [Births in the United States, 2023](https://cdc.gov/nchs/products/databriefs/db507.htm), CDC
2. [Births and natality, final data for 2024](https://cdc.gov/nchs/fastats/births.htm), CDC
3. [Mortality in the United States, 2023](https://cdc.gov/nchs/products/databriefs/db521.htm), CDC. Above 89 the risk rises by 10% for each year of age, my assumption
4. [Living arrangements across age groups](https://www.census.gov/library/stories/2024/05/living-arrangements.html), US Census Bureau
5. [Young adults living with parents](https://www.pewresearch.org/short-reads/2025/04/17/the-shares-of-young-adults-living-with-parents-vary-widely-across-the-us/), Pew Research Center

**In the repository:** [W-006](../../worldbuilding.md), [N-008, N-012, N-014 and N-016](../../npc-system.md), [MYS-001 to MYS-003](../../mysteries.md), [M3 design](2026-12-27-m3-how-people-affect-each-other.md), [births and deaths](2026-12-26-births-deaths-memory.md).
