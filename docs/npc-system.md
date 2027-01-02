# Autonomous NPCs, relationships, and generations

## N-001 — Independence (CONFIRMED)
NPCs act on their own. The player cannot puppeteer society. NPCs have unique histories, agency, goals, preferences, beliefs, careers, social relationships, emotions, power status and capacity. Governments, organizations, councils, businesses, researchers and communities are independently governed by their constituent NPCs or appropriate simulations. They can change the world without explicit commands from Origin. No universal loyalty or agreement and no scripted outcome designed to reward the player.
 
## N-002 — Psychology and growth (CONFIRMED concept, attributes PROPOSED)
Attributes evolve rather than permanently label characters: ambition, empathy, willpower, integrity, self-control, curiosity, trust, love, attachment, loyalty, independence, generosity, greed, fear, jealousy, resentment, adaptability, aptitude. Distinguish capacity to love from attachment, trust, dependence and consent. Love does not inherently confer morality or loyalty. Character can improve or deteriorate through relationships, hardship, education, decisions and experience; NPCs can pursue strength for selfish reasons, exploit loopholes or discover unexpected ways to use power.
 
Psychological modeling must distinguish intrusive thoughts, learned bias, ignorance, genuine discriminatory intent, behavior and coercive circumstances. Soul examination reveals relevant actual motives but does not convert the Guardian into an omniscient world observer.
 
## N-003 — Social relationships (CONFIRMED)
A living relationship network: friendships, romantic love, marriage, separation/divorce, parent-child relationships, extended family, mentoring, rivalry, grief, unrequited love, obsessive/unhealthy attachment, competing allegiances, political alliances and betrayals. Meaningful, unexpected, even unusual relationships emerge without scripts. The Guardian can form relationships too; NPCs may admire, fear, resent, love, disagree with or be indifferent to the Guardian. NPC consent and agency remain relevant. Relationships influence but do not predetermine actions, morality, or power capacity.
 
## N-004 — Life and occupations (CONFIRMED concept)
NPCs are born, grow, age, may pursue relationships and careers, migrate, practice abilities, change preferences, have children, retire and die. Some NPCs decline or never obtain powers; others receive ordinary, occupational, hereditary or spontaneous powers. Career systems should not make powered people the only valuable people. Example specialty roles: physicians/healing and disease detection; firefighting/heat resistance; construction/strength; agriculture/plant growth; research/enhanced memory; rescue/flight and sensors; environmental work/purification; astronauts/radiation resistance. These are illustrative; occupational licenses and training are OPEN.
 
## N-005 — Generational architecture (CONFIRMED)
Every NPC has a persistent individual identity, profile and genealogy (N-007; [lineage.md](lineage.md), LG-001). Processing detail varies ([simulation.md](simulation.md), SIM-006): routine activity may be aggregated, but individual records are kept. This replaces the earlier proposal to model the masses as cohorts. Promote notable actors without rewriting their history. Births, migration, aging, deaths, skills and significant decisions update world state. AI may propose stories and dialogue constrained by recorded state, without direct outcome control. Batching is a computational optimization: each member keeps its own state, outcomes and escalations, and batches never merge or destroy records. Starting scale and the living cap: [worldbuilding.md](worldbuilding.md) (W-006). Exact numbers, economy, policing, health system and NPC decision model details are OPEN.

## N-006 — Skill and knowledge (CONFIRMED)
NPCs hold separate mastery for each ability (powers.md, P-010) and act only on knowledge they have in-world. What the external AI learns never changes an NPC's knowledge or mastery (simulation.md, SIM-004).

How NPC decisions are made and when detail increases: simulation.md, SIM-005.

Consent boundaries, mental resistance and psychic networks: [mental-powers.md](mental-powers.md).

## N-007 — Persistent profile and knowledge (CONFIRMED)

### Required profile domains

