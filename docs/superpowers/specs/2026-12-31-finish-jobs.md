# Finish jobs before theft

**New order (CONFIRMED, Jay, 2026-12-31): J2a.1, then J2a.2 (theft, which has [its own design](2026-12-31-j2a2-theft-in-real-places.md)), then J2b and J3.** It replaces "jobs are finished before theft", so the title is out of date. It is an order, not an authorization. J4 and J5 stay later. **Changed again (CONFIRMED, Jay, 2027-01-01):** theft has stopped, and [one Millbrook street](2027-01-01-millbrook-street.md) comes before J2b and J3. Neither is authorized. **Changed again later that day (CONFIRMED):** friends and partners come first, before the street, then families, then J2b and J3 ([plan](2027-01-01-friends-partners-and-who-knows-what.md)).

2026-12-31. After Jay's order and his employment design of that day. J1 was authorized and built on 2026-12-31. **J1 is closed: Jay accepted it that day as of 7a164a4 ([report](../../benchmarks/stage1a-j1-crews.md)).** J2 has [a design of its own](2026-12-31-j2-real-places.md): its first part, J2a, is accepted (2026-12-31, 8721a41), and so is its last fix, J2a.1 (ebfe7af), so J2a is closed. J2b and J3 to J5 are not authorized for code. Everything is PROPOSED unless marked CONFIRMED. His full list of jobs is in the [occupation catalog](2026-12-31-occupation-catalog.md).

## What Jay decided (CONFIRMED, 2026-12-31)

- **~~Jobs are finished before theft.~~ Replaced the same day by the new order above.** Its reason stays true: work decides who can be where at a given time, and it is the base for the map and for other occupations.
- **Workers are really there until their shift ends.** The next shift comes in first and relieves whoever is on the post. It arrives 15 minutes early, and nobody is counted twice.
- **Fairmont and Oakridge change places in new worlds,** in size and in kinds of work: Oakridge has 600 people and is suburban, Fairmont has 300 and is rural. Millbrook keeps 1,100.
- **The first police crew to test:** in Millbrook a desk and a patrol at all hours, in Oakridge a desk from 7 AM to 11 PM. A test value, not a target. Shortages can still happen.
- **Days on and off depend on the person's schedule.** Some work three days in a row and then have days off, others work every other day. So there is no single rest rule for everybody.
- **Ordinary jobs have 40 hours a week. More essential ones, like healthcare, have more.** Built as 12-hour shifts with three days on and three off, or every other day: 42 hours in an average week. He accepted the hours as built.
- **Stations, schools and clinics never close through the yearly draw.** They can still shrink, have empty posts and run short.
- **Workshops, shops and other places keep today's closing rule.** J2 changes it.
- **When one occupation covers several services at a workplace, hours go to the services in their saved rank.** For police in Millbrook the desk comes first, then the patrol. This applies when a post gets its hours and when choosing which post to cut.
- **A new world starts with at least 4 police posts in Millbrook and 3 in Oakridge.** This is a starting minimum, not a target. Posts may stay empty, none is protected from later cuts, and nobody is forced to work. Patrols and other services get no minimum.
- **Oakridge's firefighters are on call every other week.** Electricians and plumbers stay at one week in four.
- **The pictures of Oakridge and Fairmont change places in new worlds.** Older worlds keep theirs.
- **Notice wording is approved.** Night patterns say "three nights on, three nights off" and "every other night".

## What is wrong today

| Problem | Seen in three worlds over 20 years |
|---|---|
| **The job market knows no shifts.** It cuts posts by number only, so it can cut every night post | A station shrank to 3 people. Stations stood empty for up to 30% of all hours. One had nobody left after ten years |
| **The library has no workers.** It is not a workplace in any save | Librarians exist, but work in schools |
| **Shifts are not saved.** They are worked out from the order of posts | Good enough to look at, too weak to build on |
| **Workplaces are kinds, not places.** "Millbrook Trading 3" could be a grocery or an office | Nothing to put on a map |
| **Small children are alone** while their parents work | 77 of 105 children under 6 at some hour, in one test world |

## 1. Schedules

Nine, from Jay's design. Each post has one, and it is saved with the post. The [draft rule](2026-12-30-daily-places-and-times.md) has seven and is replaced by these.

| Schedule | Hours | Examples |
|---|---|---|
| Early morning | 5 AM to 1 PM | Bakers, farmers |
| Early day | 7 AM to 3 PM | Construction, maintenance |
| Standard day | 9 AM to 5 PM | Offices |
| School day | 7:30 AM to 3:30 PM | Teachers |
| Afternoon | 12 PM to 8 PM | Retail |
| Evening | 3 PM to 11 PM | Restaurants, entertainment |
| Overnight | 11 PM to 7 AM | Security, healthcare |
| Rotating | Varies | Emergency services |
| Flexible | Set by the person | Freelancers, business owners |

**Relief:** where one shift follows another, the next one arrives 15 minutes early. As written, 7 to 3, 3 to 11 and 11 to 7 only touch, so nobody would hand over.

## 2. Essential work

**It belongs to the workplace and the post, not to the hours or the occupation.** A software engineer at a clinic can be essential, and one who makes games is not.

