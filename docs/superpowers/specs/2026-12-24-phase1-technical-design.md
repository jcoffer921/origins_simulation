# Phase 1: foundational AI and simulation architecture

**Status:** direction approved by the owner from a summary; the full text has not been confirmed. It authorizes no runtime code. The domain docs win over this file. Unless marked CONFIRMED, technical choices here are PROPOSED.

## 1. Intent

Build a small simulation that runs end to end and can grow to hold every approved rule without being rebuilt. It proves four things: the Engine alone changes the world; AI agents can only propose and review; every person stays an individual; nobody learns a fact the rules don't let them learn.

**Goals:** a seeded, saveable, testable core; a working loop from world creation to save and reload; measured limits at 10,000, 100,000 and 1,000,000 individuals.

**Non-goals:** a 2D interface, final geography data, economy and politics depth, final balance numbers, the full ability catalog.

**Anti-goals:** state an agent can edit; cohorts standing in for people; hidden facts merely hidden on screen; a placeholder number that reads as canon; anything that needs a model call to advance.

## 2. Constraints

CONFIRMED by the owner: Python and SQLite are the provisional foundation, and benchmarks decide whether to change. One NPC is one person in a scaled Earth with a fixed living cap (W-006).

CONFIRMED for stage 0 only: Python standard library only, version 3.14 or later. Later stages may add packages where they help.

## 3. Approaches considered

| Approach | For | Against | Result |
|---|---|---|---|
| Headless core, current state in tables plus an append-only event log | Testable, seeded, fast queries, auditable | No screen yet | **Chosen** |
| Pure event sourcing (state rebuilt from events) | Perfect history | Slow loads and queries over 1,000 years | Rejected |
| Game engine holding rules and UI together | Map and UI tools | Rules tangle with rendering | Rejected |

Language: Python first (chosen). TypeScript and C# would need installs, and writing two prototypes before measuring one is waste.

## 4. Components

```
src/origin/
  engine/     commands, validation pipeline, commit, clock, scheduler, random draws
  rules/      one module per domain; pure checks, each tagged with rule IDs
  store/      schema, migrations, repositories (sole holder of the write connection)
  knowledge/  observer views built from what an observer knows
  agents/     gateway, context builder, providers, mock, budget, call log
  world/      initialization pipeline, geography provider, generators
  bench/      workload generators and measurements
tests/
config/prototype-values.json   every invented number, labelled PROTOTYPE
```

Dependencies point one way: `rules` imports nothing from `store` or `agents`; `agents` never imports `store` or `engine` internals. A test checks these imports.

| Component | May do | May never do |
|---|---|---|
| Engine | Validate, resolve, commit, schedule, record | Depend on a model being available |
| Simulation Agent | Receive a scoped context, return proposals | Write state, raise a class, invent evidence or knowledge |
| Overseer Agent | Review complex cases, report concerns, suggest regression tests | Act in the world, approve past a rejection, steer outcomes; be knowable to inhabitants (SIM-002) |

Agents receive plain data and return plain data. In one Python process this is a design boundary, not a security sandbox, so only trusted provider code is loaded.

## 5. Agent interfaces

**Proposal** (agent to Engine): `schema_version`, `proposal_id`, `actor_id`, `target_ids`, `action_type`, `params`, `context_id` and `world_version` it was based on, `prerequisites_claimed`, `proposed_outcome`, `potential_consequences`, `rule_refs`.

`action_type` comes from a closed registry. Each entry defines its parameter schema, prerequisites and resolver. There is no "set field" action, and hard-prohibited acts (GOV-012) have no entry. `proposed_outcome` is advisory: the resolver decides what happens.

**Validation order:** shape; proposer may act for this actor; context still current; the actor could know what the proposal relies on; rule checks; Overseer review if flagged; rule checks again; one transaction that changes state, writes the event, updates knowledge and any cap reservation.

**Result** (Engine to agent): `status`, `reason`, `rule_ids`, `event_ids`. Status is one of:

- `accepted`
- `rejected`: a rule forbids it
- `deferred`: allowed later, such as an emergence waiting for cap room
- `needs_canon_review`: the rules are OPEN or silent; state does not change and the case is logged for the owner

**Overseer report:** `proposal_id`, `verdict` (no concern, concern), `findings`, `rule_ids`, `suggested_test`. **CONFIRMED:** the Overseer may identify unresolved rule interactions that need Engine validation or creator review, but it cannot veto an otherwise valid action. The Engine decides.

The same proposal form carries conversations, new occupations, institutions, technologies, discoveries and creative ability uses; each is its own action type and is registered only after validation (N-011, P-007).

The Overseer can also be given a run summary (rejection reasons, invariant failures, timing and cost) and return weaknesses and suggested tests for the owner.

**Escalation to the Overseer:** first use of an action type or ability combination, effects above a configured size, or a resolver marking the case ambiguous. Routine actions skip it (A57).

## 6. Providers, budget and failure

- `Provider.complete(request) -> response`. Separate configuration for the Simulation Agent and the Overseer: provider, model, limits, timeout.
- **Mock provider:** scripted or seeded, no network. A second mock returns timeouts, broken JSON, unknown IDs and forbidden actions.
- **Real provider:** one adapter at the end of stage 3, only if you ask for it and choose the provider.
- **Credentials:** read from environment variables named in configuration. Never written to the save, logs or repository.
- **Context:** built from the actor's knowledge view, then ranked by relevance and cut to a size limit. An agent deciding for a person sees what that person knows (N-015).
- **Budget:** calls per simulated period, counted from simulation state, not the clock on the wall. When exhausted, or after failure, a local fallback policy decides. Significant events are never dropped.
- **Errors:** one retry for an invalid response with the error attached; limited retries for transport errors; then fallback.
- **Log:** every request, response, verdict and cost. Replays use logged responses, because live models do not repeat themselves.

## 7. Time, scheduling and reproducibility

- Time is whole seconds since the start of 2026, so one-minute reversals and thousand-year skips share one clock.
- The scheduler is an event queue ordered by time, priority, subject ID and sequence. There are no fixed ticks. Each NPC has a next review time.
- A random draw is computed from the world seed, subject, purpose and occurrence number. It never depends on call order or on how time was advanced, so stepping and skipping match (A32).
- A long skip commits in slices. Cancelling leaves the last complete slice.

**Processing priorities (CONFIRMED):** event-driven work, batched routine updates, detail that varies with need, an indexed queue of upcoming events, cached state and selective AI inference. Review frequency reflects relevance, activity and computational demand; monthly review of everyone is not a requirement. Demand is a recorded setting, never read from the computer's speed, so replays stay identical.

**Processing levels (SIM-006):** `background`, `active`, `high_impact`. Events raise a level (major decision, awakening, institutional role, conflict, disaster); quiet time lowers it. Player proximity is never the only trigger.

**Decision mechanisms (SIM-005)** are separate from levels: routine rules, personality-driven rules, and Simulation Agent reasoning for significant choices. A background NPC facing a life-changing choice gets the third.

## 8. Data model

One SQLite file per save. Integer IDs are never reused.

| Group | Tables |
|---|---|
| World | save metadata (seed, rules, schema and dataset versions, scale ratio, cap, birth margin, time), regions and settlements as one hierarchy, with dated changes so borders and places can change |
| People | npc, name history, traits (exactly three), psychology, needs, beliefs, aspirations, skills, occupation history, household |
| Relations | family edges (biological, adoptive, guardian, partner), directed relationship state |
| Supernatural | ability instance (natural class, mastery, status, slot kind, provenance, ratings), hidden potential and advancement criteria (separate tables), synergy records, individual base/peak/potential, tool instances, Singularity slots |
| Society | institutions, membership, economic record (minimal) |
| Accountability | conduct events, eligibility assessments, Origin tenure, warnings, council cases, legacy restrictions |
| History | events and participants (append-only), evidence, investigations, lineage bookmarks |
| Knowledge | observer, subject, fact, value, source, confidence, time observed |
| Agents | proposals, results, reviews, call log |
| Engine | scheduled events, cap reservations, recent-change journal |