| Domain | Data and behavior |
|---|---|
| Identity | Persistent NPC ID, name and naming history, date and place of birth, age, gender, ancestry, citizenship, current life status. |
| Biology and presentation | Genetic characteristics, visible appearance, physical attributes, health, relevant disabilities or conditions, biological age, lifespan characteristics. |
| Psychology | Three defining traits, underlying psychological attributes, current emotions, stress, resilience, fears, habits, interests, predispositions. |
| Morality and beliefs | Values, beliefs, ideology, behavioral history, eligibility state/tier and assessment history as established by the eligibility system. |
| Social life | Family and guardian links, friendships, partners, rivals, acquaintances, social affiliations, relationship attributes, reputation. |
| Economic life | Education, credentials, occupations and employment history, income, assets, possessions, wealth, economic circumstances. |
| Politics and institutions | Affiliations, ideological positions, institutional role, public influence, political history, civic participation. |
| Supernatural profile | Ability IDs and provenance, per-ability current class, hidden potential class and mastery, soul capacity, occupied slots, ability status (including sealed states where applicable), awakening and evolution history, energy and applicable restrictions. |
| Personal development | Zero to five aspirations with their importance and commitment, past aspirations, short-term goals, core motivations, skills, natural aptitude, acquired proficiency, habits and interests. |
| Individual history | Selective memories, significant experiences, achievements, losses, injuries, career changes, relationships, historical events witnessed. |
| Current state | Location, activities, plans, intentions, physical and psychological condition, needs, energy, simulation processing level. |
| Genealogy and legacy | References to biological ancestry, adoptive/guardian relationships, descendants, historical contributions, Origin/Singularity status history if applicable. |

Do not represent all data as a single mutable biography paragraph. Store structured fields and relationships and derive summaries from canonical data. A newborn does not need an education, occupation, or mature aspiration merely because those fields exist; use an appropriate unformed/not-applicable state and develop values at the relevant stage.

### Access and knowledge

The complete internal profile is distinct from the player's knowledge of that NPC. Publicly observed identity/background, known abilities, demonstrated mastery, public reputation, known relationships, and observed behavior can be exposed. Private motivations, exact potential ceiling, precise internal personality attributes, unknown history, and unrevealed information are not automatically visible. Origin's examinations may reveal only what established supernatural examination and consent rules authorize.

Lineage availability is an independent confirmed UI commitment: a player can open an NPC's lineage and historical family record. Do not treat the feature as a general license to reveal unrelated private profile fields.

**PROPOSED implementation:** use an authoritative profile plus separately scoped knowledge/discovery views, with explicit provenance and visibility metadata. Preserve precise values internally; provide qualitative observations/clues where the player is not entitled to exact information. Do not render exact potential through a tooltip, sorting control, API exposed to the client, or family statistic.


## N-008 — Population generation (CONFIRMED; generator steps PROPOSED)

No moral or eligibility inheritance: [eligibility.md](eligibility.md) (E-010). Power inheritance: [powers.md](powers.md) (P-004).

### Initial world population

At simulation start in 2026, create a procedurally randomized population with varied ages, backgrounds, and established life histories. Do not assume all NPCs begin as newborns or without relationships.

- Randomize individual personality traits with natural variation and coherent life backgrounds.
- Build existing households, biological/adoptive family relationships, occupations, education, aspirations, beliefs, experiences, and socioeconomic circumstances consistent with age and world conditions.
- Existing relationships and histories must reference real generated entities and valid historical events; avoid impossible ancestry, inconsistent ages, or disconnected conflicting records.
- The starting population is not a fixed cast with predetermined plot functions.
- Starting adults' lives are consistent and end at their present circumstances. Quiet lives are normal. Generated history is marked as initialization, and each occupation has an earliest year. Rules for M2: [M2B history](superpowers/specs/2026-12-25-m2b-history.md).

### Subsequent births

Natural births differ from initialization. A new NPC enters the simulation unformed in mature occupation, ideology, and aspiration, and then lives a genuine simulated history.

- Inherit biological characteristics and personality predispositions, with random individual variation. Do not mechanically copy the parents' three active traits. No trait, belief or aspiration is inherited automatically; genetic influence on temperament remains (N-014).
- Use upbringing, education, relationships, social environment, and experience to develop character; genetics are not destiny.
- At birth, establish applicable parents, siblings/half-siblings, extended family, household, adoptive parents or guardians. Record existing links accurately; as future relatives are born, extend the tree.
- Biological kinship is not the same as affection, trust, or familiarity. A biological parent can be absent while an adoptive guardian forms a strong emotional bond.
- A child is born innocent. Parental eligibility tiers, offenses, moral judgments, or supposed criminal tendencies do not automatically transfer. Children of Tier 1 and Tier 2 persons must not be classified into those tiers because of their parents. Apply the universal eligibility rules when relevant.
- Soul characteristics remain distinct from genetics. Parental ability class or soul capacity does not guarantee a child's capacity or potential.

### Weighted procedural generation (confirmed concept; proposed implementation)

