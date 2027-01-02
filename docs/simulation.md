# Simulation and engineering direction

## Product requirements
CONFIRMED: player controls the main Guardian, not society. 2D readable UI, civilization progresses independently 2026–3026. Independent NPC decisions, autonomous institutions and emerging history. The player must be able to pause, control time flow and observe consequences; exact UI controls are PROPOSED. No development authorization yet.

## Proposed modular engine boundaries
| Engine | Responsibilities |
|---|---|
| Guardian | Player actions, energy, powers, intervention, recovery and succession |
| NPC & relationship | Autonomous decisions, attributes, careers, family, significant social relationships, generation changes |
| Power | Eligibility, grants, capacity, mastery, hereditary potential, energy, equilibrium, catalog and rules |
| Singularity | Unique living slots, emergence, hidden archetypes, talent, energy/artifact progress, history |
| World | Regional population, governments, institutions, economics, resources, environment, technology and settlements |
| Event | Crises, research discoveries, accidents, conflict resolution, recovery, narrative event proposals |
| Time | Seeded ticks, aging, births, deaths, calendar, succession and periodic checks |
| History | Chronological immutable event ledger/projections, save/load, replay and player visibility |
| Presentation | Map or regional overview, dashboards, character profiles, controls, council and history interfaces |

## Proposed engineering invariants
- Engine state and rules are independent of graphical rendering. An NPC can act while the user examines another region.
- Use reproducible random draws and deterministic ordering of state transitions per tick. A fast-forward of a fixed duration should not distort death or emergence probability just because the UI renders fewer frames; single and batched advances with identical actions/seed should produce equivalent outcomes.
- Keep active/dormant Singularity slots and ancestry links consistent. Multiple simultaneous emergence attempts are serialized against the uniqueness invariant.
- Do not ask a language model for every NPC decision. Use local behavioral rules, goals/needs, stochastic transitions and aggregated routine updates (individual records persist, npc-system.md N-005); reserve AI for meaningful proposals, unique dialogue/context and ability definitions. Exact performance architecture, map geography, historical data source, time scale, platform and framework OPEN.
- AI is not the simulation authority. Validate generated proposals against permitted effects, energy, capacity, status/invariants and the existing rule catalog. Persist accepted generated content with provenance/version, prevent arbitrary or retroactive rewrites.
- Differentiate private world truth, public reports, Guardian knowledge, player-observable interface state. The Guardian's soul perception and sporadic visions are scoped; do not expose secret NPC histories or Singularity identities merely because they exist in storage.
- Use a durable snapshot plus event history; protect save/load from rerolling or duplicate event application. Exact storage/database approach OPEN.
- Simulated metrics and factions must be scenario assumptions and outcomes, not purported real-world truth. Do not hard-code demographic morality, guilt or propensity.
 
## Proposed UI concept
A restrained 2D management interface with date, phase, Guardian state and controls; world/region overview, trends, event feed, NPC profiles and genealogy, ability lab, soul examinations, justice/council, timeline, science/space progression. Interventions and NPC responses are logged. Use plain readable labels, accessible controls, no reliance on flashy graphics. Mode after Origin ends OPEN.

## Proposed core event/state design (not implementation)
- NPC created / aged / died, relationship changed, career changed, migrated.
- Eligibility examined / classified / appealed / updated; power grant / refusal / suppression / revocation.
- Training complete, mastery changed, ability evolved / mutated / combined / recalibrated, energy changed.
- Singularity emergence / discovered / death, archetype vacancy, Transcendence.
- Guardian intervention / depleted / recovered, pact adjudication, retirement / death / succession / recall / loss of class.
- Crisis, discovery, election, institutional reform, resource/environment impact, phase advancement.
 
Detailed data contracts, transactional logic, save model, UI flows, content and era-specific rules remain open. Keep this file architectural guidance only until owner authorizes implementation.

## Originless Era
PROPOSED Observer Mode: the player inspects statistics, history, relationships and events but cannot intervene. Control resumes when a new Origin emerges (guardian.md, G-008). Exact player-control and endgame rules OPEN.

