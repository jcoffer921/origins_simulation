# Power Engine — ability classes, growth and inheritance

## P-001 — Independent concepts (CONFIRMED principles)
Eligibility determines whether one can receive/use a power; ability class describes its potential scope; mastery measures actual proficiency; soul capacity determines number of abilities; compatibility measures fit. Up to five abilities per ordinary individual (Origin exempt); a soul may accommodate only one, two, three or four. A single highly mastered ability can exceed several weaker powers. Strength is not tied to the number of powers.

### Class taxonomy (PROPOSED labels)
The scope descriptions are illustrations. Overall class is set by the ability's dimensions (P-023), never by scope or area alone.
E personal enhancement, D local/street scale, C advanced/building scale, B large/city scale, A regional, S planetary/cosmic, Origin exceptional administrative class. Scope refers to the maximum capability including utility, not destructive output. A great healer can outclass a combat ability without combat applications. Singularity is a rare individual classification, not a standard ability class.

### Ability domains (PROPOSED taxonomy; owner agreed to define types before numerical enhancements)
Physical, sensory, cognitive, biological, healing, elemental, energy, psychic, spatial, temporal, material, environmental, cosmic, defensive, technological, mimicry, spiritual, reality. Multi-tag hybrids possible.
Examples: enhanced strength, memory, tissue restoration, plant growth, weather manipulation, teleportation, telekinesis, physical-law alteration. Exact lists may be expanded by the AI Ability Generator. Example generated hybrid: Thermal Equilibrium (environmental/energy; proposed Class B; redistribute heat, with capacity and range limits). Not a mechanically guaranteed ability.

Origin-exclusive administrative capabilities proposed: unrestricted power creation/distribution, global power revocation for Origin-created grants, universal soul examination, pact enforcement and Origin succession. Limited NPC variations of other powers may exist, and independent intrinsic natural abilities remain a separate question.

## P-002 — Training, evolution, decline (CONFIRMED)
Tier 3 and Tier 4 NPCs can strengthen abilities through mastery, unlock new abilities and combine compatible abilities. They can surpass their original class only through a separate awakening or evolution mechanism, never through training alone (P-010). Natural progression cannot be assumed to bypass eligibility constraints. Like an athletic pursuit: usage, education, practice, occupational experience, consistency, genetics, aptitude, self-control, rest, health, aging and injury affect performance. Disuse/illness/age may weaken power and mastery. Advanced abilities can emerge across future generations without Guardian inventing them individually. Number of powers is not a measure of overall strength.

Phase gating PROPOSED: early training/mastery and strengthening are possible; early class surpassing/new ability emergence may be limited/rare; later phases broaden them and permit combinations. Owner has not selected exact unlock phases, so do not hardcode timing.

## P-003 — Soul potential (CONFIRMED principle, dimensions PROPOSED)
Soul determines maximum individual potential and ability count. Character improvement can raise potential (incentive to grow), but aptitude, willpower, adaptability, self-control and compatibility also matter. Good character does not guarantee the strongest power. A morally problematic NPC may have large latent capacity but restricted access. Genuine motivations matter; some NPCs may exploit the system or pursue strength selfishly, and actual personal growth is not guaranteed. Do not collapse morality into one unchangeable statistic.

## P-004 — Genetic inheritance and choice (CONFIRMED)
- Two powered parents guarantee inherited supernatural potential; child may inherit one or mixed/multiple abilities within capacity, variants or combined powers.
- If only one parent has powers, inheritance is possible but not guaranteed.
- No-power/no-power couples exist; carriers of a supernatural gene may have no expressed ability. Carrier combinations may produce a power or more carriers.
- Spontaneous new abilities and mutations can emerge. Exact probabilities are OPEN, apart from the stated certainty for two powered parents.
- Occupation-specific grants possible even without inherited powers; anyone may be content without powers. All people have the choice to decline grants/participation. Ordinary access to careers and dignity should remain available; clearly distinguish genuinely ability-dependent specialized tasks from general employment.
- Awakening age, whether powers are expressed from birth or mature later, consent for children, and relinquishing naturally inherited powers are OPEN. Tier restrictions on inherited abilities are settled (eligibility.md, E-009 to E-011). Record inherited potential separately from expressed active abilities (PROPOSED data treatment).

