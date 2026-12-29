# Pre-production roadmap and open decisions

This is a design planning order, not authorization to write the game. Complete each discussion, update the canonical docs and configuration, and then explicitly approve implementation.

## Current baseline
- Guardian abilities, boundaries, conditional recall and transferable title: substantially defined; details pending.
- Conduct-based eligibility framework and universal safeguards: established; sealing and inherited abilities settled (eligibility.md, E-009 to E-012); child reassessment and intrinsic Singularity eligibility open.
- Power taxonomy, finite reserves, inheritance, evolution and selective equilibrium: core concept established; rates/classes/phase unlocks pending.
- Singularities: latest recurrence/uniqueness/autonomy approved; tuning and special interactions open.
- NPC autonomous relationships and emotions: concept established, simulation details pending.
- Governance, economy, science, expansion, UI: goals only or provisional framework.

## Next design sessions

| # | Discussion | Questions / acceptance of decision |
|---|---|---|
| 1 | Ability catalog & classifications | What is an ability vs enhancement vs mutation? Confirm E–S class thresholds, capacity and compatibility, admin-exclusive powers, hybrid slots, AI proposal schema and validator. |
| 2 | Power activation & natural progression | Awakening age, voluntary control and inheritance across children; capacity change; intrinsic Singularity eligibility; phase-gated evolution and later occupational license. |
| 3 | Energy and Equilibrium | Costs, refill, depletion thresholds, fatigue, class growth, saturation and selective recalibration triggers; protections for essential roles and how exceptions work. |
| 4 | Singularity details | Confirm rate tables, phases and birth checks; initial spawn, vacancy timing, dormant slot, intrinsic revocation/soul privacy, archetype retirement/Origin overlap, artifacts and transcendent duration, death / crisis. |
| 5 | NPC behavior | Needs/goals, career choices, love/relationships, families/children, politics and migration, agency, behavioral learning and individual representations. |
| 6 | Governance & justice | Exact pact, council, votes, due process and review; initial restorative outreach to eventual universal opportunity; existing political transitions, defensive safeguards, consent and mental restoration, detention policy. |
| 7 | Economy, resources and society | Currency, scarcity reduction, housing/food/energy, jobs, population, institutions, education, medicine, incentives and trade. |
| 8 | World events and science | Independent emergencies, investigations, random visions, factions, disaster response, scientific discoveries, technology, climate. |
| 9 | Multi-world expansion & long life | Interplanetary rules, non-colonization, ecological safeguards, outposts, extended lifespan laws and adoption. |
| 10 | Time, persistence, player life | Tick cadence, calendar, pause/fast-forward, data scale, succession/player continuation, end-of-Origin mode. |
| 11 | UI and technical choice | Choose actual platform, persistence, UI prototype and stack after mechanics defined. |
| 12 | Implementation approval | Confirm MVP extents; plan incremental tests and build. No coding until explicit approval. |

## Contradictions resolved here
- Singularity recurrence: earlier unique-over-1000-years idea was explicitly reversed. The latest decision is one living per archetype; death reopens slot.
- Guardian disaster prevention: earlier claim of immunity corrected; regions/planets cannot be made immune to all natural disasters.
- Resurrection: ordinary direct resurrection prohibited; time rollback within 24 hours can prevent a death; limited Guardian crisis recall is distinct.
- Infinity: only Origin has naturally unlimited ordinary-use energy, not all powers; temporary unlimited Singularity reserves are allowed.
- Eligibility tier numbers differ from E–S power classes and Singularity archetypes; never conflate them.
- Clean slate alone is insufficient for Tier 4, but intentions alone never create permanent Tier 1.
- Initial staged outreach does not constrain universal natural Singularity emergence.
- No forced story events, automatic alliances or player invulnerability; the player is not the center of all NPC lives.
- v0.2: the roughly one-day recovery no longer covers death restoration (25 and 100 days after maximum use).
- v0.2: the 24-hour limit has one exception, the seven-day window of Origin's Sacrifice.
- v0.2: succession does not apply after a sacrifice; a new Origin reemerges naturally.
- v0.3: training raises mastery, not class; surpassing a class needs awakening or evolution (changes P-002).
- v0.4: an S mimic copies S abilities at S; ordinary copies last while the source lives.
- v0.4: extracted abilities are the one case where training can raise class (P-016).
- v0.4 supplements: Tier 1 and 2 cannot gain or use soul-bound abilities, but may use external equipment; eligibility is never inherited; existing abilities are sealed on reclassification.
- v0.5: consent governs legitimacy, not whether a hostile psychic can act; Origin and Singularities are not mentally immune; only the Origin role can restore an ability Origin removed.
- v0.5.1: courts cannot authorize Origin to override consent; only the emergency exception (G-009) can.
- v0.5.2: pact breaches now accumulate as warnings (third is death) instead of immediate removal; Origin can illicitly grant to some ineligible people; consent violation is possible but penalized.

## Early scalability prototype (PROPOSED, needs implementation approval)
Simulate seeded individual populations, persist/reload records, form genealogies, advance time through routine batches, trigger individual events/processing escalation, archive deaths, and navigate historical lineage snapshots. Compare storage footprint, compute/inference cost, throughput, consistency and long-run growth. Use realistic representative test volumes and benchmark scaling before choosing targets. Keep event summaries and sparse edges compact, and avoid all-pairs interaction or permanently active model inference. Aggregation for statistics and batched computation is allowed; aggregation that erases individual identity/history or forces uniform outcomes is not.