Use a hybrid generator, not unrestricted AI biography generation and not uniform independent random choices for every field. Relevant inputs are (1) genetics, (2) soul characteristics, (3) environment and world era, (4) random variation, and (5) actual life experiences. The initial population uses randomized founder/pre-existing histories; later births use actual parent and world records.

Recommended generator transaction:

1. Assign a stable NPC ID and birth event or initial-population identity.
2. Validate parents, age, family and household links or bootstrap founder records.
3. Sample physical/biological features and independent psychological predispositions under coherent constraints.
4. Determine distinct soul data through the supernatural system, not a simple parental average.
5. Initialize the permitted personality profile, life stage, needs, health and relationships.
6. Initialize only age-applicable occupation, education, beliefs and aspirations.
7. For initial adults, generate plausible validated past events; for later births, log actual events going forward.
8. Validate all required invariants, persist, and index the record for simulation and UI.

Seeded, reproducible random generation is recommended for debugging and regression fixtures. Use distribution corrections rather than prescribing fixed family trajectories, careers, or social outcomes. No probability tables, trait inheritance coefficients, or class distribution percentages are established here; define and balance them separately. Never infer a person's moral character, intelligence, ambition, or competence from race, ancestry, gender, disability, or another identity category.

### Names in a new world

**CONFIRMED (owner, 2026-12-27), for new worlds only. Existing worlds keep their names.**

- The owner approved the lists: 200 first names for women, 200 for men, 60 for anyone and 300 last names. The counts are checked when the lists are read.
- First names follow the year of birth: OLDER before 1965, MIDDLE from 1965 to 1999, YOUNGER from 2000, and ANY in any year. Children born later in play use YOUNGER and ANY.
- A blocked full name is never made, and a blocked last name is never used. Capitals, accents and apostrophes make no difference.
    - If a first name would make a blocked name with the family's last name, another is chosen.
    - Someone who would get a blocked name by taking a partner's last name keeps their own.
    - The blocked lists are never shown to the player.
- No two living people in a family share a full name: parents, children, brothers and sisters, and partners. They also avoid first names one letter apart, such as Ava and Eva, while others are free.
- A full name that a living person in the county already has is avoided while others are free.
- Names never depend on looks, and nothing in the simulation depends on a name. The lists carry no race or ethnicity, and none is added.
- Search finds a name typed without its accents or apostrophe.

The files are in `src/origin/world`: `names.json`, `blocked-full-names.txt` and `blocked-last-names.txt`. After a change, run `py -3.14 -m origin.world.names` to check them, and give `region.py` a new `PRESET_VERSION`. Each rule here also binds births, marriages and newcomers once those are built.


## N-009 — Three defining traits (CONFIRMED)

Catalog: [npc-catalogs.md](npc-catalogs.md) (C-001).


Every NPC has **exactly three defining personality traits** sampled from an extensible catalog. These are the most salient descriptors, not the entirety of personality. Attributes such as empathy, ambition, integrity, aggression, sociability, curiosity, risk tolerance, self-discipline, resilience, and adaptability may be represented behind the scenes, independently of the three displayed defining traits. A dominant trait influences the probability and context of decisions; it does not force a specific action.

- Allow mixed desirable, neutral, and challenging traits. Their importance depends on context.
- Generally avoid directly contradictory defining traits; validate conflicts without forbidding nuanced mixed behavior.
- Traits affect decisions, not direct eligibility classifications. An aggressive person may act protectively; a charismatic person can abuse influence; a compassionate person may make a selfish decision.
- Through significant accumulated life experiences, a trait may be replaced. Keep exactly three active defining traits. Record the observed developmental causes and prior traits in history; do not arbitrarily re-roll the entire profile.
- Examples: Reckless becomes Cautious; Pessimistic becomes Optimistic; Selfish becomes Generous.
- **CONFIRMED 2026-12-27:** all 72 traits need a reviewed effect before M3 is accepted. An effect may be on work or learning, tested against the job balance first.
- In the Stage 1A prototype the player never sees the three traits. **PROPOSED:** decide which opposing pairs to exclude when all 72 are reviewed. Existing people keep theirs.

For newborns, the three-trait system must coexist with the principle of unformed moral character and inherited predispositions. **PROPOSED implementation:** initialize three provisional defining predispositions/traits, refine their expression with maturation and experience, and avoid attaching adult moral conduct labels as facts about an infant. The exact age-dependent presentation scheme is an implementation detail; do not treat inherited predispositions as actions or offenses.


