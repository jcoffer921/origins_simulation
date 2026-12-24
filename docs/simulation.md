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
