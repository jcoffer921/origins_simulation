# Stage 1A: friends in the living world

**Step 3 of the [friends plan](../superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md): built.** 2027-01-02. **Jay's decisions since then:** the missed limit is accepted for friends for now, friends keep 40%, and no new lines yet ([all of them](../superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md#10-steps)). Help and arguments when friends meet are a [trial of their own](stage1a-friends-meetings.md); this report describes the rules without it. For new worlds only. Partners, secrets and telling are not built.

- **The rules work, and every check passes.** People invite each other, meet regularly, give gatherings, drift apart and fall out.
- **The limit is missed.** Friends alone add 0.27 s a year without Rust, against 0.25 s, and 0.23 s with it, against 0.15 s. Partners and secrets must still fit in the same limit. Nothing was cut and no rule moved to Rust ([section 5](#5-what-it-costs)).
- **Friendships shrink.** After ten years there are about 2,150 pairs of friends instead of 3,100, because fewer new ones begin than the plan guessed. Adults without a friend go from 9% to 11%.
- **Thefts are off in new worlds,** and nothing else changes through it.
- **All numbers in the rules are my first guesses.** I changed them while building ([section 4](#4-what-i-changed-while-counting)). You have set only the 40% since then.

## 1. Before friends

**The suite before I started (5cb7a91):** all 1,423 tests passed in both versions.

**The theft switch.** I made the same world (seed 31) twice, once with many thefts and once with none, and let it live three years in both versions. **Jobs, school, moments and feelings are the same, row by row.** Only the tables about thefts and the setting itself differ. Worlds that have thefts go on with them: four saved fingerprints of older worlds still match.

**Schoolmates from Fairmont.** Fairmont's pupils go to school in Millbrook from grade 6, but the rules still treated them as Fairmont's own class. In new worlds they now meet the pupils they really go to school with.

| Moments between schoolmates, seed 11, four years | Before | Now |
|---|---|---|
| Both from Fairmont | 161 | 115 |
| One from Fairmont, one from Millbrook | **0** | **105** |

## 2. How friends work

| What | How |
|---|---|
| **A friend** | Somebody's own view: they like the other (60 or more) and know them well (50 or more). The other may see it differently. Saved nowhere, shown nowhere |
| **Free moments** | Nobody gets more of them. 40% of those spent on others now go to friends: inviting, trying again, bringing somebody along, giving a gathering, stopping |
| **An invitation** | Accepted, declined or put off. A good first meeting may become a regular one |
| **A regular meeting** | Goes on by itself until somebody stops. Saved once when it begins and once when it ends |
| **A group** | Three to eight who keep coming to the same meeting. No list, no name |
| **A gathering** | Four to twelve are invited, each answers alone, and the day may change. Who was told what, and who came, is saved |
| **Drifting apart** | Without meetings affection fades slowly, never below half of its highest |
| **Falling out** | After a quarrel somebody may stop coming. An apology doesn't bring the meetings back by itself |
| **The start** | A new world begins with friendships between coworkers, neighbors and people from the same school years |

**From age 13.** Younger children keep their games. Nobody under 18 gives a gathering.

**What a player can see:** "Ana Reyes and Tom Hale ate together at Blue Plate Diner", and "Often seen together since 2027" once two have met regularly in public for three months. Never who invited whom, that somebody declined, meetings at home, or why it ended. These are the plain facts. [New lines](../superpowers/specs/2027-01-02-friends-lines.md) wait for you.

## 3. The counts

Six worlds of 2,000 people, ten years. The middle world, with the lowest and highest.

| | Counted | The plan's guess |
|---|---|---|
| Pairs of friends at the start | 3,117 (3,092 to 3,153) | 3,000 |
| New | **1,025** (954 to 1,097) | 2,500 |
| Drifted apart | 1,849 (1,755 to 1,882) | 2,200 |
| Ended by falling out | **114** (91 to 124) | 250 |
| Pairs of friends after ten years | 2,154 (2,137 to 2,294) | "about level" |
| Gatherings | 1,413 (1,379 to 1,466) | 1,500 |
| Nobody or one guest came | 12 (8 to 18) | 15 to 30 |

Pairs here are people who **both** count the other as a friend.

| Friends of an adult, in their own view | None | One to four | Five or more |
|---|---|---|---|
| US survey, close friends | 8% | 53% | 38% |
| At the start | 8.7% | 58.4% | 32.7% |
| **After ten years** | **11.1%** | 77.5% | 11.3% |

**Also counted over the ten years:** 3,110 invitations accepted, 1,306 declined and 924 put off. 840 regular meetings began and 434 ended. 1,308 were going on in the end, 219 of them groups. 214 people stopped coming after a quarrel, and 122 times somebody asked why the other had stopped.

**Why it shrinks:** people turn to somebody only about twice a year, and friends share those moments with helping, arguing and everything else. If 60% of them went to friends instead of 40%, one test world settled at about 3,000 pairs after 30 years, with about 8% without a friend. At 40% it settled at about 2,000, with 13 to 14%. **The price is less of everything else:**

| A year, one world over 30 years | Without friends | 40% (now) | 60% |
|---|---|---|---|
| Times somebody helps | 1,003 | 646 | 467 |
| Arguments | 776 | 484 | 345 |

**Decided: 40% stays.** These 30-year figures come from a version shortly before the last one, so they show the direction, not exact values.

## 4. What I changed while counting

The rules give the plan's shape, but the plan left most numbers open. **My first set failed:** friendships fell from about 3,100 to 1,000 in ten years, and 41% of adults had no friend. Most invitations went to relatives, and friends hardly met. I then did this:

- An invitation now looks for somebody who isn't a relative.
- More of the friends' moments go to inviting, and a good first meeting brings two people closer.
- More meetings go on, and quarrels end fewer of them.
- People who have as many friends as they want invite new people less often.

I stopped when most figures were near the plan. New friendships still aren't, and I didn't push them there. The values are in `config/prototype-values.json`, under `social.friends`.

## 5. What it costs

Ten years in worlds 21 and 22, three runs each in turn, the middle one counted. The M1 reference was 13.19 s before and 12.42 s after, inside its window, so the timings count.

| Added to a year, 2,000 people | World 21 | World 22 | **Average** | Limit for friends, partners and secrets **together** |
|---|---|---|---|---|
| Python alone | 0.25 s | 0.29 s | **0.27 s** | 0.25 s: **missed** |
| With Rust | 0.23 s | 0.23 s | **0.23 s** | 0.15 s: **missed clearly** |

A save grows by 0.06 MB a year through it.

**Why more than the rough version:** that one added about 0.2 s for friends, partners and secrets together. The real rules look at everybody somebody might invite, and work out how each of those friendships stands on that day. That is most of the time. I had already made this about twice as fast without changing any world.

**Rust hardly helps,** because every new rule is in Python.

**First measurement at 100,000 people.** One year, one run each, other world generator, without a reference before and after. So it gives the size, not an exact figure.

| The first year, 100,000 people | Without friends | With friends | Added |
|---|---|---|---|
| Python alone | 25.6 s | 37.1 s | **11.5 s** |
| With Rust | 12.0 s | 22.5 s | **10.5 s** |

With Rust, friends alone add more than the 9 s a year that were once set for all of Parts 1 and 2. No limit is set for friends at this size. The save grows by 2.6 MB a year through them. **Memory and year ten were not measured.**

### The choice then (decided since, see the top)

| | Choice | What follows |
|---|---|---|
| **A (suggested)** | **Allow one calculation to move to Rust:** how two people stand on a given day. It decides nothing, and Python keeps its own copy | It is the largest part, so I expect the most from it. How much isn't measured. Without Rust nothing changes, so that limit stays missed |
| **B** | Raise the limit | Nothing to build. Ten years take about 7 s without Rust and 4.6 s with it, before partners and secrets |
| **C** | Stop here until partners are planned, and then decide for all of it | Partners and secrets start with a limit that is already used up |

A alone probably won't make room for partners and secrets. I would measure it first and bring you the figure.

## 6. Three lives

**World 2612, which I hadn't looked at before. The rule was fixed beforehand:** of all adults who were friends and met regularly when the world began, the first two by number who fit. 821 pairs qualified.

### One that lasted (645 pairs did)

**Dana Hoffman, 60, and Samira Parker, 63,** neighbors in the same small group of homes. They have met at the Riverside Kitchen every fourth Saturday since 2011.

- **September 2027:** Dana has people over, and Samira comes. Each likes the other a little more afterward (76 to 79).
- **November 2031:** Samira's job at the cleaning company ends. The Saturdays go on.
- **April 2033:** Samira gives a gathering, and Dana doesn't come. Neither holds it against the other.
- **July 2033:** a third person, Manuel Wenger, joins them. In **October** Dana offers Samira help, and Samira declines. It stings Dana a little.
- **March 2035:** Jasmine Esh joins too. At the end of 2035 the four still meet.

**Why it lasted:** the meeting goes on by itself, and nothing that happened was big enough to end it.

### One that faded (36 did)

**Donald Hoffman, 61, and Brian Chen, 51,** coworkers at Millbrook Cleaning Company. They had met every second Sunday at the Riverside Kitchen since September 2025.

- **October 2026:** Donald's job there ends. They keep meeting.
- **January 2028:** Donald, who is fond of Brian, offers him help. Brian declines.
- **June 2028:** Donald stops coming. **No special reason is saved,** and with only Brian left, the meeting ends.
- **After that:** nothing. Affection falls slowly from 72 to 50, and they know each other less and less. During 2031 they stop counting each other as friends.

**Why it faded:** they no longer worked together, one of them stopped, and neither asked why. They never argued.

### One that broke (16 did)

**Kenji Bennett, 57, and Jennifer Foster, 48,** neighbors who had met at home every week since 2007.

- **October 2026 to March 2027:** Kenji helps Jennifer, each comes to the other's gathering, and they grow very close (84 and 87).
- **May 2029:** they argue about a game. **Both think it was their own fault.** Jennifer stops coming that day, because of the quarrel.
- **August 2030:** Kenji apologizes, and Jennifer accepts. But they don't start meeting again.
- **July 2033:** Kenji offers help once more, and Jennifer declines. By the end of that year they no longer count each other as friends.

**Why it broke:** one quarrel ended 22 years of weekly evenings. The apology repaired the hurt, not the habit.

## 7. Checks

- **All 1,452 tests pass in both versions.** None was skipped.
- **Same seed, same world:** skipped, stepped, reopened and killed while saving, with Rust and with Python alone.
- **Jobs and school are the same** with and without friends.
- **Older worlds go on as before.** A world of 5cb7a91, stopped halfway and continued by the new code, is the same as one finished by the old code.
- **The diner tests keep their cases.** They now make their worlds with the settings from before friends.
- **Two faults found and fixed on the way:** a stepped world could differ from a skipped one after somebody rejoined a meeting. And new worlds gave Fairmont's older pupils friends from Fairmont only, so they hardly ever met anybody in Millbrook.
- **Some older tests were adjusted** because worlds differ now: version numbers, longer stretches where a rare moment has to happen, and one lower minimum, because there are fewer small moments in public.

## 8. Simple on purpose

- How well two people know each other is one number for the pair, not one for each.
- A host tells every guest about a changed day. Forgetting somebody, as in the empty party, needs step 4.
- Nobody learns yet that they were left out of a gathering. That needs step 4 too.
- Relatives aren't counted as friends, so an adult without a friend may still be close to a sister.
- The draft rule for daily places doesn't know about meetings.
- Gatherings are on no page.