## N-010 — Aspirations and motivation (CONFIRMED)

Catalog: C-002. An aspiration label never sets a tier; settled intent found by soul examination is judged under [eligibility.md](eligibility.md) (E-003).


Revised by the owner on 2026-12-25. This replaces the earlier rule of one primary aspiration with secondary goals.

### Capacity

- An NPC holds **zero to five** aspirations at once. Five is the prototype maximum and is configurable.
- Nobody has to have one, including starting adults, and a whole life without any is valid. Such a person keeps full autonomy, personality, initiative, needs and decision-making.
- Contentment without aspirations is distinct from dissatisfaction caused by having no direction.
- Short-term goals are separate and use no place. Core motivations also influence decisions and may include love, recognition, security, knowledge, wealth, justice, power, purpose, independence, belonging or service. Neither has a required number.
- Reaching the maximum never replaces an aspiration automatically. The NPC reconsiders the ones they hold and decides.

### Importance and commitment

Each aspiration has two independent values from 0 to 100. **Importance** is how much it means to the person. **Commitment** is how much effort, persistence and sacrifice they will give it. The two may differ widely and change separately, and neither guarantees a decision or an outcome.

- No separate priority is stored. The aspirations with the highest importance are the primary ones, and ties are allowed.
- Obsession is not a status or a label. It emerges from very high commitment, never guarantees success, and has consequences only through systems that exist: neglected aspirations, money, refused jobs, long training, relationships, health.

### Status

| Status | Uses a place |
|---|---|
| Active, temporarily blocked, or dormant but still desired | Yes |
| Fulfilled, abandoned, or permanently unattainable | No |

- **Permanently unattainable** applies once the person learns or accepts it. Until then the aspiration keeps its place and may still be pursued. The status is final; if the world later changes, the person may form a new, linked aspiration.
- Setbacks and long inactivity may prompt reconsideration. They never force abandonment.
- An abandoned aspiration may be rediscovered when circumstances permit and a place is free. It continues its original record as a new period.
- A fulfilled aspiration stays fulfilled in history. If its result is later lost, the person may form a new, linked one.
- Fulfilment may satisfy less than expected, may be regretted, and does not generate a replacement.

### Formation and influence

- Aspirations can form, conflict, gain or lose strength and change direction throughout life. None is assigned at birth.
- An aspiration must fit the NPC's era and what the simulation can do. Difficult and unlikely ones are allowed. Nobody forms one that is impossible for anyone in that era. If it is impossible only for that person, and they have no way to know, they may form it. None is generated impossible in a starting world.
- What is objectively possible is distinct from what the person believes is possible. They may underestimate the difficulty or overestimate themselves.
- Time and counts towards achieving an aspiration start on the day it forms. None is generated, or forms, while its result already stands.
- An aspiration never bypasses employment, education or qualification requirements. Aptitude does not guarantee success, and lacking it does not prevent trying.
- **Parents may influence** a child's aspirations: by example, expectation, pressure, a wish for approval, family legacy or their own unfulfilled ambitions. The child may also rebel or follow independent interests. Nothing is inherited automatically, and siblings may respond differently. An aspiration that began as someone else's may become the person's own, and one of their own may fade.

### History and privacy

- Past aspirations are kept permanently with their causes, progress and outcomes.
- A permanent event records each formation, each status change and each meaningful change in importance or commitment. Smaller changes add up with their causes and are recorded when they reach the threshold.
- Record the reasons that actually contributed, when they do. Never invent them afterwards. A starting adult's aspiration names an origin only if a generated event supports it; otherwise the origin is "not recorded".
- **PROPOSED:** record one or more origins: independent interest, personal experience, parental inspiration, parental expectation or pressure, family legacy, financial circumstances, educational exposure, professional exposure, social influence, personal adversity.
- Aspirations do not determine personality, competence, morality or eligibility.

Prototype values and the proposed list: [M2B aspirations](superpowers/specs/2026-12-25-m2b-aspirations.md).


## N-011 — Careers and skills (CONFIRMED)

Catalogs: C-003 and C-004.


An NPC's occupation develops through autonomous choices, interests, any aspirations (N-010), aptitude, education, training, qualifications and available employment or economic conditions. Careers may change across life. Do not assign career outcomes solely from three traits or supernatural class. Opportunity, inequality, institutions, technological advances, and historic events affect access.

### Working life (CONFIRMED 2026-12-25)

