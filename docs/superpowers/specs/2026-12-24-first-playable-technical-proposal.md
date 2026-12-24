# First playable: technical proposal (draft for review)

**Status:** not approved. Everything here is PROPOSED. It authorizes no code, dependencies or deployment. The domain docs win over this file.

Scope comes from [roadmap.md](../../roadmap.md) (first playable version). Python and SQLite are the provisional stack ([Phase 1 design](2026-12-24-phase1-technical-design.md)).

## Approaches considered

| Approach | For | Against |
|---|---|---|
| **A. Headless simulation core with a thin local UI (recommended)** | The core can be tested, seeded and benchmarked without a screen; the UI can change later | Nothing to look at until the second stage |
| B. Game engine holding the simulation and UI together | Map and interface tools come ready | Rules tangle with rendering; long time skips and headless testing are harder |
| C. Web app with a server | Familiar tooling | Adds accounts and hosting that a single local tester does not need |

For A, a reasonable starting point is one typed language for the core, SQLite as the local save file and a 2D UI layer chosen after the core exists. Python is the provisional choice; stage 0 benchmarks decide whether to change it.

## Parts

| Part | Does | Depends on |
|---|---|---|
| World generator | Builds a seeded population, households, regions and institutions (W-006) | Geography and demographic datasets |
| Store | Individual records, sparse relationships, append-only events, snapshots (SIM-007) | Nothing |
| Scheduler | One simulation clock, deterministic ordering, routine batches, checkpoints (SIM-009) | Store |
| Rules engine | Validates and commits every change (SIM-003) | Store |
| Knowledge views | What each observer and the player may see (G-012, S-006) | Store |
| Ability module | Profiles, mastery, synergy, advancement (P-009, P-020 to P-025) | Rules engine |
| Governance module | Eligibility, grants, warnings, evidence and council cases | Rules engine, knowledge views |
| Agent gateway | Sends scoped context out, accepts structured proposals back (SIM-010) | Rules engine, knowledge views |
| UI and developer inspector | Player screens; a separate read-only debug view | Knowledge views; store for the debug view only |

Flow: proposal, then validation, then accept or reject with a reason, then a stored event, then updated knowledge views. A run with no model available must still advance using local rules.

## Design points

**World initialization.** Version the input datasets and record the source year and scale ratio with each save. Generate regions first, then households, then life histories, then institutions sized to the simulated demand. Give every populated region a minimum so rounding does not erase small places. The chosen start region gets finer detail; all regions use the same record shape.

**Population cap.** Keep the cap and the multiple-birth margin as fixed values stored in the save, set before initialization. Count living people and reservations (pregnancies, restoration windows) separately. Check capacity in the same transaction that commits a conception, a new person or an independent clone; a birth uses its reservation. Migration changes location only. Reservation and deferral rules are in W-006.

**Scheduler.** Run fast interactions, routines, institutions and demographics at different rates from one clock. A long jump processes the events in between, pauses at checkpoints and can be cancelled without leaving partial state. Random draws are keyed to the event, not to frame rate, so stepping and fast-forwarding match.

**Knowledge views.** The player and agents read views, never raw records. Exact potential, hidden criteria and undiscovered roles are absent from the view, not merely hidden on screen.

**Ability classification and synergy.** Store dimension ratings per ability instance and a rubric per domain that names the defining attributes. Derive overall class from the rubric. Store synergy records only for combinations actually discovered.

## Validators and their tests

| Validator | Rules | Tests |
|---|---|---|
| Successor eligibility, one predicate for every path | G-011 | CR-T05, CR-T06 |
| Protected grant gate | BP-06 | CR-T07 to CR-T09, GL-T19, GL-T20, A129 to A131 |
| Accountability and knowledge separation | BP-01, GOV-014 | CR-T01 to CR-T04 |
| Classification and progression | P-021, P-023 | CR-T10 to CR-T12, CR-T16, ADD-03 to ADD-08 |
| Synergy and individual class | P-024, P-025 | CR-T13 to CR-T16 |
| Visibility | G-012, S-006 | CR-T17, CR-T18, CR-T27, ADD-12, ADD-20 |
| Initialization and identity | W-006, LG-001 | CR-T19, CR-T20, CR-T23, TECH-02, TECH-03 |
| Population cap | W-006 | CR-T21, CR-T22, A125 to A128, A133 to A135 |
| Lifespan and extension | W-004 | ADD-01, ADD-02, A121 to A124 |
| Time and persistence | SIM-009 | CR-T24, CR-T25, A32 |
| Agent authority | SIM-003 | CR-T26, ADD-24, NPC-22 |

Repository edge cases to add beyond the written tests:

- A person with both a protected and an unprotected offense is refused the grant.
- A sealed ability and a synergy record that uses it: the combination is unavailable while sealed.
- A temporal reversal while the living count is at the cap (A125, A126).
- A Singularity emergence roll at the cap: no birth without capacity (W-006); the opportunity is deferred and reevaluated (A135).
- Origin dies partway through a long time skip.

## Order and review gates

| Stage | Contents | Gate to pass before the next |
|---|---|---|
| 0 | Persistence and scale prototype | Seeded runs replay identically; save and reload match; benchmark results reviewed |
| 1 | World generator, scheduler, routine autonomy, births and deaths | Generations pass with no duplicated or merged IDs |
| 2 | Rules engine, eligibility, one small ability set, knowledge views | Prohibited actions are rejected; no hidden data in any view |
| 3 | Agent gateway | Runs with and without a model; forbidden proposals are rejected |
| 4 | Minimal 2D interface, profile creation, map, event log, lineage access | The acceptance slice below works end to end |
| 5 | Governance, economy and institution depth | Owner review of emergent behavior |

## Benchmarks

Measure at 10,000, 100,000 and 1,000,000 individuals, then larger only if the hardware allows. These are workload fixtures, not starting population or cap values.

Record: storage per living and archived person, simulated years per minute, save and load time, historical lineage query time, model calls and cost per simulated year, and whether a repeated seeded run matches. Set targets after the first measurements.

## Minimum playable acceptance

Create a player profile; start in Philadelphia or another region with the rest of the world represented; inspect people the Guardian knows about; advance and pause time; see local and distant developments happen without input; try one permitted and one prohibited supernatural action; watch mastery, synergy or an awakening change correctly; save and reload; browse history and lineage; pass several generations.

## Owner decisions needed before stage 2

1. Which ability profiles are in the first playable set?
2. Starting population and cap, which can wait for the stage 0 results.

## Change log for addendum v1.2

| Addendum item | Recorded in | Replaced |
|---|---|---|
| CR-001 | binding-pact.md (BP-01, GOV-014) | Nothing; adds a council ground |
| CR-002 | guardian.md G-011 | The unsettled successor eligibility in G-005 and G-008 for conduct tiers |
| CR-003 | binding-pact.md BP-06, with pointers in E-002, E-012, GOV-012 | The rape and child-harm wording of the protected group |
| CR-004 | powers.md P-023; ability catalog draft | Draft rule "higher of depth or area" |
| CR-005, CR-006 | powers.md P-024, P-025 | Nothing |
| CR-007 | guardian.md G-012 | Nothing; limits soul perception |
| CR-008 | worldbuilding.md W-006 | Unset population scale in N-005 |
| CR-009 | simulation.md SIM-009 | Proposed time controls |
| CR-010 | roadmap.md, simulation.md SIM-010 | Nothing |

Also repaired the two broken table rows in guardian.md and updated sealing and inheritance OPEN notes that E-009 to E-012 and P-019 had already settled. The addendum's "P-01" and "P-06" are recorded as BP-01 and BP-06.