## First playable version (CONFIRMED scope, sequence PROPOSED)
**CONFIRMED scope:** The owner is the sole initial tester. Build a focused single-player playable slice rather than a public-release platform. Full geographic Earth exists, with the chosen starting region at the highest initial detail and other regions at efficient lower resolution. Philly is the initial intended testing example. The world must not be scripted around the player or assume the player will save it.

### Proposed implementation sequence and release gates

| Priority | Deliverable | Minimum purpose |
|---|---|---|
| P0 | World initialization / persistence | Seeded world, stable individual IDs, coherent existing households, regions, save/load, time and history. |
| P0 | Engine / scheduling / NPC autonomy | NPC decisions, routine updates, important event escalations, local and remote outcomes; reproducible core validation. |
| P0 | AI architecture | Simulation Agent proposes outcomes; engine validates and commits; external Overseer reviews complex issues. |
| P1 | Core ability mechanics | Approved subset of catalog, constraints, classification, individual mastery, synergy, advancement and discovery. |
| P1 | Eligibility / pact / governance | Soul/eligibility, grants, protected restrictions, warnings, evidentiary council accountability and lawful successor gates. |
| P1 | Demographics and time | Births, aging, deaths, migration, cap enforcement, progression controls and persistence. |
| P2 | Interactive 2D interface | Custom Origin profile/spawn, navigable geographic map, NPC inspection constrained by knowledge, event log, and minimum lineage access consistent with existing commitments. |
| P2 | World systems | Enough economy, needs, institutions and social behavior for meaningful autonomous outcomes; deeper detail iterated later. |
| P3 | Expansion / polish | Detailed economics, politics, technological eras, cosmic systems, UI polish and large-scale optimization. |

Sequence is proposed; it describes development dependencies, not priority of moral or in-world behavior. Defer public account management, multiplayer, monetization and launch infrastructure, unless the owner explicitly requests otherwise. Do not treat later-phase features as removed from canon. Do not implement the entire hypothetical catalog or 1,000 years of hand-authored content before validating the slice.

**Proposed acceptance slice:** create a player profile; initialize Philadelphia plus globally represented regions; inspect known individuals, start/end time advancement; observe independent local and distant developments; validate an eligible and a prohibited supernatural action; demonstrate independent mastery/synergy or class-change validation; persist/reload; inspect history and lineage; advance generations without merging IDs; observe meaningful consequences that do not require player involvement. Use only approved ability profiles and behaviors; evaluate unresolved scenarios explicitly.

Technical draft: [first-playable proposal](superpowers/specs/2026-12-24-first-playable-technical-proposal.md). Foundation: [Phase 1 design](superpowers/specs/2026-12-24-phase1-technical-design.md).

## First playable plan v1.2 (approved 2026-12-24)
Full text: [first-playable plan](superpowers/specs/2026-12-24-first-playable-plan.md). Approval covers documentation and planning; runtime stages need their own authorization. Where the sequence table above differs, this order applies.

| Order | Stage | Gate |
|---|---|---|
| 1 | Stage 0.5 performance | Gate B: missed target accepted with a temporary exception through M2 ([Phase 1 design, section 16](superpowers/specs/2026-12-24-phase1-technical-design.md)) |
| 2 | 1A: one region, no powers, no model, developer observer; follow one family for a century (not before partners are built: until then no new couples form, and births run out after about 25 years) | Owner passes checkpoint questions 1, 2, 3, 5 and 6; question 2 uses a player-knowledge view |
| 3 | Unity work, including mock screens | Starts only after 1A passes |
| 4 | 1B: living world, geography, population and cap, 2026 power distribution | Lives progress without a model or player |
| 5 | 2A: Origin slice with a few approved abilities, warnings, third-warning death and observer-only play | Unsupported actions are refused |
| 6 | 3A: budgeted intelligence | Rule-only and mock runs replay |
| 7 | First playable with a 2D client | Six-question release review |
| Later | 2B: mimicry and extraction, sealing and restoration, temporal actions, synergy, councils | Separate approval; not removed from canon |

- **Order inside 1A** (the parts of M2, M3, Crime, M4 and M5): [Stage 1A design](superpowers/specs/2026-12-24-stage1a-ordinary-life-design.md), section 8, changed on 2026-12-28: a theft case to play, theft in the living world, families and a runaway child come first.
- **Tuning:** real figures first, and the owner may change any rate for a better game ([SIM-011](simulation.md)).
- **Inference:** rule-only and model-assisted are saved, explicit modes. Budgets follow simulated time; switching or reloading never refills them.
- **Target:** 12 seconds of runtime per simulated year at 100,000 living, rule-only (20 minutes a century); 6 is a stretch. In Stage 1A, 12 seconds covers M2, and M3 gets its own limits after measurement (owner, 2026-12-27).

## Suggested next phase after owner approval
Build small reproducible subsets first (core time/state, autonomous sample NPCs, power eligibility and training, then emergence and succession), with explicit tests for each invariant; then add dashboards and more systems. This is a recommendation, not active work. No web app/site was built as part of the documentation freeze.
