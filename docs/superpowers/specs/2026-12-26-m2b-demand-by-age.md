# M2B step A, part 2: needs by age and a smoother age mix

**Approved by the owner on 2026-12-26 (CONFIRMED), with the answers in [section 7](#7-the-owners-answers-confirmed-2026-12-26).** The owner's direction is in [job mobility](2026-12-25-m2b-job-mobility.md), section 5. All numbers here are first guesses unless a source is named, and may be tuned as prototype values.

## 1. Result

- **The first rule cannot help.** Demand from the number of people living stays flat, as the reviewer said. After ten years in the test region, 17% of people working or looking are looking.
- **Needs by age alone help a little:** 14% after ten years. The needs react, but much of the test region's trouble is its age mix.
- **Needs by age with the smoother mix work in the test region:** 7% after ten years and 6% after twenty.
- **At 10,000 people nothing here helps much:** 12 to 13% in every case. Those worlds are 20 separate towns of 500, where many empty posts have nobody qualified within reach. That is the subject of part 5.
- **Recommendation:** adopt both, use the smoother mix for the test region only, and leave the benchmark's ages alone so that its timings stay comparable.

## 2. The rule

1. Each workplace starts with the posts it has. That is its share of the need, fixed for good.
2. Twice a year it multiplies that share, for each occupation, by how much the need of the people within reach has changed since the start, and by its own slow drift.
3. If the total is at least one full post higher than it has, it opens one, or 5% if that is more, in the occupation that is furthest behind. If lower, it closes one in the occupation furthest ahead, empty posts first.

4. After giving up a post, it does not open the same occupation again for 2 years (CONFIRMED as a first guess). What it lacks in that occupation is left out of the comparison meanwhile. This reads only its own history.
5. Need taken over from a closed workplace does not count against the limit in rule 3. The workplace may open those posts at its next review. The extra allowance equals the need it took over and is used once (CONFIRMED, owner, 2026-12-26). The limit stays for everything else, and rule 4 still applies.

**Details settled while building part 2.** All are prototype values:

- **Drift:** each half-year the level keeps 93% of its distance from 1 and moves by up to 16%. The 16% was chosen from the loss rate alone, once ([how](../../benchmarks/stage1a-m2b-step-a-part-2.md#how-the-drift-was-chosen)), and changes only if the owner decides ([SIM-011](../../simulation.md)).
- **The limit of one post, or 5%, holds both ways,** as in the comparison below. Need taken over from a closure is the one exception (rule 5).
- **Which post goes:** the one that has been empty for longest, then one whose new holder has not started, then the holder who has been there for the shortest time. A draw settles ties.
- **A new post** has the grade of one the workplace has had in that occupation, by a draw.
- **A closing workplace's need** is shared equally among the open workplaces of its sector within reach on the day it closes. If there are none, a new workplace opens after 180 days, once at least one whole post is needed.

**The rule reads only the ages of the people living within reach.** It has no access to who works, who looks, for how long, or who anyone is (acceptance EMP-32).

**Why start from the present posts:** one need for all places would open or cut many posts on the first day, because generated workplaces do not match it exactly. The cost is that a place which starts with too few posts keeps too few.

**Limits:** farms, software and freight really serve people far away, but here they follow the people within reach. A place with no workplace of some kind never asks for one.

## 3. Needs by age

**CONFIRMED as first guesses, 2026-12-26.**

One person aged 25 to 44 counts as 1. Schools count pupils instead.

| Occupations | 0–5 | 6–17 | 18–24 | 25–44 | 45–64 | 65–79 | 80+ | Basis |
|---|---|---|---|---|---|---|---|---|
| Physician, nurse | 0.6 | 0.6 | 0.8 | 1 | 1.7 | 2.8 | 4 | Source A. The split inside each wide age group is a guess |
| Pharmacist | 0.4 | 0.65 | 0.9 | 1 | 2.2 | 3.5 | 3.5 | Source B for children and from 65. The adult groups are guesses |
| Paramedic | 0.5 | 0.5 | 1 | 1 | 1 | 3 | 6 | Source C. Children are a guess |
| Social worker | 3.7 | 3.7 | 1 | 1 | 1 | 4 | 10 | Source D. The split from 65 is a guess |
| Teacher, school administrator | 0 | 1 | 0 | 0 | 0 | 0 | 0 | School age in this game |
| Vocational instructor | 0 | 0.3 | 1 | 0.05 | 0 | 0 | 0 | Guess, from who trains in this game |
| Librarian | 0.3 | 1 | 0.3 | 0.3 | 0.3 | 0.3 | 0.3 | Guess |
| Retail worker, baker, farmer, livestock specialist | 0.5 | 0.5 | 0.67 | 1 | 1.08 | 1.09 | 0.89 | Source E, food at home and clothing |
| Chef, restaurant manager, food service worker | 0.5 | 0.5 | 0.8 | 1 | 1.13 | 1 | 0.7 | Source E, food away from home |
| Bartender | 0 | 0 | 0.62 | 1 | 0.85 | 0.95 | 0.56 | Source E, alcoholic drinks |
| Transit operator | 0.8 | 0.8 | 0.9 | 1 | 1 | 0.8 | 0.8 | Source F, daily trips of any kind |
| Mechanic | 0.6 | 0.65 | 0.9 | 1 | 1 | 0.7 | 0.7 | Source F, miles travelled |
| Accountant, project manager, office clerk, software engineer, other trades, truck driver, logistics, warehouse | 0.5 | 0.5 | 0.75 | 1 | 1.15 | 1.1 | 1.05 | Source E, all spending |
| Attorney | 0 | 0 | 0.5 | 1 | 1 | 1 | 1 | Guess |
| Civil servant, police officer, firefighter, cleaner | 1 | 1 | 1 | 1 | 1 | 1 | 1 | Guess: everyone alike |

**Sources.** They show how use differs by age, not how many workers it takes.

- **A.** US health spending per person, 2020: $4,217 for children, $9,154 for ages 19 to 64, $22,356 from 65 ([CMS figures, by USAFacts](https://usafacts.org/articles/how-much-is-spent-on-personal-healthcare/)).
- **B.** US prescriptions a year in 2006, among people who had any: 3.9 at ages 0 to 4, 5.9 at 5 to 17, 31.6 at 65 to 74, and about the same after that ([MEPS](https://meps.ahrq.gov/data_files/publications/st245/stat245.shtml)). Read from a search summary, not the report.
- **C.** Ambulance use: 39 a year for each 1,000 younger people and 167 for older ones, US 1997 to 2000 ([study](https://read.qxmd.com/read/17456555/the-epidemiology-of-emergency-medical-services-use-by-older-adults-an-analysis-of-the-national-hospital-ambulatory-medical-care-survey)). In one US county, 5.7 times more at 85 than at 60 to 65 ([study](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/8EE5C0CF9C8B33E76C16C4121FDDE7E4/S1049023X17000036a.pdf/the-effect-of-older-age-on-ems-use-for-transportation-to-an-emergency-department.pdf)). Read from search summaries.
- **D.** England: 9 in 1,000 adults below 65 and 54 in 1,000 from 65 had long-term care ([NHS England, 2023–24](https://digital.nhs.uk/data-and-information/publications/statistical/adult-social-care-activity-and-finance-report/2023-24/long-term-care), from a search summary). 334 in 10,000 children were in need ([Department for Education, 2024](https://explore-education-statistics.service.gov.uk/find-statistics/children-in-need)). These are different services, compared only roughly.
- **E.** US household spending by age, 2022 ([Bureau of Labor Statistics, table 1300](https://www.bls.gov/cex/tables/calendar-year/mean-item-share-average-standard-error/reference-person-age-ranges-2022.pdf)), divided by the people in the household. **Counting a child as half an adult is a guess.**
- **F.** US travel by age, 2022 ([National Household Travel Survey, tables 4-9 and 4-10](https://rosap.ntl.bts.gov/view/dot/73764)).

## 4. A smoother age mix

**CONFIRMED, 2026-12-26, for new worlds of the test region only, with partners at most 9 years apart.** The benchmark's ages stay as they are. Ages follow the [official US life table for 2022](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Publications/NVSR/74-02/Table01.xlsx), as in a population with steady births. Existing saves are not changed.

| People for each year of age, 2,000 people | 0–4 | 5–9 | 10–14 | 15–19 | 20–24 | 25–44 | 45–54 | 55–64 | 65–74 | 75–88 |
|---|---|---|---|---|---|---|---|---|---|---|
| Today, seed 1 | 59 | 48 | 36 | 14 | 20 | 25 | 22 | 13 | 12 | 12 |
| Proposed | 26 | 26 | 26 | 26 | 26 | 26 | 24 | 23 | 20 | 13 |

People aged 18 to 64: 939 to 974 today, 1,158 proposed.

**How families stay valid.** Each settlement gets a list of ages first. Adults and couples form households, then every child joins a family whose ages allow it.

- Checked at seeds 1 to 3: every parent was 19 to 45 at a birth, no births were too close, nobody under 18 is without a parent, and the save checks find nothing.
- **Side effects:** partners are at most 9 years apart, where today a few are more than 30. People of 18 to 21 live with their parents. One-child families are more common, and large families are rarer.

## 5. The comparison

Three cases over 20 years: **A** counts everyone living, **B** uses needs by age, **C** uses needs by age with the smoother mix. The middle of seeds 1 to 3 at 2,000 and 10,000 people, and one seed at 100,000. Seekers are a share of people working or looking.

| | | Posts, start | Year 10 | Year 20 | Aged 18–64, start | Year 10 | Year 20 | In work, start | Year 10 | Year 20 | Seekers, start | Year 10 | Year 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **2,000** | A | 788 | 773 | 777 | 946 | 1,164 | 1,357 | 765 | 734 | 730 | 40 (5.1%) | 150 (17.0%) | 184 (20.1%) |
| | B | 788 | 832 | 868 | 946 | 1,164 | 1,357 | 765 | 780 | 804 | 40 (5.1%) | 134 (14.4%) | 158 (16.4%) |
| | C | 936 | 968 | 979 | 1,158 | 1,191 | 1,158 | 908 | 901 | 879 | 50 (5.2%) | 71 (7.3%) | 58 (6.1%) |
| **10,000** | A | 4,343 | 4,153 | 4,078 | 5,239 | 5,238 | 5,028 | 4,216 | 3,727 | 3,509 | 256 (5.7%) | 535 (12.6%) | 451 (11.3%) |
| | B | 4,343 | 4,301 | 4,228 | 5,239 | 5,238 | 5,028 | 4,216 | 3,823 | 3,579 | 256 (5.7%) | 505 (11.8%) | 440 (10.9%) |
| | C | 4,694 | 4,712 | 4,596 | 5,762 | 5,903 | 5,752 | 4,559 | 4,237 | 3,917 | 294 (6.1%) | 570 (11.8%) | 504 (11.5%) |
| **100,000** | A | 43,528 | 42,982 | 42,946 | 52,240 | 52,390 | 50,190 | 42,260 | 41,251 | 40,781 | 2,543 (5.7%) | 3,550 (7.9%) | 2,597 (6.0%) |
| | B | 43,528 | 44,596 | 45,037 | 52,240 | 52,390 | 50,190 | 42,260 | 42,352 | 41,822 | 2,543 (5.7%) | 3,011 (6.6%) | 2,254 (5.1%) |
| | C | 47,029 | 48,747 | 49,837 | 57,654 | 59,342 | 57,564 | 45,657 | 46,594 | 46,462 | 2,728 (5.6%) | 3,707 (7.4%) | 2,634 (5.4%) |

- **Range at 2,000 people after ten years:** seekers 16.4 to 17.3% in A, 13.7 to 14.7% in B, 6.2 to 9.5% in C.
- **C is not better at the larger sizes.** The benchmark's ages are already even, so the smoother mix mostly adds young adults.
- **Year five is the worst for C in the test region,** at 6.9 to 10.7%.

**How it was done.** The real engine ran everything except the reviews. A throwaway script did those twice a year on a copy of each save, including the rest of part 2: drift, 1% closures a year, 60 days' notice, the shortest-serving person first, and giving up posts after 2 years empty. All 21 worlds were sound at the end.

## 6. Problems this found for part 2

The owner's answers to these are in section 7.

1. **Schools empty before M3.** Nobody is born, so no child is left by year 18. In B, test region seed 1, education posts go from 39 to 50, then to 6 by year 20. Teachers lose their jobs for a reason that is only in the prototype.
2. **Care grows too much before M3.** Nobody dies either: in C at 2,000 people, those of 80 and over go from 97 to 484. At 100,000 people, healthcare posts in C grow by 38%.
3. **With births and deaths the smoother mix holds steady.** Arithmetic with the same life table and no engine gives 84 posts for each 100 people of 18 to 64 from year 10 to 40. With today's mix it falls from 81 to 62 by year 20.
4. **Giving up a post hardly removes it.** Demand has not changed, so a like post opens at the next review: about 200 a year at 100,000 people. Empty posts still grow, from 1,268 to 3,215 in B. Until part 5, giving up is mostly paperwork.
5. **Too few jobs are lost.** About 1.5 a year for each 100 employed, against the approved 3. The drift I guessed is too small, or closures too rare.

## 7. The owner's answers (CONFIRMED, 2026-12-26)

1. **The needs in section 3** are accepted as first guesses.
2. **The smoother age mix** applies to new worlds in the test region only, with partners at most 9 years apart. The benchmark's ages stay as they are.
3. **Schools may shrink and care may grow until M3.** Part 2 is judged on its first ten years. **Since 2026-12-28:** births come before partners, so schools shrink again until partners exist.
4. **Job losses:** reach about 3 a year for each 100 employed with a larger drift. Set it from the loss rate alone, never from employment or seekers. Choose it once, on worlds other than the ones used to report results, then leave it fixed. (Since 2026-12-27: fixed unless the owner sets a game value, [SIM-011](../../simulation.md).)
5. **After giving up a post,** a workplace does not open the same occupation again for 2 years. This is a first guess and reads only its own history.
6. **Closures (added after part 2 was reviewed):** need taken over from a closure does not count against the 5% limit, once (rule 5). The drift stays at 0.16, and nothing is tuned in answer to the results without the owner's decision.