**Saving:** the live database is transactional; a save is a consistent copy made with SQLite's backup function. Loading rejects an unknown schema and migrates an older one without re-rolling anyone (TECH-01).

**Temporal reversal:** history is never deleted. A reversal is a new event that restores earlier values from a journal holding seven days of changes to reversible state. Warnings, Origin-removal markers, conduct records and agent logs are never journaled as reversible. What a local reversal means for people who interacted with the reversed area is not defined; see section 14.

## 9. Information boundaries

| View | Contents |
|---|---|
| Engine truth | Everything |
| NPC knowledge | What that person observed, was told or inferred, possibly wrong |
| Public | Published or commonly known facts |
| Origin | Knowledge held by the current holder, plus public facts and confirmed family lineage |
| Agent context | A size-limited slice of one of the above; the Overseer may see truth for review |

Views are built from permitted facts, never by deleting fields from truth records. Exact potential, hidden criteria and undiscovered roles never enter a player or NPC view, including counts, sorting and filters (P-020, S-006, G-012). Tests plant marker values and search every serialized view and context for them. A separate read-only inspector for development may see truth and cannot write (SIM-010).

## 10. World initialization

`GeographyProvider` and `DemographyProvider` are interfaces. Phase 1 ships a tiny hand-made fixture (a few countries and cities, including Philadelphia) marked PROTOTYPE and claiming no real statistics. Choosing the real dataset is a separate decision; its version is stored in each save.

Order, all from the seed: regions; population shares with a minimum per populated region; households; ages; family links with age checks; life histories referencing real generated people; relationships; education and careers; institutions; a few prototype ability holders; then the player's profile and starting location. No real individuals are generated.

**Origin profile:** name, appearance, birth place, start location and a history chosen from structured options. Only structured history has mechanical effect; free text is description. The same eligibility check as for successors applies (G-011). Abilities are those of Origin class; there is nothing to pick.

## 11. Rules enforced in Phase 1

Each check carries its rule ID and has tests named for the acceptance rows.

| Area | Rules |
|---|---|
| Slots, mimicry, sealing | P-001, P-011, P-013, P-017 to P-019 |
| Growth | P-010, P-016, P-021 |
| Classification | P-023, P-025 behind a replaceable rubric; healing rubric per the confirmed anchors |
| Temporal | P-008 limits, G-006 24 hours and 100 restorations |
| Eligibility and grants | E-001, E-009 to E-012, BP-06, G-011 |
| Warnings and knowledge | GOV-013, BP-01 (record without automatic warning) |
| Consent | BP-02: a violation is possible and warned or reviewed, not blocked |
| Uniqueness and removal | S-001, M-011 |
| Population | W-006 cap, reservations at conception, restoration windows, emergence deferral; W-004 finite lifespan |

**Cap invariant:** living + pregnancy reservations + restoration reservations never exceeds the cap, checked in the same transaction as the change. The reservation window comes from a policy object, so it can be replaced. A death counts as catastrophic only if the Engine marks its causing event so while the slot is still held; when NPCs learn of the catastrophe is irrelevant. A released slot is never taken back (CONFIRMED).

**Stored but not yet simulated:** energy formulas, equilibrium, council procedures, psychic contests and networks, investigations, tools, synergy growth, Origin's Sacrifice and rebirth, economy, politics, space. Their tables or interfaces exist only where listed in section 8.

Ability profiles used in tests (healing, temporal, mimicry, elemental) are fixtures. Using them does not approve the ability catalog.

## 12. Testing and benchmarks

Tests cover: accepted and rejected actions; NPCs acting with no player input; hidden information; identity and family integrity; bad, missing and forbidden agent responses; save and reload equality; same seed, same world; stepping equals skipping; level changes; each rule in section 11; import boundaries.

A `demo` command runs the loop: create a world and profile, generate people, let them form intentions, get proposals from the mock, validate, apply, review a flagged case, record history, save, reload and compare.