## SIM-001 — Simulation Agent (CONFIRMED)
Generates significant NPC decisions (SIM-005) that fit their personality, knowledge, goals and relationships; interprets abilities within their limits; proposes creative uses, training, discovery, mastery changes and political, social and economic developments. It submits structured proposals. It cannot change canon, raise a natural class, bypass a cooldown, rewrite an ability or write invalid state.

## SIM-002 — Overseer Agent (CONFIRMED)
Sits outside the simulated world; no inhabitant, including Origin and Singularities, can know of or affect it. Reviews complex, new, ambiguous, contradictory or world-altering proposals; detects exploits and inconsistencies; records validated interactions; and proposes improvements. It does not review routine actions, steer outcomes, rescue the world, retcon, change probabilities or bypass hard rules. Material rule changes need creator approval.

## SIM-003 — Engine authority (CONFIRMED)
Agents propose and interpret; the engine validates and commits. It is the authority on class ceilings, energy, cooldowns, mastery, awakening, exceptions and world state. No agent approval overrides a hard rule. Valid autonomous outcomes stand even if unwelcome.

PROPOSED flow:
1. The Simulation Agent submits a structured proposal.
2. The engine pre-validates and routes it. Clear rule violations are rejected, not escalated.
3. Routine actions are validated directly. Complex or new ones go to the Overseer, then back to the engine.
4. Valid: atomic state update and event record. Invalid: reject or request a compliant alternative.

State stays unchanged while an under-specified interaction is reviewed, and resolution is bounded and auditable. OPEN: queue, escalation thresholds, fallback and interfaces.

## SIM-004 — Two kinds of learning (CONFIRMED)
NPC mastery is in-world and individual. AI improvement is out-of-world: validated knowledge, testing, consistency checks, developer feedback and controlled updates, with no assumption that model weights retrain during play. A one-off or erroneous event never becomes a rule.

PROPOSED: a versioned canonical rule store separate from world history and NPC memory; reviewed interaction knowledge with conditions and rule versions; failed examples kept as regression cases; isolated evaluation before live use; audit of why actions were accepted, rejected or escalated, without private AI reasoning; typed, schema-versioned ability profiles with provenance.


## SIM-005 — Hybrid NPC decision-making (CONFIRMED)
The Simulation Agent handles high-level reasoning, not every action.

| Level | Mechanism | Examples |
|---|---|---|
| Routine | Local rules | Eating, sleeping, commuting, attending work |
| Behavioral | Personality-driven algorithms, no AI call needed | Choosing friends, spending money, hobbies, training abilities |
| Significant | Simulation Agent | Major life decisions, moral dilemmas, political ambitions, betrayals, unprecedented events |

The behavioral level reflects personality, motivations, experiences and circumstances.

Significance depends on context. Going to work is routine, but an NPC who recently awakened an ability and faces an employer who discriminates against supernatural people may be escalated.

Detail rises with involvement in significant events, influence over people or institutions, relationships and ongoing conflicts, closeness to active events, and unusual circumstances. Any NPC, including an E-class one, gets deeper reasoning for a life-changing decision.

OPEN, for technical design: escalation thresholds, simulation frequencies and AI budgets.

## Mimicry and extraction state
The engine validates slots, class ceilings, source condition and death, recovery expiry, device charges, ownership, immunity and progression (powers.md, P-011 to P-016). Neither agent may alter these to rescue an NPC or guarantee an outcome.

## Mental-power records and processing

Use structured and versioned records rather than unrestricted narrative adjudication. Possible records include:

- Mental capability profiles, per-ability mastery and temporary modifiers.
- Contextual consent permissions, boundaries and their withdrawal.
- Mental interaction records with participants, actual effects, duration, resources, resistance and observer-specific awareness.
- Psychic network membership, active contributions, resource accounting and interruptions.
- Conduct events with agency and coercion evidence; victim-specific multidimensional impacts and any restoration.
- Rehabilitation history, reevaluation schedule and independently supported eligibility findings.
- Origin-removal and restoration provenance.

Resolve routine supported interactions through deterministic or reproducibly seeded engine rules; escalate exceptional ambiguous cases to the Overseer without committing unauthorized changes. Avoid per-NPC, per-tick AI inference. Aggregate background activity where suitable, preserve individual records for consequential events, and use event-driven updates to manage persistent mental effects and networks efficiently.