- **Nobody looks for work, applies or starts a job before their 16th birthday.** This holds in generated histories too. Someone who leaves school younger waits until that day, and is not counted as unemployed until then.
- NPCs decide for themselves whether to look for work, apply, accept, decline, stay, seek promotion, change career, resign, retire and return after retiring. Work, promotion and advancement are neither guaranteed nor a universal measure of success.
- An NPC judges only the vacancies they could plausibly know of. They know nothing of other applicants, rankings or how a hiring will end.
- Accepting a new job and leaving the old one are separate decisions where performance allows: leave at once, give notice, or stay until the new job starts. None is always best. A former employer need not take anyone back.
- An NPC never holds two incompatible full-time posts or two conflicting commitments to start work.
- Every occupation can be a legitimate lifelong career. Entry-level work allows proficiency, experience, advancement and higher pay. Staying in it does not by itself reduce satisfaction, ambition, competence or worth, and proficiency can grow without promotion.
- Promotion depends on available positions, qualifications, experience, proficiency and the person's own decision. Experience alone does not guarantee it, and it may be declined.
- Demographic identity never decides competence, eligibility, ranking or success in work.

Prototype values and details: [M2B employment](superpowers/specs/2026-12-25-m2b-employment.md).

### Retirement (CONFIRMED 2026-12-26)

- Retirement opens for everyone at 60. It is always a choice, and nobody is retired by a rule.
- People may keep working past 60, or retire and return to work.
- Someone under 60 may leave work, but that is not retirement and is never recorded or shown as such.

- Someone already out of work at 60 or over may choose to retire on a birthday.

This replaces the earlier prototype age of 55.

### Emergent occupations

The Simulation Agent may propose occupations in response to societal or technological developments; the Overseer evaluates feasibility and coherence; the Simulation Engine validates and registers them under the applicable approved occupation-creation rules. Neither agent can silently introduce a canon-changing mechanic or fabricate unachieved knowledge, prerequisites, or technologies. Careers can evolve over eras through specialization, obsolescence, new tools, and institutional change.

**PROPOSED implementation:** define catalog entries with field, required competencies, credentials where applicable, world-state prerequisites, incompatible conditions, and sector-specific availability. New registrations must use stable IDs, version and provenance. Simulate education/employment separately from aptitude. Distinguish job eligibility, hiring, performance, and personal career goals.

### Skills and natural talent

- **Natural aptitude:** predisposition or ease of learning a discipline, which can develop rather than functioning as an immutable ceiling.
- **Acquired proficiency:** actual competence gained through education, practice, mentorship, and experience.
- Aptitude and proficiency are distinct from supernatural mastery, current class, and potential class. Having extraordinary talent does not guarantee access to education, choosing that profession, or acquiring expertise.
- Learning opportunities, resource constraints, physical condition, and environment matter. NPCs may never realize their potential.


## N-012 — Memory, relationships and well-being (CONFIRMED)

### Selective memory

Maintain four broad memory categories: formative (upbringing, childhood, education), emotional (love, betrayal, grief, achievements), social (friends, disagreements, promises, interactions), and historical (events, social movements, disasters, Origin interventions). Not every routine interaction requires permanent full-text memory. Significant experiences can remain influential throughout life; others may fade. NPCs may recollect events imperfectly, misunderstand others, or hold conflicting beliefs about the past.

The Simulation Engine retains the authoritative record of meaningful events and verified state transitions. NPC memory is subjective and must not overwrite engine history. Generational stories and myths can diverge from recorded events even when the underlying event is known to the engine.

**CONFIRMED 2026-12-25:** an experience changes a person once, when it happens. Later choices read the person's present state and never score the past again, and no number of setbacks forces a response. Subjective memory is built in M3.

**PROPOSED implementation:** memory entries reference event IDs where available and contain subjective interpretation, salience, relationship impact, recollection confidence, and forgetting/consolidation metadata. Summarize repetitive, low-impact history rather than continually adding prose. Preserve identity, genealogy, and major historical records regardless of memory decay.

### Multidimensional relationships

Relationships exist from birth based on family/guardian and household links. Distinguish the objective relationship (biological parent, adoptive parent, sibling, partner, former partner, colleague, etc.) from subjective emotional relationships. These are not necessarily reciprocal.