**Benchmarks** at 10,000, 100,000 and 1,000,000: generation time, peak memory, database size per living and dead person, save and load time, events per second, simulated years per minute, lineage query time, and the effect of the seven-day journal.

**Expected pressure (rough estimate, not measured):** reviewing 1,000,000 people monthly is about 12 million updates per simulated year. At an assumed 20,000 to 50,000 per second in Python, that is 4 to 10 minutes per year, too slow for century skips. That figure assumes a monthly review of everyone, which is a test setting and not a design requirement. Stage 0 measures routine load and surges of unusual activity to find the real bottlenecks before judging Python.

## 13. Stages and gates

| Stage | Contents | Gate |
|---|---|---|
| 0 | Schema, store, IDs, events, save/load, seeded draws, scheduler skeleton, synthetic population, benchmarks | Reload and replay match; benchmark report reviewed; language kept or changed |
| 1 | World initialization, Origin profile, routine and personality behavior, levels, relationships, births, aging, deaths | Generations pass with no merged or duplicated people; remote NPCs escalate |
| 2 | Validation pipeline, the rules in section 11, knowledge views, cap | Every listed rule has passing tests; no marker value in any view |
| 3 | Gateway, mock and failing providers, budget, Simulation Agent and Overseer, demo | Runs with and without agents; forbidden proposals rejected |

Stages are planned and reviewed one at a time. Progress and new open questions are recorded in this file.

## 14. Owner decisions still needed

Nothing here blocks stage 0.

| Needed by | Question |
|---|---|
| Stage 1 | Who holds powers in 2026, and in what numbers? Prototype: a few labelled test holders. |
| Stage 1 | Starting population and cap. Prototype: configurable, set after stage 0. |
| Stage 2 | What the multiple-birth margin does. It is stored but unused, because conception already reserves the actual number of children. |
| Stage 2 | What a local time reversal does to people and events that interacted with the reversed area. Phase 1 enforces limits and reservations and reverses a single death only. |
| Stage 2 | Which ability profiles make the first playable set. |
| Stage 3 | Which real model provider, if any. |
| Later | Real geography and demography datasets; whether a custom Origin follows the Founder's opening story. |

## 15. Left to the builder

Table and column details, module names within the layout, mock scripts, test organization and prototype values, provided each invented value is in the prototype configuration and labelled.

## 16. Stage 0 results

Stage 0 is built and measured: [benchmark report](../../benchmarks/stage0-report.md). It recommends keeping Python and SQLite for Phase 1. Routine simulation speed crossed its review trigger, and century skips over large populations will need lazier processing than monthly review. The expected-pressure estimate in section 12 was optimistic: about 39 minutes per year was extrapolated at 1,000,000 with the default database cache.

Stage 0.5 optimized and measured again: [Stage 0.5 report](../../benchmarks/stage05-report.md). The 12-second target at 100,000 is still missed.

**Gate B decision (CONFIRMED by the owner): accepted with a temporary exception through M2 of Stage 1A.**

- Python and SQLite stay. No language migration and no new dependencies.
- The database cache stays at 256 MB. This departs from the Stage 0.5 plan's selection rule; the [report](../../benchmarks/stage05-report.md) records why and the measurements.
- The 12-second target is unchanged. It is missed and is not declared met.
- M0 closes after an independent branch review, with every Critical and Important finding resolved and the affected tests and benchmarks rerun.
- Event-driven processing replaces the quarterly review of quiet NPCs, provided individual autonomy, spontaneous opportunities, progression, deterministic replay and historical continuity are preserved. Stepping and skipping give identical outcomes.
- The M2 performance gate uses the new life systems at 100,000 living NPCs: three comparable runs, with a median target of 12 seconds per simulated year.
- The original adaptive benchmark is kept and reported separately as a regression comparison. It does not decide the gate.
- If the gate is missed, the work returns for architectural review before the rest of M3 (parts 1 and 2 of M3 come before the speed check since 2026-12-27).
- The architectural direction of the Stage 1A design (version 1.2) is conditionally approved. The design and its open decisions are not. Stage 1A runtime implementation is not authorized.