| Level | Must be covered | Examples |
|---|---|---|
| **1. Continuous** | 24 hours, every day | Emergency response, critical healthcare, water, electricity |
| **2. Daily** | Every day while open | Groceries, pharmacy |
| **3. On call** | Regular hours, and emergencies | Electricians, plumbers |

**Autonomous coverage, as Jay's design prefers:** essential posts are filled only by qualified people who choose them. Nobody is forced, and a post can stay empty. So a town can have 20 people out of work and still need a physician.

- **A smallest crew is a number of posts, not of people.** The job market looks at it: a cut takes the post whose hours are missed least, and a new post gets the hours nobody covers. No post is exempt (changed on 2026-12-31 to follow Jay's J1 handoff).
- **When somebody is missing:** colleagues are offered the shift and may decline. If nobody takes it, that shift is not covered, and the service is reduced for those hours.
- **Whoever is at work leaves when their shift is over,** relieved or not.
- **Later:** a long shortage changes what young people choose to study.

**What it costs in people.** One post that is never empty needs five people: 21 shifts a week, at five each, is 4.2. The list has 27 essential jobs with overnight shifts. One person of each at all times would take about 113 full-time jobs, of about 900 in the county. So most of them can exist in one place only, for the whole county.

## 3. The towns

| | Today, jobs at the start of one world | Jay's table |
|---|---|---|
| **Agriculture** | Only in Oakridge, 27 | High in Fairmont, medium in Oakridge |
| **Healthcare** | Only in Millbrook, 65 | Medium in Oakridge, low in Fairmont |
| **Emergency services** | Millbrook 14, Fairmont 6, Oakridge none | High, medium, medium |
| **Manufacturing** | None anywhere | High in Fairmont |
| **Technology** | Only in Millbrook, 13 | Medium in Oakridge |
| **People** | Millbrook 1,100, Fairmont 600, Oakridge 300 | Not said |

**In effect Fairmont and Oakridge change roles:** today Oakridge is the farm town and Fairmont the larger one with trades. Living in one town and working in another already works: 253 of 905 workers did in one world.

## 4. The steps

Each ends with something to look at, stops for Jay and needs his go-ahead. All for **new worlds only**. Existing worlds keep what they have.

| Step | What is built | What Jay can judge |
|---|---|---|
| **J1. Schedules and crews** | The nine schedules and the three levels, saved with each post. Smallest crews. Cuts and new posts look at shifts. A notice says its hours. Shortages can happen | A clinic, a station and a shop for one week: who is there, who relieves whom, what is not covered |
| **J2. Real places and titles** ([design](2026-12-31-j2-real-places.md): J2a places, J2b titles) | The library with librarians. Groceries, diners, a police station and a fire station instead of "Trading 3" and "Station 1". Titles such as grocery cashier, under the 35 occupations | The places and staff of each town |
| **J2a.2. Theft in the living world** ([design](2026-12-31-j2a2-theft-in-real-places.md)) | Comes after J2a.1 and before J2b and J3 (CONFIRMED, 2026-12-31). Its first step, J2a.2a, is accepted. J2a.2b and K2 were played as tests outside the game, and theft stopped there (CONFIRMED, 2027-01-01) | See its design |
| **J3. A first set of new occupations** | About ten the game needs first: detective, forensic technician, emergency dispatcher, security guard, library assistant, daycare worker, factory worker, water treatment operator, power plant operator, postal worker | Who does them, and how they got there |
| **J4. Extra shifts** | Offering a missing shift to colleagues, who accept or decline | One shortage from start to end |
| **J5. The map, on paper** | Where each place is and how long the way takes | Is this the town? |

**J1 changes who gets hired and cut.** So unemployment, quiet lives and speed are measured again.

**Later, each on its own:** part-time work, then two jobs for one person; apprenticeships and internships; temporary, seasonal, freelance and self-employed work; the rest of the catalog; shortages that change what people study. How people leave a job (step A part 4), household means (part 5) and step B keep their place in the [order](2026-12-24-stage1a-ordinary-life-design.md#8-build-order-and-review-points).

## 5. What this touches

| Rule | Conflict |
|---|---|
| [C-003](../../npc-catalogs.md#c-003--conventional-professions-165-sector-entries-confirmed), 165 professions (CONFIRMED) | 101 jobs on the list are not in it |
| "Never two incompatible full-time posts" ([N-011](../../npc-system.md#n-011--careers-and-skills-confirmed), CONFIRMED) | None: two jobs only if the hours fit |
| [N-011](../../npc-system.md#n-011--careers-and-skills-confirmed): people decide for themselves whether to work, accept or resign | Agrees with autonomous coverage |
| "Workers there at all times" (CONFIRMED) | With autonomous coverage a post can be empty. Read here as: whoever has the shift is there for all of it |

## Questions for Jay

| # | Question | Suggested |
|---|---|---|
| 1 | Can essential services run short of people? | **Yes,** autonomous coverage, as in the design |
| 2 | Do Fairmont and Oakridge change roles in new worlds? | **Answered: yes,** and their sizes too (CONFIRMED, 2026-12-31) |
| 3 | May the 101 jobs be added to C-003? | **Yes,** as the list for this county. They are built step by step |
| 4 | May J1 be built? | **Answered: yes** (2026-12-31). Built. The hours and the six changes are accepted, his last decisions await review |