Maintain privacy between NPC knowledge and authoritative world state. Neither detection nor an institution's investigative interest automatically provides access to the engine's records.


## Pact, legacy and warning state
### Proposed persistent state

Maintain distinct records for:

- Current Origin holder, legitimate succession history and personal warnings.
- Pact version, qualifying incident identity, linked clauses, adjudication type, warning transition and final finding.
- Council proceedings and institutional accountability events, with findings and the separate accumulation state.
- Legacy restriction state attached to Origin Class, independent of a holder's personal warning count.
- Validated recovery events and personal mastery state.
- Global Singularity escalation data and per-archetype occupancy, birth conditions, individual capabilities and independent relationships.
- Restorative and political world history, crisis notifications, and pillar-related findings.
- Hidden NPC attributes, partial information and observer-specific discovery history.
- Eligibility and illegitimate grant records separate from actual power possession.

Use event-driven and deterministic or reproducibly seeded validation where possible. Escalate novel or ambiguous cases to the appropriate review process without inventing automatic exemptions. Avoid mandatory live AI inference for every NPC or simulation tick.

### Atomic transitions and exploit considerations

- Third-warning death, warning recording and relevant successor-state scheduling should be consistent even if time is paused, accelerated, saved/loaded or multiple events are processed together.
- Prevent multiple warnings for one incident, while retaining separate valid incidents.
- Preserve warning/legacy records across normal transfers, identity alterations, temporary time manipulation and successor changes.
- Reject hard-prohibited grants and actions even if initiated indirectly.
- Distinguish explicit automatic-rule violations from hidden council-dependent conduct. Do not grant NPCs engine-level knowledge to expose a successful covert action.
- Preserve one-living-per-archetype restrictions even when Singularity emergence modifiers are high.
- Do not increase the class or mastery of an individual merely by editing narrative text.
- Do not force players to act against their will, force a sacrifice, or introduce a guaranteed antagonist to "punish" darker decisions.

These are proposed engineering safeguards, not authorization to implement now.


## SIM-006 — NPC processing levels (CONFIRMED)

A level sets how much attention an NPC receives. Each individual decision still uses the mechanism in SIM-005.


| Level | Use and processing |
|---|---|
| Background | Routine aging, needs, work, economic activity, relationships, travel and basic choices processed largely by rules, scheduled events or aggregated updates. Individual records persist. |
| Active | Significant commitments, conversations, relationships, training, conflicts, local developments, career changes and decisions needing more frequent or selective AI interpretation. |
| High-impact | Complex, consequential decisions and events in major governance, scientific breakthroughs, supernatural developments, societal conflict, disasters or other civilization-changing situations. Escalate to advanced reasoning/review when warranted. |

Levels are processing priorities only. They do not alter an NPC's intelligence, morality, power, talent, likelihood of a meaningful life, or whether their history is preserved. No individual is permanently assigned a level. A background NPC may discover an exceptional ability, become an active participant, form a major organization, receive high-impact processing and later return to background. Escalate important world activity even when the player is far away or unaware. Player proximity can affect detail but must not become the only escalation mechanism.

**CONFIRMED 2026-12-25:** significant circumstances bring timely individual attention wherever the person is. Examples are a lost job, financial hardship, competing offers, a deadline that matters, or a real decision about a deeply held aspiration. Ordinary scheduling returns once the matter settles, and other obligations stay scheduled. A bookmark or a browser visit changes no decision.

**PROPOSED for M2:** use existing events, deadlines and need thresholds, without constant checking. High importance alone does not keep a person at frequent processing. Measure how often attention rises, for how long, and any missed opportunities.

**PROPOSED implementation:** event-driven scheduling, relevance scoring, queued work, bounded context assembly, escalation rules, cached structured state and summarized memories. Use efficient spatial/social/occupation indexes and aggregate routine activity while preserving individual identity, outcomes and genealogy. Budget AI inference without silently dropping major world events or limiting meaningful advancement to visible NPCs. Exact thresholds, cadence, context budgets, population representation strategy and operational targets must be measured on prototype workloads.