## P-005 — Finite energy (CONFIRMED)
Only Origin has naturally unlimited normal energy (with previously stated costly-operation depletion). Others have finite reserves. Individual capacity, regeneration/recovery rate, efficiency, maximum output, endurance and training improve performance (PROPOSED tracked attributes). Unlimited reserves would not imply unlimited output. Singularities may achieve temporary unlimited energy or create enhancements; see singularities. Passive, active, rest and recovery formulas OPEN; no ordinary NPC attains indefinite unbounded energy via training.

## P-006 — Law of Power Equilibrium (CONFIRMED concept)
A natural law selectively halts or recalibrates unstable abilities. It does not indiscriminately wipe all powers, because naturally weaker and productive abilities underpin society. It should preserve stable medical/occupational, sensory, cognitive and ordinary physical enhancements where possible; risk/instability matters more than class alone. Origin is not governed by ordinary recalibration (PROPOSED); confirmed extraordinary energy constraints still apply. Natural law must not rely on arbitrary Guardian intervention.

PROPOSED stages:
1. Stable: ordinary progression.
2. Saturation: growth slows near threshold.
3. Evolution freeze: keep current strengths, stop further growth temporarily.
4. Recalibration: destabilizing enhancements become dormant or reduced to a sustainable state.
5. Recovery: progression resumes when stable.

Prefer targeted ability-level effects rather than reducing all individuals or removing core identities. Retain mastery/knowledge and essential functions when possible. OPEN: thresholds, measurements, triggers, rate, cooldown, locality/global effect, reset permanence, how Singularities interact with natural law, whether inherited abilities inherit reset state, and how possible loopholes are represented. The world remains imperfect; the natural law should not magically enforce identical outcomes or eliminate individuality.

## P-007 — AI ability generator (CONFIRMED desired capability, architecture PROPOSED)
AI generates ability/enhancement ideas and possible evolutionary paths based on genes, parent abilities, existing powers, soul capacity/compatibility, practice, occupation, technology, surroundings and era. It can invent abilities not named in the taxonomy. A generated ability definition is a proposal: a game rules validator admits it only when invariants hold. AI cannot alter canonical constants, fabricate eligibility, exceed capacity, assign forbidden abilities, create extra Singularities or silently bypass energy and class limits.

PROPOSED ability schema (design-level, not source code):
- stable ability id/name/description, categories and provenance;
- current natural class, relevant scaling dimensions with units and class limits, permitted effects and intrinsic limitations;
- cost profile, activation/cooldown, passive or active;
- prerequisites, eligibility/risk profile, soul compatibility, capacity slot cost;
- mastery progression (current mastery stored per wielder, apart from the stable definition), permitted evolution/hybrid relationships, inheritance metadata;
- equilibrium sensitivity, potential failure/recovery, occupational applications;
- version, approval/status, reproducible source/seed for persisted content.

CONFIRMED (v0.3): every generated ability gets a validated profile that persists, with identity, category, description, natural class, mastery, scaling dimensions and limits, capabilities, energy and recovery needs, and hard restrictions. It cannot be redefined for a convenient outcome. A creative use is not a new ability, an awakening or permission to exceed a limit.

Use a predefined validated starter catalogue and vetted AI proposals; persist generated definitions for reuse without a model call every tick. No AI output should directly mutate world state. AI provider, structured schema and offline fallback are OPEN.

## P-008 — Ordinary NPC temporal abilities (CONFIRMED)
Temporal abilities are localized and far weaker than Origin's. Healing does not include them: an NPC needs a temporal or compatible combined ability.

| Class | Maximum localized reversal | Status |
|---|---:|---|
| E | 1 minute | PROPOSED value within confirmed 1–5 minute E–C range |
| D | 3 minutes | PROPOSED, as above |
| C | 5 minutes | PROPOSED, as above |
| B | 15 minutes | CONFIRMED |
| A | 30 minutes | CONFIRMED |
| S | 60 minutes | CONFIRMED |

Singularities may exceed these limits (exact limits OPEN). Origin: 24 hours (G-006).

An S-class temporal healer in surgery can reverse up to one hour of one patient's state with little or no recovery for that ordinary localized use. This does not mean unlimited energy or use; larger or harder reversals can cost more.

**Death reversal (CONFIRMED):** suitable temporal NPCs may reverse certain recent deaths under specific conditions, far below Origin's capability. It reverses the events leading to death; it is not resurrection.
- PROPOSED: one person per intervention; the death is within the class window and is a reversible acute event (accident, surgical complication); higher energy cost and longer cooldown than ordinary use.
- OPEN: qualifying causes, whether every class can do it, targets per class, costs, recovery, and the rule preventing repeated reversals from stacking past the limits.