Track affection, trust, respect, loyalty, attraction where age/context appropriate, fear, resentment, and familiarity. NPC A may trust NPC B while B distrusts A. One relationship can combine love and resentment or loyalty and disagreement. Relationship roles and emotions evolve based on actual interaction, shared experiences, separation, conflict, reconciliation, and other relevant events. A person may never marry or have children. Respect established consent and eligibility rules.

**PROPOSED implementation:** use typed objective relationship edges plus directed, independently updated relationship-state records; sparse storage for meaningful relationships rather than all-pairs matrices. Do not apply forced emotional reciprocity or equate biology with attachment.

**CONFIRMED 2026-12-27**, for the prototype from M3 ([M3 design](superpowers/specs/2026-12-27-m3-how-people-affect-each-other.md)):

- **Attraction and courtship are between adults only.** Each adult has a private attraction preference, drawn at 18. Some feel none. It is never shown, hinted at or counted, and affects nothing else. Starting couples get one that fits. The shares are in the M3 design, section 4.
- **Separating:** one partner may move out within the region. Children stay in one home both parents agree on, or with the parent who stays. Both remain parents.
- Marriage is not separate from partnership yet.
- Forgiveness can coexist with lasting distrust. Elapsed time alone never settles a grudge, and a lifelong one is possible but rare.
- **Neighbors** are fixed, invisible groups of about ten households. A household that moves joins a group where it now lives.

### Needs and temporary emotions

Separate persistent personality traits from current needs and temporary psychological state. Individual needs include:

| Domain | Needs |
|---|---|
| Physical | Food, water, sleep, health, shelter |
| Safety | Physical security, stability, financial security |
| Social | Friendship, companionship, age-appropriate intimacy, belonging |
| Psychological | Autonomy, purpose, recognition, self-esteem |
| Developmental | Education, achievement, personal growth |
| Supernatural | Energy recovery, ability control, training, ability-specific physiological needs if applicable |

Multiple emotions may coexist: happiness, sadness, anger, fear, anxiety, grief, loneliness, love, jealousy, hope, pride, shame, guilt, frustration, excitement, contentment. Needs and emotion priorities vary by individual personality, circumstances, goals, life stage, and relationships. Temporary emotional state influences but does not automatically override traits, morality, or agency. Having no aspirations is not in itself an unmet need, and fulfilling one may satisfy needs less than expected (N-010).

NPCs vary in resilience and stress thresholds. Prolonged hardship and unmet needs can contribute to psychological struggles or character changes. Supportive relationships, stable circumstances, and appropriate healthcare may improve well-being. Mental health conditions and hardship never automatically establish immoral conduct, criminal behavior, or eligibility classification.

### Outward behavior and private feelings

**CONFIRMED 2026-12-25:** this covers facial expressions and walking speed. **From 2026-12-27 it also covers what people do toward each other in public** ([M3 design](superpowers/specs/2026-12-27-m3-how-people-affect-each-other.md)). They may keep up appearances, so a true observation can mislead, but the simulation never fabricates a clue.

- Mood may influence both, but never through a fixed one-to-one link. The same mood can look different, and the same behavior can have different causes.
- Personality, urgency, circumstances and individual habits may also contribute.
- NPCs may consciously regulate how they appear.
- Players can observe behavior and interpret it. Observation never confirms the private emotional state behind it.

**PROPOSED:**

- Apply the same principle to the observable behavior that remains, including future body language, gestures and posture.
- Limit this rule to what observation reveals. What a player can learn by other means, such as a soul examination or mental powers, stays under the existing rules for those.
- How these influences are calculated, pending graphical testing.


### Friendships in the prototype (direction CONFIRMED, 2027-01-01; numbers PROPOSED)

- **Friendship is each person's own view:** they like somebody and know them well. It is never saved as a fact, and no page says "friends".
- What people do together is a fact: invitations, regular meetings and gatherings. Feelings grow and fade slowly, and affection never falls below half of its highest by time alone.
- The rules are in the [friends plan](superpowers/specs/2027-01-01-friends-partners-and-who-knows-what.md), sections 2 and 4. What is built is in the [report](benchmarks/stage1a-friends.md).

## N-013 — Worldviews and ideology (CONFIRMED)


NPCs develop individual beliefs rather than a single assigned lifelong ideology. Worldviews may include overlapping, internally complex positions on political systems (e.g., democracy, authoritarianism, socialism, capitalism, anarchism), religion or nonreligion, economic policy, social organization, supernatural power distribution and regulation, environmental priorities, and philosophical values. These examples are nonexhaustive; communities may create new ideologies as history develops.

