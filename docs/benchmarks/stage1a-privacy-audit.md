# Privacy audit before M3

2026-12-27, at `15afb77`. Asked for by the owner. **Update, the same day (CONFIRMED, owner): fixes 1 to 5 are built, with the recommended choice for fix 1, and the removal test is permanent. Fixes 6 and 7 were built on 2026-12-28 and await review ([report](stage1a-births-deaths-numbers.md)). The other limits named here are accepted** ([Stage 1A design](../superpowers/specs/2026-12-24-stage1a-ordinary-life-design.md), section 6.2). What follows is the audit as it was made. It uses the towns' old names.

**The question:** what can a player learn that they should not?

## Result

- **No private record reaches a page by accident.** I removed every private record from copies of three worlds. None of 18,045 page answers changed.
- **Two things that pages print on purpose give something private away:** a notice that closes early, and the code inside each event's address.
- **Three gaps do no harm today but would leak as soon as M3 adds new kinds of event.** They should be closed before part 1.
- **Person numbers show who was created together.** The redesign is already required before births.
- **Four things can be worked out from public dates.** I propose accepting them as named limits.

## Findings

| # | What the player could learn | How | Tested? | When to fix |
|---|---|---|---|---|
| 1 | A post was cut, although cuts are private | Its notice turns "closed" before its own printed deadline | Yes. 237 notices in three worlds over ten years, with no public closure behind them | Before M3 part 1. **Jay decides how** |
| 2 | The exact second of an event, and so which of two came first on a day | Each event's address holds a code made from the exact time. Trying all 86,400 seconds of the day finds it | Yes. 180 of 180 found | Before M3 part 1 |
| 3 | That someone was privately involved in a public event | A role the page does not know is shown as "involved", with the person's name, and the event appears on their page too | Yes, with an invented "confidant" at a partnership | Before M3 part 1 |
| 4 | Small moments in the news | Every kind added to the player's list also reaches the news | Yes, with an invented argument | Before M3 part 1. Already planned |
| 5 | That a small moment led to a decision | A public event may link to any public cause. An argument would be linked as the reason for leaving school or a job | Yes, with the same invented argument | Before M3 part 1 |
| 6 | Who was created together, and where they lived at the start | Person numbers run in order: Millbrook 1 to 1100, Harbour 1101 to 1700, Fernhollow 1701 to 2000. On a past date the page says "Not recorded", but the number still tells. After births, numbers would show the order of arrival | Yes, the same in all three worlds | Before births (CONFIRMED) |
| 7 | That a workplace grew | Notice numbers contain the post's internal number, and new posts get the highest ones | Read in the code | With 6 |

None of the findings shows a feeling, a trait, an application or a refusal.

## Proposed fixes

| # | Fix |
|---|---|
| 1 | **Recommended:** a notice prints only its deadline, "Apply by 2026-01-22", and drops the words "open" and "closed". It moves to the past notices on that date, cut or not. A notice from a workplace whose closure is public may still say so. The other choice is to accept this as a second named limit |
| 2 | Make the code from the date the page already shows. Identical events on one day stay numbered in the order they became public. The addresses of existing events change once |
| 3 | Give each kind of event a list of the roles it may name. An unknown role is left out, and that person's page does not show the event |
| 4 | Keep a second list for small moments, read only by a person's own page and the bookmark summary |
| 5 | A small moment is never offered as a cause. The larger event then reads as if there were no public cause |
| 6 | Give each person a public number that follows no order, kept apart from the internal one. Sort lists by name. Search pages, bookmarks and family lists use the public number |
| 7 | Give each post a public number in the same way. The count of repeat notices stays, because it was approved |

**Finding 1 comes from a contradiction.** [M2B employment](../superpowers/specs/2026-12-25-m2b-employment.md), section 7, says a notice closes early if the post is cut. The [Stage 1A design](../superpowers/specs/2026-12-24-stage1a-ordinary-life-design.md), section 6.2, says a cut is private and a notice never hints at recruitment, apart from one named limit. Both are approved. I have not chosen a side. Numbering notices by post (finding 7) was approved there too, so changing it is also Jay's decision.

## What can be worked out from public dates

Every start and end of a job is public, so a careful reader can draw conclusions that no page states.

| What follows | How sure | Proposal |
|---|---|---|
| "Job: Not known" means no job | Always right: 2,743 of 2,743 adults | Accept. Hiding it would mean hiding hirings. **Whether they are looking stays hidden,** and so does why |
| "Retired" with no workplace means they had no job that day | 176 of 767 retirements. 14 of those lost a job the same day, and the page shows that too | Accept, as part of the line above |
| A lost job with no closure linked was cut | Always, because nothing else ends a job that way: 527 of 527 | Accept. The approved "Reason unknown" stays |
| Someone left and no notice followed that day, so the post was about to end | 19 cases, all correct | Accept. It is rare, and advertising a post that is ending would be false |

**If Jay accepts these,** section 6.2 should name them beside the limit already there.

## Outside the pages

| What | Proposal |
|---|---|
| **A copy of a world shows its future.** Copy it, move the copy ahead, and it lives the same years. This follows from the rule that one seed gives one world. I did not test it again | Accept for the prototype. Decide for the full game, where it would let Origin foresee everything |
| The save is an ordinary database that any program on the computer can read | Accept for the prototype. Decide before any release |
| Any program on this computer can read the pages while the server runs. Other computers cannot | Accept |

## What was checked

- **Private records removed.** Copies of three ordinary worlds of 2,000 people (seeds 11, 12 and 13), ten years each. I deleted private events, applications, refusals, searches and household exposure, and overwrote work states, how each notice ended, and whether a job was left for another. Every profile, timeline, notice, list, news item and count was then compared on three dates. Cut posts stayed, because finding 1 is about them.
- **Pages from the real server.** Developer pages are refused without the developer setting, in the same words as a person who does not exist. A date before someone's birth gives the same refusal. A future date shows today.
- **Existing tests.** The three test files for player pages pass.
- **Read only:** error messages, request checks, headers, bookmarks and the command line. I found nothing to report.

**Not checked:** whether a page takes longer to load for someone with many private events, and illness, birth and death pages in a living world, because those are not built.

## For the second check, after step B

- **Step A part 3:** a rise in grade is public. A refused one, one that is overdue, and household means are not.
- **Step A part 5:** lower requirements and trainee posts change notices.
- **Step B:** no changed belief or aspiration may show, including through a cause link or a return to training.
- **M3 parts 1 and 2:** repeat the test with private records removed, and add private meetings and feelings to what is removed.

The scripts were throwaway ones outside the repository. The method above is enough to repeat them. The removal test should become a permanent test when code is next authorized.