## P-009 — Ability scaling (CONFIRMED)
Class is the natural ceiling of an ability. Mastery is how much of that ceiling the wielder can access and how well they use it.

| Set by class and ability profile | Set by mastery |
|---|---|
| Maximum range | Accessible share of natural potential |
| Maximum intensity or output | Precision and selectivity |
| Maximum duration, capacity, complexity or penetration, where relevant | Control and consistency |
| | Energy efficiency |

- Not every ability uses every dimension. Class reflects the ability's function, not only destructive power: a superb healer can be S-class without being an S-class fighter.
- A skilled lower-class wielder can beat an inexperienced higher-class one through control, strategy, environment or compatibility, without exceeding their own ceiling.
- **Natural class** is the persistent ceiling. **Effective output** is what is achievable now; it also depends on condition and resources. Injury, exhaustion, suppression or environment can lower it, and an authorized amplifier can temporarily raise it, without changing class or mastery.
- Origin and Singularities keep their own ceilings and restrictions. Extraordinary potential does not grant mastery.
- There is one extensible framework with ability-specific profiles, not a hand-written table for every ability. Exceptional powers still need hard rules.

Example, two B-class fire wielders (illustrative, not numeric limits):

| | Novice | Master |
|---|---|---|
| Range | About one building | About a city block |
| Intensity | Burns ordinary combustibles | Can melt steel |
| Precision | Broad, poorly controlled | Can burn a rope without hurting the person tied with it, in suitable conditions |
| Energy | More waste | More efficient |
| Collateral risk | Higher | Lower |

OPEN: class thresholds, units per ability family, scaling curves, classification rubric, hybrid metrics, energy formulas, and modifier values, stacking and maximums.

## P-010 — Mastery (CONFIRMED)
- Tracked separately for each ability, from 0 to 100%. Example: fire 85%, teleportation 42%, regeneration 17%.
- Grows through training, experience, experimentation, mentorship and aptitude; nonlinear and harder near 100%, which is never guaranteed.
- Training cannot raise natural class. Class increases need a separate awakening or evolution mechanism with its own rules. Sole exception: extracted abilities (P-016).
- 100% is the limit at the current ceiling, not unlimited energy or freedom from restrictions.
- AI may propose mastery changes from valid experiences; the engine validates and stores them. Narrative claims alone are not progress.
- OPEN: curves, experience weights, training time, starting mastery, transfer between related skills, and mastery after evolution. 50% mastery need not mean 50% of each limit. Potential class: P-020. Awakening and evolution: P-021.

## P-011 — Ordinary mimicry (CONFIRMED)
Mimicry is one innate power with at most four acquired-ability slots; it does not use a slot itself. Ordinary copying, recovery from a dead mimic (P-014) and true extraction (P-015) are separate mechanisms.

- The copy's class is the lower of the source's natural class and the mimic's natural class. An S mimic can copy an S ability at S.
- The source's experience, training and mastery do not transfer.
- The mimic's class and mimicry mastery decide how well a copy is controlled. A copy below the mimic's ceiling is generally easier; a fully mastered C mimic can beat an inexperienced higher-class one in that use.
- Energy needs, hard restrictions, temporal limits and ability-profile limits still apply.
- PROPOSED: earlier practice with the same ability type may improve familiarity, without inheriting mastery or raising class.
- OPEN: control curves, training rates, familiarity tracking, compatibility, and sources with several abilities (a touch is not assumed to copy them all).

**Never copyable:** any ability of Origin or a Singularity, another mimic's power or stored abilities, or a copy of a copy. No tool, class reduction or mastery bypasses this. P-014 is the only, limited exception for dead mimics.

## P-012 — Copy activation and ranged tools (CONFIRMED)
- A natural mimic touches the eligible source or successfully uses a ranged tool on them. Touch is more energy-efficient.
- Ranged tools only stand in for contact and are not universally obtainable. A genuine one keeps the eligible class; a working counterfeit lowers it one tier (A source, C mimic: C by touch, D by counterfeit).
- Non-mimics cannot copy with them.
- NPCs weigh risk, distance and experience; they do not always choose touch.
- PROPOSED: a counterfeit may go unrecognized until learned, examined or experienced; authenticity is stored and never redefined; not every fake works.
- OPEN: the E-class floor for counterfeits, cost, range, acquisition, identification, durability and failure.