## SIM-007 — NPC and lineage storage (PROPOSED)

This section describes a recommended data model; names and technologies are illustrative rather than mandated. Adapt them to the project's existing codebase and schema conventions.

| Logical record or service | Responsibilities |
|---|---|
| NPC identity and state | Stable identity, current world state, creation/birth, lifecycle, processing level, references to domain records. |
| Biography and event index | Significant events, verified outcomes, timelines, history references and archived records. |
| Trait catalog and active assignment | Versioned extensible catalog, exactly three active traits per NPC, development and historical changes. |
| Aspiration and motivation catalogs | Age/context suitability, zero to five held aspirations and all past ones, importance, commitment, status, periods, causes, short-term goals, motivations (N-010). |
| Skill and occupation catalogs | Aptitude, proficiency, qualifications, prerequisite expressions, occupational registrations and availability. |
| Psychology and needs state | Underlying behavioral values, emotion/need updates, stress and development. |
| Belief state | Multiple beliefs with conviction, independent traits, evidence of changes over time. |
| Family relationship graph | Permanent biological/adoptive/guardian/partner edges and historical timestamps; scope-aware graph traversal. |
| Directed social relationship state | Emotional attributes per meaningful directed relationship and relationship events. |
| Genetics and appearance components | Inheritance and expression parameters independently represented from soul and morality. |
| Supernatural profile integration | Canonical ability IDs, eligibility, soul capacity, class, mastery, hidden potential, roles, and applicable restrictions from existing systems. |
| Processing scheduler | Priorities, transitions, activity/event triggers, AI budget and escalation. |
| NPC knowledge and public views | Separate subjective memory, perception and player-visible projections from canonical facts. |
| Historical archive and genealogy projection | Searchable identities and timelines, as-of queries, bookmark persistence, derived family lifecycle statistics. |

Prefer append-only canonical events for major identity, birth/death, family, career, meaningful personality, role, and historical transitions, or an equivalent auditable implementation. Avoid recording every low-level action at unlimited fidelity. Snapshot and index stable state where appropriate. Use event references to prevent duplicate contradictory histories across NPC, family, institutional and world records. Validate references before commit and design updates for concurrency, rollback and idempotency. Do not base persistent identifiers on display names or derived traits. Catalog additions must remain backward compatible with saved state.

## SIM-008 — Investigation architecture (PROPOSED)
Player-facing rules: [singularities.md](singularities.md) (S-006, S-007).

Use these same engine/agent separation principles for additional emergent mysteries (disappearances, historical controversies, criminal investigations and unexplained supernatural events) where appropriate. This is a reusable architectural recommendation; it does not add arrest, legal procedure, psychic search, new evidence powers, or other unrelated gameplay canon.

A possible model:

- **Canonical event record:** verified actor/role/event information and outcomes; engine-only where hidden.
- **Evidence record:** stable ID, originating event, evidence type, provenance, location/holder, creation time, accessibility, condition, reliability and any history of destruction, distortion or relocation. Evidence must refer to a real simulated event or valid derivative source.
- **Witness memory/knowledge:** subjective recollection, confidence, belief, relationship and availability represented separately from the authoritative record; use the existing NPC memory and consent rules.
- **Investigation state:** case reference, evidence that the investigating party legitimately knows, hypotheses, confirmed facts, and progress/outcome. Avoid storing the secret answer in player-visible case payloads. Multiple investigators may have different knowledge.
- **Discovery event:** engine-validated acknowledgment that an investigator has established a fact; update only that party's knowledge and permitted downstream projections. Record source, time and provenance for auditability.
- **Notification:** generic, idempotent awareness of the validated relevant death; not a direct reference exposing the hidden identity in client fields.

The Simulation Agent can propose NPC actions, investigations, testimony, interpretations, concealment, research and other evidence-related developments. The Engine validates world events, maintains evidence and truth, and evaluates verified discoveries. The Overseer may review consistency and exploits using engine knowledge but cannot hand the player the hidden solution. Distinguish character knowledge, public knowledge, Origin's knowledge and engine truth.