Beliefs evolve through upbringing, social context, institutions, education, information, relationships, experience and introspection. Track the strength of conviction, open-mindedness, and ability to persuade. Beliefs and aspirations (N-010) may influence each other, but they are separate records and neither determines the other. NPCs may support some Origin decisions while opposing others, change their views, form social movements, religions and political parties, disagree with supernatural power distribution, or advocate alternatives.

**Disagreement with Origin is not itself a moral or eligibility violation.** Apply the established ethical eligibility criteria independently of loyalty. A person's worldview does not guarantee their conduct, and political/religious beliefs are not immutable traits assigned to infants. The engine may preserve confirmed conduct and eligibility state while individual or public opinions differ.


## N-014 — Genetics, appearance, life stages and lifespan (CONFIRMED)

Soul, capacity, potential and inherited dominance: [powers.md](powers.md) (P-020 to P-022).

### Inheritance and physical development

Genetic inheritance may influence skin tone, facial structure, hair texture and color, eye color, height, physiology, metabolism, health predispositions, aspects of natural longevity, learning aptitude, temperament, supernatural ability inheritance, and carrier status according to established ability rules. Siblings can differ substantially, express ancestral characteristics, carry unexpressed characteristics, and develop new variations. Neither physical appearance nor demographic identity determines moral standing, innate criminality, competence, or destiny.

Appearance evolves through aging, puberty, nutrition and exercise, living conditions, injury, hair and grooming, fashion, illness, medical interventions and supernatural changes. Use reusable and composable 2D assets and profile parameters rather than requiring one AI-generated image per NPC. Represent disability or conditions respectfully and without automatic negative character implications.

### Portraits

**CONFIRMED (owner, 2026-12-27):**