## P-013 — Copy retention and slots (CONFIRMED)
- An ordinary copy has no time limit while its source lives. The source's death removes it; the source's injury weakens it until recovery. Natural class does not change.
- The mimic's own injury, fatigue, mastery and resources also affect output.
- Copies and extracted abilities share the four slots. One acquired ability is active at a time.
- Mimics can discard and replace abilities, normally outside combat.
- Switching recovery is low to none in routine use and training, and moderate to high in active combat. Stronger abilities generally cost more energy.
- A mimic may care about a source's survival from their own motives, with no automatic alliance or telepathic knowledge.
- PROPOSED: recovery weighs mastery, energy, condition, both abilities and threat, and a nominal retreat does not remove the combat penalty. An ordinary copy should not stay usable after the source loses the ability to extraction.
- OPEN: injury scaling, unconsciousness or suppression, what the mimic senses about the source, the source-link after extraction, return of a lost copy after temporal restoration (never silent), switching curves, persistent effects after switching, and replacement during combat (no free switch or replacement is assumed).

## P-014 — Recovery from a dead mimic (CONFIRMED)
A living mimic may recover abilities stored in a dead mimic. A recovered ability lasts at most **10 minutes**, uses the shared slots and respects class and activation limits.
- PROPOSED: keep the original provenance and class cap; an ordinary copy still needs its original source alive; no re-transfer or re-recovery extends the ten minutes; store the expiry in simulation time.
- OPEN: activation method, how long after death, who holds underlying ownership of a recovered extracted ability, and several mimics using one body. Nothing recovered this way is permanent.

## P-015 — S-class extraction tool (CONFIRMED)
An exceptionally rare device, distinct from ranged copy tools, that removes and stores abilities.

| Parameter | Value |
|---|---|
| Introduced | Phase 3 |
| Initial number worldwide | 5 |
| Further devices | One every 50–100 simulated years |
| Charges per device | Up to 4; one regenerates every 30 simulated days |
| Operators | Mimics and non-mimics; non-mimics spend more energy |
| Who can use a stored ability | Natural mimics only |

- The source loses the ability. Nothing is ever duplicated.
- Origin and Singularities are immune under all circumstances.
- Charges belong to the device; a change of owner does not restore them.
- Operating the tool does not give anyone mimicry.
- PROPOSED: new devices start full; recharge is sequential and pauses at four; one charge per successful extraction; state survives save/load and fast-forward; an extracted ability is a single asset with provenance and one location, moved in atomic validated steps.
- OPEN: timing within the interval, placement, creation and discovery, lost or destroyed devices, charges spent on failure, ownership, storage capacity and security, consent and success conditions, transfer costs, discarded abilities, restoring a stripped source, and whether innate mimicry or an already extracted ability can be extracted (never to bypass the mimic-copying ban).

## P-016 — Extracted abilities (CONFIRMED)
- Permanent: independent of the former owner's life and condition. Uses one of the four slots.
- It starts at its current class and may develop toward the receiving mimic's natural class, never above it. This is the one exception to P-010's rule that training cannot raise class.
- Mastery and class advancement run at **50% of the normal rate**: about twice the time or effort.
- OPEN: milestones, costs, curves, starting mastery, an ability whose class exceeds the recipient's (it cannot be used above their class meanwhile), and the effect of the mimic's awakening.

## P-017 — Soul capacity and mimicry storage (CONFIRMED)
Soul capacity and mimicry storage are separate, linked limits.
- Every innate ability, including mimicry, uses one soul capacity slot.
- An ordinary copy uses a mimicry storage slot only.
- A permanently extracted ability uses both a storage slot and a soul slot.
- An ability recovered from a dead mimic uses a storage slot only. Recovering a previously extracted ability this way does not grant permanent ownership.
- Storage never exceeds four acquired abilities, counting copies, recovered and extracted ones together.

With mimicry as the only innate ability:

| Soul capacity | Maximum ordinary copies | Maximum extracted |
|---:|---:|---:|
| 1 | 4 | 0 |
| 2 | 4 | 1 |
| 3 | 4 | 2 |
| 4 | 4 | 3 |
| 5 | 4 | 4 |

Eligibility comes first (eligibility.md, E-009).

