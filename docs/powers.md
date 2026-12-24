# Power Engine — ability classes, growth and inheritance

## P-001 — Independent concepts (CONFIRMED principles)
Eligibility determines whether one can receive/use a power; ability class describes its potential scope; mastery measures actual proficiency; soul capacity determines number of abilities; compatibility measures fit. Up to five abilities per ordinary individual (Origin exempt); a soul may accommodate only one, two, three or four. A single highly mastered ability can exceed several weaker powers. Strength is not tied to the number of powers.

### Class taxonomy (PROPOSED labels)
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
- Awakening age, whether powers are expressed from birth or mature later, consent for children, handling of heredity and tier restrictions, and relinquishing naturally inherited powers are OPEN. Record inherited potential separately from expressed active abilities (PROPOSED data treatment).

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
- OPEN: curves, experience weights, training time, starting mastery, transfer between related skills, and mastery after evolution. 50% mastery need not mean 50% of each limit. Potential class and advancement are for question 5.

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