Do not design a predetermined quest clue chain, guaranteed solution probability, progress meter based on the hidden truth, or numerical difficulty tier that overrides the actual availability of evidence. An implementation may prioritize and track leads without revealing a hidden answer or requiring a particular path. Investigation difficulty emerges from history, surviving evidence, access, reliability, NPC choices, time, and the powers actually available.

## SIM-009 — Player-controlled time (CONFIRMED)
**CONFIRMED:** Player chooses how quickly simulated time moves, including pause, normal speed, acceleration and long jumps to selected dates, even decades or centuries. The world evolves autonomously during advancement; a skip is not permission to omit intervening history or guarantee player safety.

- Simulated elapsed time, not wall-clock waiting, drives aging, progression, cooldowns, recovery, institutions, births/deaths and delayed events under applicable rules.
- Process causally ordered intermediate events, not simply update the displayed timestamp. Retain historical snapshots/events and actual consequences. Do not erase conflicts, deaths, succession, or breakthrough opportunities during time jumps.
- Time progression is player-driven; no requirement to run unattended while the application is closed. Do not force player actions/rescues or guarantee that a skipped event is resolved favorably.
- Origin cannot retroactively act at a missed opportunity merely because the player skipped. Approved temporal powers retain their separate mechanics and constraints.

**PROPOSED:** multirate event scheduler with fast-resolution immediate interactions, slower routines and institutional/economic updates, and periodic demographics. Use a single authoritative simulation time and deterministic ordering/seeded randomness. Suggested seconds/hours/days/months cadences are illustrative, not fixed ticks. Design advancement to yield at causally important checkpoints and support cancellation/pause without corrupting state. Offer optional player-configurable interruptions for notable events such as Singularity emergence when legitimately known, council proceedings, threats or Origin's death; do not automatically reveal hidden events through notifications.

**OPEN:** precise ticks, simulation-time control UX (including speed limits and progress/cancellation), interruption defaults, checkpoint frequencies, and handling control transfer when Origin dies or an Originless Era occurs mid-skip. Do not force an in-world interruption merely to protect Origin.

## SIM-010 — AI interfaces and developer inspection (PROPOSED)
Agent roles: SIM-001 to SIM-003.

**PROPOSED interfaces:** structured proposal -> schema/authorization/rule validation -> accepted/rejected transition with reason -> persistent event -> knowledge-scoped projections. Escalate failures and ambiguity to the external Overseer without making its suggestions automatic law. Retain event/version/provenance records and regression fixtures. Measure inference costs, latency, long-horizon storage, replay consistency and automatic scheduling. A seeded baseline should run without expensive inference for routine activity.

Provide read-only internal-state inspection, deterministic seeded scenarios, controlled time advancement, event/cause traces, validator rejection reasons, queue/inference metrics, population statistics, and save/load/replay tools. Developer testing can inspect hidden values, but gameplay/Origin views cannot. Do not give this interface to normal in-world agents or allow debug changes to masquerade as organic simulated events. If debug mutation is necessary, use an explicit isolated test run and record it.

## SIM-011 — Tuning rates (CONFIRMED, 2026-12-27)
- **Starting point.** Real-world figures come first. The owner may change any rate to make a better game, and gameplay wins when the two clash.
- **Odds, never outcomes.** Change the odds for a whole world, never the outcome for a person, a moment or someone being watched. No rate reacts to boredom, bookmarks or what the player is doing.
- **Real causes.** Every event still comes from the ordinary rules, with its real cause saved. One exception (CONFIRMED, 2027-01-02): a [written story](superpowers/specs/2027-01-02-a-few-written-people.md) may bring a past from before 2026. What happened in it is fixed before it begins; how it ends follows from how the player treated people. Not built in the game.
- **Identity** never decides ability, hiring or morality.
- **Record** the realistic value, the game value and the reason for each tuned rate ([list of rates](superpowers/specs/2026-12-27-liveliness-rates.md)).
- **Saved with the world.** A change applies to new worlds only.
- **The owner sets game values.** Others propose them. Tests are reported against both values.
- **Older wording.** "Never tuned" or "no rate is adjusted" means: never without the owner's decision, and never to hide a fault. Demand for jobs still never reads unemployment.

This does not change SIM-002: the Overseer never changes probabilities.