## P-018 — Extraction needs an accessible ability (CONFIRMED)
A sealed ability is inaccessible to its wielder and to any external extraction, whatever the tier. This protects what a Tier 2 person could regain and stops anyone from manipulating classifications to harvest abilities.

| Ability condition | Can be extracted? |
|---|---|
| Accessible | Yes, subject to the usual restrictions |
| Permanently sealed | No |
| Temporarily sealed | No |
| Restricted under Tier 3 | Only if that specific ability is accessible |
| Any ability of Origin or a Singularity | No |

## P-019 — Slots under suppression, sealing and removal (CONFIRMED)
Sealing and suppression limit access; they do not remove an ability from the soul or from mimicry storage.

| Ability condition | Occupies applicable slots | Usable |
|---|---|---|
| Active | Yes | Yes |
| Suppressed | Yes | No, or limited |
| Sealed | Yes | No |
| Permanently removed | No | No |

- A sealed ability keeps every slot it held before, in soul capacity and mimicry storage. Sealing creates no capacity, so unsealing never causes a conflict.
- Illicit grants (eligibility.md, E-012) need genuinely free capacity. A capacity-one person with sealed fire cannot receive new fire until the old ability is permanently removed by an authorized mechanism.
- Permanent removal frees capacity, subject to the applicable removal rules.
- Restoring a removed ability (guardian.md, M-011) needs enough free capacity at that time and never exceeds the soul's limit.

## P-020 — Potential class, per ability (CONFIRMED)
Each ability has its own current class, hidden potential class, mastery and advancement criteria (P-021). Current class is the natural class of P-009. Soul capacity stays an individual-level limit (P-003, P-017). This is separate from the guaranteed hereditary potential in P-004. Host class limits, tool caps and unique-entity restrictions still apply.

- Potential is hidden and dynamic. Significant personal growth, extraordinary experiences, breakthroughs and evolution can raise it. Raising it guarantees no class advancement and requires no moral improvement; eligibility is independent. Not everyone can reach S-class.
- The player sees demonstrated capabilities and indicators, never exact potential, in any profile, lineage, ranking, tooltip, filter, API projection or investigation view.
- Parental class and soul capacity guarantee nothing about a child's class or capacity (P-022).

## P-021 — Awakening, evolution and hidden criteria (CONFIRMED)
P-010 remains authoritative. Ordinary training raises mastery and practical proficiency; it does not directly increase class. Training may help meet an awakening or evolution prerequisite, but improving mastery, investing time, repeatedly using a power, or reaching a generic experience-point milestone never independently guarantees a class increase.

The existing P-010 exception for **extracted abilities** is preserved exactly as established in the current power/tool rules. Do not expand that exception to all inherited, copied, granted, sealed, or natural abilities; do not add or alter the extracted-ability training mechanics, tier ceilings, mastery rate, slot occupation or limitations here.

Awakening and evolution can advance class toward ability-specific potential when genuinely applicable and validated. Potential itself can grow through meaningful development under existing rules (e.g., significant personal growth, extraordinary experience, breakthroughs, or evolution). Capability growth and ethical eligibility remain independent; a malicious NPC may develop potential without becoming eligible or regaining access to a sealed power.

### Individualized hidden advancement criteria

Every applicable NPC ability has hidden, individualized advancement requirements. Different users of the same type and class of ability may have different awakening/evolution conditions, and a single multi-ability NPC may have distinct requirements for each ability. There must not be a universal, guaranteed checklist or procedure that reliably produces S-class users.

Possible contributing criteria (illustrative; not a compulsory universal set):

- A level or form of relevant mastery.
- A significant psychological, intellectual, or personal breakthrough.
- A novel, valid application of the ability.
- An extraordinary physical or supernatural experience.
- Resolving an individualized internal limitation.
- Demonstrating compatibility with another ability where applicable.
- An applicable genetic or soul-related development.

Generate requirements that are meaningful for the individual and ability, consistent with approved mechanics and attainable in principle in the world. Not every criterion is applicable to every individual; not every NPC will fulfill even potentially attainable requirements. Some NPCs never awaken or evolve at all, despite years of training, unusual experiences, or high potential. Others awaken earlier, later, or under circumstances unrelated to another user's advancement. Never force a breakthrough merely because an NPC is prominent or older.

