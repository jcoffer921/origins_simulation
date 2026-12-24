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
- Do not ask a language model for every NPC decision. Use local behavioral rules, goals/needs, stochastic transitions and simulation cohorts; reserve AI for meaningful proposals, unique dialogue/context and ability definitions. Exact performance architecture, map geography, historical data source, time scale, platform and framework OPEN.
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

