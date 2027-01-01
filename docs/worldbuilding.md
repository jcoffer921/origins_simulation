# Worldbuilding, scope and progression

## W-001 — Core vision (CONFIRMED)
Origin is a 2D single-player simulation of society from 2026 through 3026. Focus on clear controls and observation, not spectacular graphics. The player controls the current Guardian. NPCs, governments, institutions, economies, scientific development and cultural change are independent actors. Humanity may improve, regress or take surprising paths. Player intervention shapes the world but does not guarantee desired outcomes. No scripted rivals, guaranteed utopia or forced loyalty.

**CONFIRMED (Jay, 2026-12-30):** painted, fixed-angle isometric 2D is the preferred look of places, after a [separate trial](superpowers/specs/2026-12-30-pottery-more-game.md#4-the-visual-direction-a-painted-isometric-room). The game stays 2D, so every rule that says 2D stands.

**CONFIRMED (Jay, 2026-12-30), for First Century, the prototype, only:** the player is a visitor with no powers and not a simulated resident. Their name and looks change nothing in the world. In the full Origin game the player controls the Guardian, as above and in [G-001](guardian.md#g-001--role-confirmed).

**CONFIRMED (Jay, 2027-01-01), for First Century:** telling somebody something can change what happens in the world. It doesn't have to. Watching and asking still change nothing. **PROPOSED:** only something the player really learned can be told. The listener may doubt it or do nothing, and decides by the ordinary rules. What was told is saved with the world, so the same seed gives the same world only with the same things told. Not authorized for code ([plan](superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md)).

**CONFIRMED (Jay, 2027-01-01), for First Century:** the player is a newcomer with no badge, whom people come to trust. In stories about friends, love and secrets they are not trying to be right, but to be a good friend. No page scores, grades or hints at a best ending.

**CONFIRMED (Jay, 2027-01-01):** places will later be built from separate pieces that can move and hold clues. Jay lays them out in Tiled and draws moving parts in Aseprite. Not authorized.

**CONFIRMED (Jay, 2027-01-01):** the insides of buildings are separate from the outside. You enter through a door, and the screen changes to the room. Homes stay closed unless somebody lets the player in. Towns are joined by a simple map, not by one continuous world. The first street is [planned](superpowers/specs/2027-01-01-millbrook-street.md), not authorized.

**OPEN:** the living world has no buildings, positions or daily schedules, so people on screen cannot yet follow their simulated lives. The first step of a [plan](superpowers/specs/2026-12-30-daily-places-and-times.md), a rule that works out where somebody was on a past day, was built on 2026-12-31. It is a draft that only a developer page shows.

The game is fictional worldbuilding, not a real-world political action plan. Starting conditions and events are scenario data rather than purported measurements or predictions of real populations.

## W-002 — Founding goals (CONFIRMED)
Historical injustice, the Black diaspora's experiences and restorative empowerment motivate the initial outreach. The player's intended destination is peace, liberation, freedom, unity and equal dignity of humanity, not racial supremacy or rule by the Guardian. Address corruption, poverty, preventable suffering, environmental damage, disrupted communities and access to education, resources and opportunity. Preserve individual freedom and cultural diversity. People can decline power and disagree peacefully with the Guardian.

Initial narrative: the Founder communicates globally with the Black diaspora, recognizing African Americans, continental Africans, Afro-Caribbean, Afro-Latino, Black European and other diaspora experiences, including mixed heritage. The owner envisioned subsequent education and empowerment of other people of color, followed by white communities, as a transition toward universal opportunity. This is an intended phased restorative narrative, not a measure of inherent moral value. Historical education should be evidence-based and distinguish facts from interpretations or political disagreement. Individual guilt must not be inherited.

OPEN: scope and criteria for phase rollout and diaspora self-identification/ancestry are not finalized; the prior discussion proposed context-sensitive self-identification and lived experience, but did not settle an operational rule. Do not use complexion or automated racial profiling as a proxy for worth or character. Conduct-based eligibility is defined independently. Singularities are universally possible without regard to race, gender, sex, phase or lineage.

## W-003 — Illustrative historical periods (PROPOSED, not scripted deadlines)

| Period | Possible developments |
|---|---|
| 2026–2050 | Awakening, relief, early empowerment, institutional formation |
| 2050–2100 | Reconstruction, independent institutions, scientific progress |
| 2100–2250 | Sustainability, early interplanetary settlement |
| 2250–2500 | Medicine, healthy lifespan research, interplanetary governance |
| 2500–2750 | Independent civilizations, successive Guardians |
| 2750–3026 | Wide-ranging advancement, diverse societies, uncertain future |

Phase labels previously discussed: I Restoration, II International Solidarity, III Institutional Reform, IV Universal Empowerment, V Human Advancement. Advancement criteria are OPEN; achievements, not calendar dates alone, should drive phases. Phase transitions can stagnate or reverse. Avoid hardcoding speculative dates as factual outcomes.

## W-004 — Civilizational priorities (CONFIRMED)
- Rebuild destroyed homes, cities, infrastructure and ecosystems; preserve autonomy and existing communities.
- Heal injuries, cure known diseases, research unknown diseases with science and dimensional labs.
- Increase sustainable access to food, housing, water, energy, education and medical care.
- Reduce drivers of crime, reduce reliance on prisons, prioritize prevention, justice and rehabilitation.
- Protect Earth and future settled worlds; interventions mitigate disasters rather than making regions immune.
- Develop science independently, including climate protection and weather regulation with ecological constraints.
- Explore and settle suitable uninhabited planets responsibly; no forced colonization or exploitation. Respect indigenous intelligent life and sovereignty, preserve non-intelligent extraterrestrial ecosystems, and require ecological assessment.
- Lifespan and mortality (CONFIRMED):
  - Natural life expectancy emerges from the simulation. It may rise, stagnate or fall with developments and circumstances; there is no predetermined progression curve.
  - A voluntary healthy-life extension of +25 to +50 years, authorized democratically, is a separate mechanism from natural life expectancy. Whether a society approves, rejects or revisits it depends on its evolving institutions, beliefs and conditions.
  - Each individual may receive at most one voluntary extension, of 25 to 50 years. Accepting it is always voluntary. No later change of government or policy restores eligibility for another.
  - Recipients still benefit from natural improvements in healthcare and longevity.
  - Immortality is impossible. Neither natural advances nor voluntary extensions, alone or combined, may circumvent this.
  - Illustrative possible biological ages: chronological 100 roughly comparable to today's 50, 125 to today's 80–90. Exact science and adoption timing are OPEN. Aging is not reversed by the Guardian's healing power.

## W-005 — Player experience (CONFIRMED core; UI PROPOSED)
Watch developments through a readable 2D interface with global and regional metrics, world events, soul examinations, individual profiles, timeline, ability lab, independent council, Guardian actions and eventually planetary exploration. The world advances when the player chooses, even without intervention. Player-controlled time: simulation.md, SIM-009. Playable detail and processing boundaries require further design.

## W-006 — Initialization, population and living cap (CONFIRMED)
Individual records: npc-system.md, N-005 and N-008.

### scaled Earth

Begin in the established present-world setting (2026–3026 timeline) with geographic Earth retained and a scaled, procedurally generated individual population, rather than billions of records from launch.

- One simulated NPC represents exactly one living individual, not a placeholder representing thousands of unseen identical people.
- Retain individual IDs, ages, histories, relationships, family records, decisions, ability instances and future agency, including for background inhabitants. Preserve v1.0/v1.1's randomized mixed-age initial population, life histories, genealogy, careers and independent development.
- Geographic Earth retains the identity and locations of regions and cities. Population scale is reduced rather than shrinking Earth itself. Use internally consistent demand, infrastructure and institutions for the simulated population.
- A reduced initial population grows or declines organically through births, deaths, migration, health, longevity, resources and social conditions; no artificial guaranteed population trajectory.
- The player creates their own Origin profile and chooses a starting location. Philadelphia is the owner's initial test region, not a forced spawn, fixed cast or canonical center of the world.
- The world can continue autonomously beyond the starting region and during Origin's absence.

**PROPOSED initialization:** version geography and demographic input datasets; record source year and scale assumptions. Map seeded demographic distributions to regions/settlements, with coherent household/family links, pre-existing occupations, institutions and initial relations. Ensure small places are not accidentally erased solely by rounding; choose representative coverage in a documented manner. Randomize individuals without hard-coding morality, ability outcomes or narrative roles based on geography or demographic identity. Initialize regional resources/production and demand at coherent simulated scale instead of importing unscaled real-world totals without adjustment.

### fixed living-population ceiling

- A fixed global in-universe population ceiling limits the number of living NPCs. It is a universal law neither Origin nor Singularities may override, including through supernatural life creation.
- Population growth remains emergent, with gradual regulation as the ceiling approaches and a hard final safeguard.
- Fertility trends, demographic behavior, resource availability, living conditions, societal development and mortality inform growth. Do not guarantee a specific rate or count.
- Existing NPCs must never be automatically eliminated simply to make room for births. Deceased NPCs retain historical/lineage records but do not count toward the living cap.
- Finite lifespan and W-004 remain authoritative. Longevity and life-extension effects alter turnover naturally; they do not create immortality, force societal collapse or exempt a population from the ceiling.

**PROPOSED implementation:** use validated living-count transitions and transactional capacity checks. Tune a gradual demographic regulation model with test populations; do not use forced killing or retroactive identity deletion. Validate concurrent births, universal conservation of identity, and cross-region migration (migration must not increase global count). Keep a versioned fixed cap for the run, not an invisible adaptive number changed whenever performance drops.

**OPEN:** exact starting population and global cap, scale ratios, demographic distributions, and the detailed near-cap regulation mechanism. Pregnancy, restoration, sacrifice, rebirth and clone cases are settled under Cap slot reservation below; other worlds remain open. Do not silently cancel a confirmed temporal mechanic or exceed the cap: surface any new conflict for creator review and block that interaction until resolved. No new abortion, death, disease or forced fertility rule is implied.

The illustrative 10,000 / 100,000 / 1 million / 10 million-plus benchmark sizes from discussion were development workload candidates, **not** approved starting limits or final caps. Select actual benchmark fixtures based on the hardware and measured performance.

### Scale without replacing people

**CONFIRMED:** World-wide individual history is retained across the millennium. The old cohort-as-person representation is superseded by N-005. Processing levels change without changing an individual's identity, intelligence, worth, opportunities, strength or autonomy.

**PROPOSED:** support detailed active/local simulation, periodic background simulation, event-triggered low-priority/dormant processing, and escalation for consequential individuals/events anywhere. Batch routine simulation and statistics without collapsing individuals into one identity or making all outcomes identical. Archive dead individuals, use sparse indexed relationships/genealogies, snapshot and compact routine history while retaining required canonical events, and defer expensive AI inference until meaningful. Remote developments can become significant without proximity to Origin. Never delete required genealogy, suppress important distant events, or change outcomes solely because an NPC is computationally less visible.

### Cap slot reservation (CONFIRMED)

In the Stage 1A prototype a death holds no place, because nobody can be restored there ([N-016](npc-system.md)).
The cap is an absolute universal law. A recently deceased person's slot is held while temporal restoration is still possible, and ordinary births cannot use it. Unused slots are released when the window ends.

| Event | Cap treatment |
|---|---|
| Ordinary birth | Needs free or already reserved capacity. |
| Conception and pregnancy | Capacity for the actual number of expected children is reserved at conception, even before the parents know. Without enough capacity, conception cannot occur. The engine never ends an existing pregnancy to enforce the cap. |
| Death reversal | Returns the person to their reserved slot within the reversal window (guardian.md, G-006; powers.md, P-008). |
| Origin's Sacrifice | Restores qualifying people whose slots are still reserved in the seven-day window (G-007). |
| Origin rebirth | Needs free capacity if a new individual is born. |
| Singularity emergence | An existing living NPC manifesting adds nobody, so the cap does not apply. An emergence that needs a birth is deferred without capacity: the opportunity is reevaluated when capacity is available, and emergence is not guaranteed. |
| Cloning | A clone with genuine independent consciousness and autonomous existence counts. Independence cannot occur without a free slot; until then the clone remains an extension of Origin. An independent clone is never forcibly removed. Temporary extensions of Origin are the same individual, whatever their appearance, and do not count. |

The limit on conception at a full cap is biological. It involves no forced sterilization or institutional reproductive restriction, and changes no NPC's desires or relationships.

### Restoration reservation windows (CONFIRMED initial policy, replaceable)

| Death circumstances | Slot reserved for |
|---|---|
| Qualifying ordinary reversible death | Up to 24 hours |
| Qualifying existential catastrophe death | Up to seven days |
| Irreversible death, including natural aging | No reservation |

A reservation keeps restoration possible; it does not guarantee it. Temporal ability limits (guardian.md, G-006; powers.md, P-008) still apply.

### Pregnancy when the gestating parent dies (CONFIRMED)

Survival of the pregnancy depends on gestational development and the medical or supernatural capabilities available. Reservations are kept while restoration of the parent or a viable pregnancy outcome remains possible. Surviving children take their reserved places. Reservations are released when the pregnancy is irreversibly lost. No reservation is held indefinitely. If no viable outcome is under way when the parent's restoration window ends (above), the pregnancy is lost and its places are released. The Simulation Engine alone decides that a pregnancy is irreversibly lost, from validated medical circumstances, available capabilities and temporal limits; neither AI agent can declare the outcome or release a reservation.

The multiple-birth margin is configurable before a simulation is initialized. **OPEN:** its size, to be set by demographic and performance testing; whether deferred emergence opportunities accumulate; what happens to a clone awaiting a slot if Origin dies; other worlds.