Neither the NPC nor Origin receives an exact hidden checklist through ordinary profile UI. Their knowledge can evolve through training, observation, research, experience and any lawfully applicable examination mechanisms. Meeting the relevant requirements is necessary for the corresponding validated advancement event; it cannot bypass soul capacity, existing class/potential limits, eligibility restrictions, sealed status, extraction/mimicry constraints or other relevant laws. Do not equate dangerous experiences with guaranteed awakening, or manufacture crises to ensure advancement.

**PROPOSED implementation:** maintain ability-instance records with current class, potential class, mastery and references to individualized criteria; maintain criteria separately in engine-only state, with stable IDs, validated event predicates, provenance/state for evaluation, and contextual age/ability compatibility as relevant. The Simulation Agent may propose breakthroughs based on real observed history; the engine evaluates criteria and commits validated changes. The Overseer reviews anomalous interactions and exploits. Do not let a generic model-generated narration advance class. Balance criteria selection and difficulty in tests; no percentages, universal XP thresholds, or mandatory number of criteria have been approved.

### Example (illustrative only)

Two B-class fire users each have A-class potential:

- One may need advanced mastery and an intellectual breakthrough in understanding a new thermal application.
- The other may need a different mastery expression and a meaningful personal change followed by a validated new application.

The first could awaken at a relatively young age while the second trains for decades without advancing beyond B. The requirements are not known beforehand to the player, and neither result is guaranteed by the example.

## P-022 — Inherited dominance (CONFIRMED)
When a child inherits abilities from parents whose manifested powers differ in strength/class, development of the stronger/dominant inherited ability should generally take precedence or be more likely to progress further. This is a natural probabilistic tendency, not an absolute outcome, class cap, certainty of advancement or guarantee of eventual use.

Example: the mother possesses an A-class ability and the father possesses a D-class ability. A child inheriting both can be more predisposed to progress farther in the ability received from the mother, but their life and supernatural development may produce other outcomes. The example is subject to the existing inheritance, compatibility, soul-capacity and slot rules; it does not authorize automatic dual inheritance when those rules prohibit it. No initial inherited class, exact probability, mastery value or eventual class is predetermined by this example.

| Possible outcome | Interpretation |
|---|---|
| Dominant development | The stronger parental ability develops farther in the child. This is the more likely tendency in the example, not a mandatory scripted outcome. |
| Reversed development | The ability inherited from the initially weaker-powered parent develops farther or surpasses the dominant one. |
| Balanced development | Both inherited abilities develop to similar classes. |
| Combined application or hybrid evolution | The child may develop a creative combination of the abilities or a resulting compatible evolved ability over time under the applicable rules. |
| Limited or incomplete development | One or both inherited abilities fail to reach potential because the NPC does not meet requirements, has other priorities, is limited by circumstances, or dies. |

A child's eventual potential is not permanently capped at the relevant parent's current class. A D-class parent's inherited ability may develop beyond D in the child if their individual potential and canonical development support it. Parentage does not guarantee the child's current class, mastery, potential, moral eligibility or soul capacity. The inherited dominant ability does not make other abilities useless or prohibit their growth. NPCs may preferentially train or use a seemingly weaker ability because of personal interests or circumstances.

Combined applications and genuine hybrid evolution are distinct possibilities: an NPC may creatively use compatible existing abilities together without automatically gaining a new ability. If a combination constitutes a new/evolved ability, validate it using existing ability, compatibility, evolution, capacity and slot rules. This addendum does not define whether a given fusion combines, consumes, replaces or occupies slots or permits incompatible abilities; flag a previously undefined case for canon review rather than granting extra capacity or bypassing restrictions.

**PROPOSED implementation:** derive a configurable development predisposition from the inherited ability and the relevant parent's manifested class, together with genetics, distinct soul/ability characteristics, and individual variation. Store the tendency per inherited ability and allow actual history to produce different development. Do not set a deterministic ceiling equal to parental class, copy parental mastery, or choose the dominant ability once as an irreversible future trajectory. Keep dominance weights, distributions and edge-case handling configurable pending testing; use no fixed percentages in this version.

## P-023 — Multidimensional classification (CONFIRMED)
### Framework

Retain E, D, C, B, A and S overall ordinary ability classes. Class is a meaningful measure of inherent capability, not a measure of ethics, social value, mastery, political status or guaranteed combat outcome.

Every ability has its own profile across distinct dimensions:

