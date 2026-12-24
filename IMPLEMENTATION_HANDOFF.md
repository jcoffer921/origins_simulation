# Coding agent handoff — Origin v0.1

## Mission

Import and organize the attached design snapshot in the existing local Origin Git repository. This is a documentation task, not permission to implement the game. The owner's next design conversation will establish remaining mechanics. Preserve their autonomy and do not invent decisions to fill gaps.

### Product definition

A single-player 2D civilization simulator running 2026–3026. The player controls one Guardian character, not every government, citizen, or NPC. A living civilization develops even if the player takes no action. The world can prosper, stagnate, regress, develop new supernatural abilities, produce independent historical figures, or permanently lose Origin Class. The game is not a predetermined victory story.

Founding goals: Black-centered restorative empowerment as the opening narrative, later wider human solidarity, freedom, global peace, accountability for corruption, health, scientific progress, planetary restoration, and responsible settlement of uninhabited worlds. Never score demographic identity as morality. Individual responsibility and the conduct-based eligibility system are distinct from the phased outreach narrative; precise rollout and governance mechanics remain open. Real-world political views are not to be encoded as inherent character, faction, or racial traits.

## Documentation-only work order

1. Inspect the current repository, including README, existing docs, any instructions, and git status. Do not delete or overwrite existing material without comparing and merging it.
2. Add the design docs and index from this package, preserving the CONFIRMED / PROPOSED / OPEN tags; prefer linked, single-source definitions rather than copying conflicting rules. Add missing substantive headings to the existing README only if necessary.
3. Place the draft JSON in `config/design-defaults.json` or an appropriate documentation-only configuration directory, clearly marking its numeric tuning as proposed. Preserve the exact latest uniqueness rule: at most one **living** member of each Singularity archetype, with vacancy upon death; no eight-per-millennium cap.
4. Turn `qa/design-acceptance.md` into explicit design acceptance criteria, not executable code. Attach rule IDs to future engine tests. Never make any of the draft tuning mandatory before owner approval.
5. Produce a short summary of added/modified files, contradictions resolved, and unresolved decisions. Do not create app source, install dependencies, deploy, change repository visibility, push commits, or publish unless the owner separately asks.
6. Leave the owner with a coherent pre-production baseline and a next-discussion agenda. Follow the local project's Git conventions. Keep generated secrets, accounts, and personal data out of version control.

## High-priority non-negotiable rules (confirmed)

> Superseded in part by v0.2 to v0.5: domain docs, including mental-powers.md and tools.md, win over this list. Current domain docs win over this list.

- G-001: one player-controlled Guardian; NPCs act independently, with meaningful relationships and autonomous government and social decisions.
- G-003 / P-005: Origin has effectively unlimited normal energy, with finite reserves during costly administration and unusually large alterations; others have finite energy unless a temporary Singularity state is achieved.
- G-002: no direct resurrection of ordinary dead people; localized time reversal at most 24 hours may prevent the death. Special Guardian crisis recall is distinct.
- G-003 / G-005: Origin can die; voluntary surrender and binding-pact removal are real. The world may continue through succession or without Origin.
- E-001: Tier 1 is permanently ineligible from outset; Tier 2 initially denied with 30-day voluntary reevaluations; Tier 3 restricted powers; Tier 4 fully eligible subject to ability limits.
- E-002 / E-003 / E-007: actual conduct, intentions, circumstances and rehabilitation matter; a clean slate does not guarantee safe intentions; intentions alone never trigger permanent Tier 1.
- P-001: up to five abilities per non-Origin NPC, with soul-specific lower capacity possible.
- P-002: NPCs in tiers 3 and 4 can practice, surpass initial abilities, unlock new abilities and combine compatible abilities within restrictions; abilities can also decline through disuse, aging and illness.
- P-004: two powered parents guarantee hereditary supernatural potential; one powered parent does not guarantee it. Carriers, mutations, nonpowered individuals, and voluntary occupational grants exist. People can refuse powers.
- P-006: natural, selective Power Equilibrium curtails unstable progression, not an indiscriminate wipe of all abilities or essential societal functions.
- S-001: eight independent Singularity archetypes, at most one living of each, repeatable across the millennium after death.
- S-002: Singularity emergence is independent of race, sex, gender, lineage, wealth, ordinary eligibility or distribution phases; nonpowered families and powered families may produce them. Births to two Singularities can produce a different vacant archetype.
- S-003: Singularities can rival, match, or surpass an Origin; may gain unlimited reserves only temporarily or create enhancements. No guaranteed cooperation, opposition, or meeting with the Guardian.
- S-004: no scripted rival spawns, forced encounters or player plot armor. The world can carry on if Origin Class is ultimately destroyed.
- W-001 / N-001: player actions must have consequences and feedback; no NPC is a puppet or static statistic.

See detailed limitations and statuses in the domain docs before any future implementation.

## Future architecture direction (proposed, not implementation authorization)

> Superseded in part: individual records in a scaled population replace aggregation (docs/npc-system.md, N-005; docs/worldbuilding.md, W-006). Current technical draft: docs/superpowers/specs/2026-12-24-phase1-technical-design.md.

A deterministic or reproducibly seeded simulation core independent of UI; domain engines (guardian, NPC/relationship, power, world, event, time) exchange versioned events and state transitions. AI proposes constrained content (ability definitions, narrative events, character dialogue), not authoritative simulation logic. Rule validators and the simulation engine decide admissibility; persisted approved definitions may be reused offline. Do not require a live model call for each NPC or each tick. Ordinary population is aggregated with selected notable individuals instantiated; the exact performance/data architecture remains open. User will control the game from a readable 2D dashboard, not a 3D action view.

## Done criteria

- All linked files exist and the index is navigable.
- Each confirmed rule is documented once in its domain and identified by stable ID; contradictory old drafts are not left authoritative.
- Probabilities, phase multipliers, and power brackets are tagged as draft values.
- Existing files remain intact, personal information is not added, and unresolved decisions are listed.
- No game implementation or public deployment occurs.

At completion, report what changed and ask the owner which open design topic to resolve next.