- A face is built from small drawn parts, the same way every time, from the world's seed, the person and their biological parents. It is worked out when viewed. Nothing is saved, and viewing changes nothing.
- Children resemble their biological parents with variation, and brothers and sisters differ. Adopted children keep their own looks. A person keeps the same features as they age.
- A portrait is always neutral. It never hints at traits, feelings, attraction, health or money, and looks affect nothing in the simulation.
- It works offline. AI may help draw the parts during development, never in the game.
- The owner approved the [test picture](design/characters/README.md#portraits). Portraits are on a person's page, in family lists, among bookmarks and in search, always at the age of the date viewed. Glasses, earrings and builds may come later.
- Conversations use option C (owner, 2026-12-30). Enlarge the speaker's neutral face in a round gold frame over a warm, blurred background. Keep the square portraits on profiles and in lists.
- Family lists on a person's page run partner, parents, brothers and sisters, children, then anyone else, with the oldest first in each group. Every brother or sister is called "sibling", never "half" or "step", wherever they live, and is listed only through a parent both pages show on the date viewed. A parent the player cannot see leaves no gap (CONFIRMED, 2026-12-27).

**PROPOSED:** the size of 64 × 64, how each feature is inherited, how common each one is, and the ages at which the drawing changes. The values are in `src/origin/knowledge/looks.py`.

**OPEN:** faces follow biological parents. If a later milestone allows a hidden parent, a face could reveal them. The owner will decide then whether that is a clue or a leak.

### Walking animation

**CONFIRMED prototype direction (2026-12-25):** everyone shares one universal walking cycle. Movement speed varies. Mood may influence it, but speed never confirms what a person feels: see [outward behavior and private feelings](#outward-behavior-and-private-feelings) (N-012).

**CONFIRMED again by the owner (2026-12-29), with how to make it. Recorded, not authorized to build:**

- **One plain body,** in the style and size of the [pottery room](design/interiors/README.md), drawn from the front, back and side. The other side is mirrored, so walking art must have no bright edge light (CONFIRMED again, 2026-12-30).
- **Skin and clothing colors** are changed by code.
- **Head and hair are separate:** three drawings a person, which follow the body.
- **Aprons and bags** are separate layers.
- **Speed** can differ between people.

**OPEN:** this body is larger and more finely drawn than the [Millbrook lineup](design/characters/README.md#design-decisions), which sets the style so far, and than the 32 × 48 walk study. Whether it replaces them everywhere, and how children and the seven builds are drawn, is not decided.

**PROPOSED, pending graphical testing:** the exact speed multipliers and how a person's speed is calculated. The [walk study](design/animations/README.md) compares 0.75×, 1× and 1.25×; no mood is assigned to any of them.

### The player and walking figures

**CONFIRMED FOR TESTING (owner, 2026-12-30):** the player and new walking figures use a [taller, more detailed style](design/characters/taller-style/README.md). The 2,000 residents' [generated portraits](#portraits) stay as they are.

**CONFIRMED (owner, 2026-12-30):** one plain body and one shared walk for now, as [above](#walking-animation).

**PROPOSED, until one walking figure is accepted:** walking figures use 3 builds and 3 heights. Also PROPOSED: portraits offer every choice.

**OPEN:** the new sheets [differ](design/characters/taller-style/README.md#differences-from-the-approved-sheets-and-the-code) from the approved ones and from the code.

### Life stages and lifespan

Life stages: infancy, childhood, adolescence, early adulthood, adulthood, later adulthood and elderhood. Relevant interests, physical and psychological development, attachment, education, career, participation, relationships and ability access evolve with stage. Do not force parenthood, marriage, traditional milestones, higher education, retirement, or a particular life path.

Initial human aging follows plausible baseline human biology. Lifespan, immortality and voluntary extension are governed by [worldbuilding.md](worldbuilding.md) (W-004): no individual can become immortal or permanently ageless. Lifespan can lengthen through better living conditions, medicine, nutrition, sanitation, safety, healing abilities and other validated developments, and life expectancy can fall when conditions worsen. A single prosperity meter does not trigger it, and no numeric maximum, growth curve or age of death is set. Longevity never implies invulnerability, and existing death, reversal, sacrifice and succession rules are unchanged.

**PROPOSED implementation:** track biological age, health, age-related risks and longevity modifiers separately from chronological age; derive life expectancy from actual conditions; enforce finite lifespan even when modifiers combine.

An extended-lifespan society may face population pressures, intergenerational wealth accumulation, political incumbency, changes in family structures, institutions and resource demand. These consequences should emerge from world systems, not from guaranteed catastrophe or prosperity. No universal age threshold for stages or maximum lifespan is established here; model interventions via validated world capabilities.


## N-015 — Decision drivers (CONFIRMED)

Agent and engine boundaries: [simulation.md](simulation.md) (SIM-001 to SIM-003, SIM-006).


Decision-making considers personality, needs, aspirations, current emotions, beliefs and values, subjective memories, relationships, skills and abilities, environment/opportunities, and incomplete knowledge/uncertainty. NPCs are not omniscient and do not automatically choose the globally optimal action. They can be inconsistent, irrational, short-sighted, altruistic, selfish, regret choices, learn, and change plans. A poor outcome is not automatically a faulty AI decision.

NPCs cannot bypass physical laws, consent systems where they are enforced, resource limits, eligibility requirements, occupational prerequisites or other canonical constraints by proposing actions. The engine validates whether an attempted outcome can occur and what consequences arise; NPC decisions do not guarantee success.


## N-016 — Death and archive (CONFIRMED)

Family records: [lineage.md](lineage.md).


On validated death, transition the NPC from active simulation to an archived historical state. Preserve permanent identity, dates, genealogy, relationships, accomplishments, career, institutions, ability and Origin/Singularity history, major events, contributions, property/estate history and relevant records. Do not continue routine autonomous decisions by a deceased NPC. Any exceptional reversal must use existing temporal/death rules and reconcile state; the archival mechanism itself cannot resurrect people.

A deceased person's contributions may persist through descendants, scholarship, art, inventions, institutions, students, laws, cultural traditions and historical influence. Public interpretations can change, including forgetting, rediscovery, celebration, disagreement and controversy. The engine's authoritative record is distinct from these interpretations. No NPC's identity is completely erased merely because they die, are forgotten, become obscure or their lineage ends.

**CONFIRMED for the Stage 1A prototype (2026-12-26), from M3:** when someone dies, their job, their search, their applications and any accepted job end at once, and their post is advertised. Origin does not exist in the prototype, so death there is permanent. **It holds no place under the living cap, because nobody can be restored.** The existing restoration code stays as it is. The part about work is built (accepted, 2026-12-28, [report](benchmarks/stage1a-births-deaths-numbers.md)); no one dies in an ordinary world yet.

**OPEN:** what a restored person gets back, once restoration is possible.

**PROPOSED implementation:** retain compact immutable identity and event references, archive expensive inactive state as appropriate, and build searchable history views on demand rather than running dead-agent inference. Keep corrections or existing-law reversals auditable. Preserve genealogical links even when individual records are unloaded from the active simulation.