| Attribute | Purpose |
|---|---|
| Depth | Complexity and kinds of effects the ability can accomplish. |
| Intensity | Magnitude or strength of its effects. |
| Range | Distance from the user or relevant point within which the ability can operate. |
| Coverage | Area, volume or number of targets affected concurrently. |
| Endurance | Sustainable duration and capacity before exhaustion under defined conditions. |
| Versatility | Breadth of valid applications supported by the ability. |

The dimensions can receive independent E–S ratings as part of their ability-specific profiles. A rating alone is not permission to exceed the underlying dimensional limits or any specialized rule. Use physically or mechanically meaningful units where appropriate.

- Each ability category identifies its defining/primary attributes. These determine the baseline ceiling for overall class (classification ceiling).
- Other/supporting attributes influence where within that ceiling the ability qualifies. **CONFIRMED:** an exceptional supporting attribute may raise the ceiling, only within limits set by that category's rubric. It never raises it automatically or without bound.
- Requirements differ across categories; an inherently narrow ability may need a different rubric from a complex one. No universal requirement for a fixed number of S-rated attributes.
- Do not use a single maximum of depth and area/range, a flat arithmetic average, a count of high ratings, or a generic combat damage score as the universal classifier.
- One exceptionally high attribute does not automatically establish overall S-class. Multiple profiles can validly qualify at the same overall class through different supported combinations.
- Preserve independence of natural class, per-ability potential, mastery, temporary conditions, and effective output.

**Superseded:** any draft catalog rule that automatically assigns overall class from the higher of depth or area/coverage, or otherwise ignores the defining-attribute ceiling.

### Calibration examples

These creator-approved qualitative anchors are not exhaustive quantitative thresholds:

| Ability | Qualitative class anchor / expected reasoning |
|---|---|
| Healing minor cuts on one person | Low-class ordinary healing (E is illustrative). |
| Healing only minor cuts but with citywide coverage | Depth alone gives a low baseline; exceptional coverage raises it to C–B. Coverage alone never qualifies a minor-injury healer for A or S, which need advanced regeneration. |
| Regenerating organs on one nearby patient at a time | A-class regenerative specialist, not automatic S. |
| Exceptional regeneration with extraordinary simultaneous treatment capacity/reach | S-class candidate only if category qualification and canonical limits are satisfied. |
| Wind affecting a city but only with harmless breeze effects | Vast coverage alone must not establish S-class. |

A narrow specialist may still be exceptionally valuable and outperform a higher overall-class individual at a specific task given mastery, context or specialty. The citywide and regeneration cases are conceptual comparison anchors, not changes to confirmed class-specific healer area, energy or temporal limits. Existing time-reversal windows and constraints must still be enforced.

**Proposed category rubric examples:** healing emphasizes depth/intensity, with coverage as a supporting attribute that can raise the ceiling within limits; elemental manipulation emphasizes intensity and coverage; teleportation emphasizes range and supported transfers; mind abilities emphasize type/depth and relevant reach; super strength emphasizes intensity and endurance. Determine the actual rubric with tests and creator review. Do not establish arbitrary numerical cutoffs or rewrite the catalog automatically.

### Progression compatibility

Preserve P-010 and v1.1's distinction between ability-specific current class, hidden potential, mastery, and individualized awakening/evolution.

- Ordinary training improves mastery and practical application **within** an ability's natural attribute ceilings. It does not directly increase natural class or silently upgrade inherent attribute ratings.
- Independent attributes and actual proficiency can develop differently over a lifetime. An increase in inherent class/ceiling must be a validated awakening/evolution or other expressly authorized progression mechanism; preserve the specifically approved extracted-ability exception without generalizing it.
- An individual can improve endurance efficiency, precision, effective reach, or new applications without a natural class increase.
- An attribute, overall class or potential cannot increase merely because the AI narrates a dramatic event. Hidden criteria and valid state changes govern advancement.
- Ability-specific potentials remain independent even within one NPC. Inherited dominance remains probabilistic. No class or mastery inheritance guarantees, no new free ability slots, no guaranteed attainment.
- Existing Origin and Singularity exceptional ceilings, uniqueness, power restrictions, copying/extraction rules and energy/cooldowns remain separate. Ordinary E–S scoring cannot erase them.

**OPEN:** rating-to-unit mappings, category rubrics, bounds and weights, advancement curves, and handling mastery upon evolution. The ability catalog is **not approved** as a whole; revise it, validate it, and return for creator review.

### Healing coverage (CONFIRMED)
Largest coverage shrinks as the healing gets more complex. No single area limit applies to all healing; 1,000 sq ft is a calibration point for advanced healing.

| Healing application | Coverage potential |
|---|---|
| Minor cuts and superficial injuries | Potentially citywide |
| Moderate injuries | More restricted |
| Severe trauma | Substantially restricted |
| Organ regeneration (A-class anchor) | Highly localized |
| Temporal death reversal (not part of healing) | Existing temporal limits (P-008) |

An S-class healer needs exceptional capability beyond localized organ regeneration.

## P-024 — Synergy and combined mastery (CONFIRMED)
**CONFIRMED:** An NPC's combined capability depends on what their abilities can actually do together, not how many they possess.

| Interaction type | Example interpretation (not a universal lookup table) |
|---|---|
| Amplifying | One ability strengthens or supports another within valid limits. |
| Complementary | Abilities compensate for each other's weaknesses, enabling a meaningful joint application. |
| Neutral | Abilities operate separately and do not provide significant combined capability in context. |
| Conflicting | Concurrent use interferes, competes for resources or reduces effective performance in context. |

Compatibility is contextual. The same pair can be beneficial in one application and interfering in another. Multiple B-class abilities may produce an A-class **individual** through extraordinary, validated synergy, even while each natural ability remains B-class. Multiple individually useful but mutually incompatible powers do not automatically elevate overall individual class.

Track combined/synergy mastery separately from per-ability mastery:

- Mastering two abilities independently does not grant proficiency in their joint use.
- NPCs may discover, practice, refine or fail to use combinations through experimentation, education, mentorship, environmental challenges and experience. NPCs do not receive an exhaustive recipe book by default.
- Record transferable lessons only where actual observed experience supports them; not every combination needs a permanent synthetic new ability.
- A legal combined application can have greater *joint* effect than its component outputs considered separately; it cannot independently exceed each component's applicable limits, bypass soul capacity, cooldowns, copying restrictions, hard rules, eligibility or other established supernatural laws.
- Distinguish combined application from actual hybrid evolution/new ability creation; apply existing rules if an evolution is proposed.
- Account for separate energy costs, duration, synchronization, condition and conflicting effects. No effortless infinite amplification, circular resource gain, or automatic permanent promotion.

**PROPOSED implementation:** store sparse discovered combination records linked to participant ability instances, application context, independently tracked proficiency, validated effect envelope, discovery/progression evidence and resource interactions. Avoid precomputing every possible combination for every NPC. Simulation Agent proposes effects; engine checks profiles, limits, conditions and progression; Overseer reviews complex edge cases and exploits. An individual-level classification can be re-evaluated after sustained, demonstrated combined capability without promoting any natural ability class.

**OPEN:** synergy mastery numerical scale, thresholds, forgetting/transfer, simultaneous-use limits, classification criteria for combined applications and balancing of shared resources. No fixed coefficients or additive class arithmetic are approved.

## P-025 — Individual base, peak and potential class (CONFIRMED)
These describe the person. P-020 potential describes one ability.

**CONFIRMED:** Distinguish ability-specific natural class and capability from the overall individual's three class measurements.

| Individual measurement | Meaning |
|---|---|
| Base class | Reliable, sustainable overall capability under normal conditions, including actually established sustainable synergy. |
| Peak class | Maximum currently achievable overall capability under exceptional but mechanically valid conditions; may be temporary. |
| Potential class | Future attainable overall capability, subject to development and limits; dynamic and not guaranteed. |

Illustration: an NPC may be B base, A peak and S potential. Another may have several B-class abilities and achieve sustainable A base through exceptional synergy. One momentary, exhausting S-class combined effect does not promote underlying B-class abilities or automatically establish S base.

Do not confuse:

- Individual base/peak/potential with each ability's current natural class and hidden potential.
- Current available output after exhaustion or injury with permanent loss of class.
- Temporarily supported output with mastery or permanent evolution.
- Classification estimates with authoritative classifications.
- Potential with certainty of attainment.

An accessible temporary peak is not an entitlement to every effect normally available to a higher-class ability; check the particular action's scope and constraints. Origin legacy restrictions and Singularity exceptions remain governed by their own rules.

**PROPOSED implementation:** use distinct fields for individual-level classification and ability-instance profile; keep derived assessment provenance and timestamps. Reassess when relevant validated state changes occur rather than every tick. Maintain auditability of why a synergistic base/peak assessment changed.
